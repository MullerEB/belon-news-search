"""API HTTP (FastAPI). Execução: uvicorn app.main:app --port 8000 (a partir de backend/)."""
from __future__ import annotations

import asyncio
import hashlib
import json
import threading
import uuid
from collections import OrderedDict
from datetime import date, datetime, timedelta

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import BASE_DIR, get_config
from .engine.nlp import warmup
from .engine.search import SearchJob
from .fx import get_fx
from .store import get_store

app = FastAPI(title="Global News Intelligence — Piloto", version="0.2")
JOBS: "OrderedDict[str, SearchJob | dict]" = OrderedDict()
MAX_RANGE_DAYS = 92


class SearchReq(BaseModel):
    date_from: date
    date_to: date
    countries: list[str] = Field(default_factory=list, max_length=20)
    sources: list[str] = Field(default_factory=list, max_length=500)
    categories: list[str] = Field(default_factory=list, max_length=20)
    sort: str = "relevance"
    refresh: bool = False


@app.on_event("startup")
async def _startup():
    get_store()
    threading.Thread(target=warmup, daemon=True).start()


@app.get("/api/catalog")
def catalog():
    cfg = get_config()
    return {
        "timezone": cfg.settings["timezone"],
        "today": datetime.now(cfg.tz).date().isoformat(),
        "countries": [{"code": c.code, "name": c.name} for c in cfg.countries.values()],
        "categories": [{"id": c.id, "name": c.name} for c in cfg.categories.values()],
        "sources": [{"id": s.id, "name": s.name, "country": s.country, "lang": s.lang} for s in cfg.sources.values()],
    }


def _normalize(req: SearchReq) -> dict:
    cfg = get_config()
    today = datetime.now(cfg.tz).date()
    if req.date_to < req.date_from:
        raise HTTPException(400, "Data final anterior à inicial.")
    if req.date_from > today:
        raise HTTPException(400, "Data inicial no futuro.")
    date_to = min(req.date_to, today)
    if (date_to - req.date_from).days + 1 > MAX_RANGE_DAYS:
        raise HTTPException(400, f"Intervalo máximo: {MAX_RANGE_DAYS} dias.")
    bad = [c for c in req.countries if c not in cfg.countries] + [s for s in req.sources if s not in cfg.sources] \
        + [c for c in req.categories if c not in cfg.categories]
    if bad:
        raise HTTPException(400, f"Identificadores desconhecidos: {bad[:5]}")
    if req.sources:
        srcs = [s for s in req.sources if not req.countries or cfg.sources[s].country in req.countries]
    else:
        srcs = [s.id for s in cfg.sources.values() if not req.countries or s.country in req.countries]
    if not srcs:
        raise HTTPException(400, "Nenhuma fonte selecionada.")
    cats = [c for c in cfg.categories if c in req.categories] or list(cfg.categories)
    return {"date_from": req.date_from, "date_to": date_to, "sources": sorted(set(srcs)), "categories": cats,
            "sort": "date" if req.sort == "date" else "relevance"}


def _key(n: dict) -> str:
    return hashlib.sha1(json.dumps(n, default=str, sort_keys=True).encode()).hexdigest()


@app.post("/api/search")
async def search(req: SearchReq):
    n = _normalize(req)
    cfg = get_config()
    key = _key(n)
    today = datetime.now(cfg.tz).date()
    ttl = cfg.settings["cache"]["ttl_search_seconds"] if n["date_to"] < today - timedelta(days=1) else 600
    jid = uuid.uuid4().hex[:12]
    cached = None if req.refresh else get_store().search_get(key, ttl)
    if cached:
        JOBS[jid] = {"status": "done", "stage": "concluído (cache)", "done": len(n["sources"]),
                     "total": len(n["sources"]), "elapsed": 0, "sources": cached.get("_sources", []),
                     "result": cached, "error": None, "cached": True, "rev": 1}
    else:
        job = SearchJob(n)
        JOBS[jid] = job

        async def runner():
            try:
                await job.run()
                snap = job.snapshot()
                get_store().search_put(key, {**job.result, "_sources": snap["sources"]})
            except Exception:  # noqa: BLE001  erro já registrado no job
                pass

        asyncio.create_task(runner())
    while len(JOBS) > 50:
        JOBS.popitem(last=False)
    return {"job_id": jid}


@app.get("/api/search/{job_id}")
def search_status(job_id: str, rev: int | None = None):
    """rev: última revisão recebida pelo cliente; o resultado só é reenviado quando muda."""
    job = JOBS.get(job_id)
    if job is None:
        raise HTTPException(404, "Pesquisa não encontrada.")
    if isinstance(job, dict):
        return {**job, "result": None} if rev == job["rev"] else job
    return job.snapshot(rev)


@app.get("/api/fx")
async def fx():
    """Cotações oficiais (BCRA/BNA) em reais; atualizadas no máximo a cada hora."""
    return await get_fx()


@app.get("/api/health")
def health():
    return {"ok": True}


DIST = BASE_DIR.parent / "frontend" / "dist"


@app.middleware("http")
async def _immutable_assets(request, call_next):
    """Arquivos de /assets têm hash no nome: cache permanente (filtros e bandeiras não geram requisições)."""
    resp = await call_next(request)
    if request.url.path.startswith("/assets/"):
        resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return resp


if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/")
    def index():
        return FileResponse(DIST / "index.html")
