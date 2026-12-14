# Belon News Search

Motor local de inteligência jornalística (projeto piloto): encontra notícias reais publicadas num intervalo de datas
em 40 veículos do Brasil, Estados Unidos, Angola e Espanha e as apresenta por editoria (Mundo Corporativo, Recursos
Humanos, Economia, Notícias Positivas, Política e Geopolítica) em três colunas: **Notícia | País | Fonte**.

- Só títulos e links dos próprios veículos: sem resumos, sem IA generativa, sem serviços pagos.
- Respeita robots.txt (RFC 9309), paywalls e bloqueios de acesso; nada é inventado ou simulado.
- Modelos locais (fastembed/ONNX para classificação, CTranslate2/Argos para tradução).
- Interface em estilo editorial (React + Vite + Tailwind), filtros locais pós-pesquisa e câmbio oficial (BCRA/BNA).

## Instalar em outro computador (Windows 10/11)

Não é preciso instalar nada antes: nem Python, nem Node.js, nem ferramentas de desenvolvimento. Só é preciso internet.

1. No GitHub, clique em **Code → Download ZIP** e extraia a pasta onde quiser manter o programa (ex.: Documentos).
2. Dê dois cliques em **`instalar.cmd`**. Se o Windows avisar que o arquivo veio da internet, confirme em
   "Executar". O instalador mostra o progresso em 6 etapas:
   1. **Python**: usa um Python 3.11–3.13 (64 bits) que já exista. Se não houver, baixa a distribuição oficial do
      CPython 3.13 publicada pela Python Software Foundation (nuget.org), confere o SHA-512 oficial e a assinatura
      digital da PSF e a coloca em `%LOCALAPPDATA%\Programs\BelonNewsSearch\Python313`. Não precisa de
      administrador e não altera o PATH, o registro nem outras versões do Python.
   2. ambiente virtual · 3. dependências · 4. modelos de tradução · 5. modelo de classificação
      (~400 MB no total, só na primeira vez)
   6. **atalho "Belon News Search"** na área de trabalho.
3. Use o atalho: ele liga o motor em segundo plano (sem janela) e abre a pesquisa no navegador
   (http://127.0.0.1:8000). Para desligar o motor: `parar.cmd`.

Se a instalação for interrompida (queda de internet, computador desligado), basta rodar `instalar.cmd` de novo: ele
continua de onde parou, inclusive downloads pela metade, e não baixa outra vez o que já está correto. Em caso de
falha, a mensagem diz a etapa e o motivo. O instalador não muda políticas de segurança do Windows. Se o computador
for corporativo e bloquear scripts ou downloads, ele para e avisa, sem tentar contornar o bloqueio.

> Abrir o arquivo HTML diretamente não funciona: a página precisa do motor local, que é quem faz as pesquisas.
> Não mova a pasta depois de instalar (o atalho aponta para ela). Se mover, rode `instalar.cmd` de novo.
> Para desinstalar: apague a pasta do projeto, o atalho e `%LOCALAPPDATA%\Programs\BelonNewsSearch`.

Arquitetura, decisões e limitações: [CLAUDE.md](CLAUDE.md). Validação com testes reais:
[docs/RELATORIO_VALIDACAO.md](docs/RELATORIO_VALIDACAO.md).
