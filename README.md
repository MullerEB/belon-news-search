# Belon News Search

Motor local de inteligência jornalística (projeto piloto): encontra notícias reais publicadas num intervalo de datas
em 40 veículos do Brasil, Estados Unidos, Angola e Espanha e as apresenta por editoria (Mundo Corporativo, Recursos
Humanos, Economia, Notícias Positivas, Política e Geopolítica) em três colunas: **Notícia | País | Fonte**.

- Só títulos e links dos próprios veículos: sem resumos, sem IA generativa, sem serviços pagos.
- Respeita robots.txt (RFC 9309), paywalls e bloqueios de acesso; nada é inventado ou simulado.
- Modelos locais (fastembed/ONNX para classificação, CTranslate2/Argos para tradução).
- Interface em estilo editorial (React + Vite + Tailwind), filtros locais pós-pesquisa e câmbio oficial (BCRA/BNA).

## Executar (Windows)

```powershell
cd backend; python -m venv .venv; .\.venv\Scripts\python -m pip install -r requirements.txt
cd ..\frontend; npm install; npm run build
cd ..; .\start.ps1        # http://127.0.0.1:8000
```

Os modelos de tradução (`backend/models/argos/en_pb-1_9`, `es_pt-1_0`) não são versionados: baixe-os do índice
oficial Argos (`https://argos-net.com/v1/translate-{par}.argosmodel`) e extraia na pasta do par. O modelo de
embeddings é baixado automaticamente no primeiro uso.

Arquitetura, decisões e limitações: [CLAUDE.md](CLAUDE.md). Validação com testes reais:
[docs/RELATORIO_VALIDACAO.md](docs/RELATORIO_VALIDACAO.md).
