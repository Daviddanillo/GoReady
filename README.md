# GoReady

![CI/CD](https://github.com/Daviddanillo/GoReady/actions/workflows/ci-cd.yml/badge.svg)

API que reúne em um só lugar o que normalmente se pesquisa antes de uma viagem. Você cadastra o
país, a cidade e as datas, e o GoReady devolve um guia com:

- clima nos dias da viagem;
- moeda do país e cotação do real;
- o que fazer na cidade (lugares próximos com artigo na Wikipedia);
- resumo da cidade;
- se brasileiros precisam de visto;
- o que levar na mala, de acordo com o clima.

O objetivo do projeto é aplicar práticas de DevOps: versionamento, integração contínua, testes
automatizados, artefato Docker, entrega, implantação, segurança e observabilidade. Não há frontend.

## Sumário

1. [Integrantes](#integrantes)
2. [Tecnologias](#tecnologias)
3. [Como executar](#como-executar)
4. [Como testar a API](#como-testar-a-api)
5. [Versionamento e branches](#versionamento-e-branches)
6. [Pipeline de CI/CD](#pipeline-de-cicd)
7. [Testes automatizados](#testes-automatizados)
8. [Artefato](#artefato)
9. [Implantação, atualização e rollback](#implantação-atualização-e-rollback)
10. [Infraestrutura e configuração](#infraestrutura-e-configuração)
11. [Segurança](#segurança)
12. [Observabilidade](#observabilidade)
13. [Evidências](#evidências)

## Integrantes

| Integrante | GitHub | Principais contribuições |
|---|---|---|
| David Danillo Gomes Braga | [`Daviddanillo`](https://github.com/Daviddanillo) | API, testes, Dockerfile, pipeline de CI/CD, Trivy e documentação |
| Adan Couto | [`adancouto`](https://github.com/adancouto) | Docker Compose, `.env.example`, revisões |
| Heitor Santos | [`HeitorSantos2006`](https://github.com/HeitorSantos2006) | pip-audit e Bandit no pipeline, demonstração de falha no CI, revisões |

## Tecnologias

| Ferramenta | Uso |
|---|---|
| Python 3.12 e FastAPI | API REST |
| Uvicorn | servidor da aplicação |
| httpx | chamadas às APIs externas |
| pytest | testes automatizados |
| Ruff | lint |
| pip-audit, Bandit e Trivy | verificações de segurança |
| Docker e Docker Compose | artefato e execução reproduzível |
| GitHub Actions | pipeline de CI/CD |
| GitHub Container Registry (GHCR) | registro da imagem |
| prometheus-fastapi-instrumentator | métricas em `/metrics` |

**Fontes de dados**, todas públicas e sem chave:

| Dado | Fonte |
|---|---|
| Coordenadas e fuso da cidade | Open-Meteo Geocoding |
| Clima | Open-Meteo (previsão e histórico) |
| Cotação | Frankfurter (taxas do Banco Central Europeu) |
| Resumo e o que fazer | Wikipedia em português |
| Moeda, idioma, capital e visto | tabela própria em `app/data/paises.json` |

## Como executar

### Com Docker Compose (recomendado)

```bash
cp .env.example .env
docker compose up --build
```

A API sobe em http://localhost:8000 e a documentação interativa fica em http://localhost:8000/docs.

### A partir da imagem publicada

```bash
docker run -p 8000:8000 ghcr.io/daviddanillo/goready:1.0.0
```

### Sem Docker

Requer Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

## Como testar a API

O jeito mais fácil é pelo `/docs`, que permite chamar cada endpoint pelo navegador. Pelo terminal:

| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | saúde da aplicação |
| GET | `/version` | versão em execução |
| GET | `/metrics` | métricas no formato do Prometheus |
| GET | `/paises` | países disponíveis na tabela |
| GET | `/paises/{codigo}` | moeda, idioma, capital e visto de um país |
| GET | `/viagens` | lista as viagens |
| POST | `/viagens` | cria uma viagem |
| GET | `/viagens/{id}` | busca uma viagem |
| PUT | `/viagens/{id}` | altera uma viagem |
| DELETE | `/viagens/{id}` | remove uma viagem |
| GET | `/viagens/{id}/guia` | guia completo da viagem |

```bash
curl http://localhost:8000/health
curl http://localhost:8000/version
curl http://localhost:8000/paises/JP

curl -X POST http://localhost:8000/viagens \
  -H "Content-Type: application/json" \
  -d '{"pais": "JP", "cidade": "Tokyo", "data_ida": "2027-04-05", "data_volta": "2027-04-12"}'

curl http://localhost:8000/viagens
curl http://localhost:8000/viagens/1/guia

curl -X PUT http://localhost:8000/viagens/1 \
  -H "Content-Type: application/json" \
  -d '{"pais": "JP", "cidade": "Kyoto", "data_ida": "2027-04-05", "data_volta": "2027-04-12"}'

curl -X DELETE http://localhost:8000/viagens/1
```

**Regras de validação** (retornam 422): código de país com 2 letras, cidade com 1 a 80
caracteres, volta antes da ida, viagem com mais de 30 dias.

**Clima:** se a viagem acontece nos próximos 15 dias, o guia usa a previsão real. Para datas mais
distantes, usa o "clima típico", ou seja, o clima registrado nas mesmas datas do ano anterior. O
campo `clima.fonte` informa qual dos dois foi usado.

**Limitações:**
- as viagens ficam em memória e somem quando a aplicação reinicia;
- moeda e visto só existem para os países da tabela (`GET /paises` lista quais);
- a cotação só cobre as moedas do Banco Central Europeu (peso argentino, chileno e uruguaio
  ficam de fora e aparecem como aviso);
- a tabela de vistos é uma referência e pode estar desatualizada. Sempre confirme no consulado.

Se uma API externa estiver fora do ar, o guia continua funcionando: a parte que falhou fica vazia
e o motivo aparece no campo `avisos`.

## Versionamento e branches

Usamos **GitHub Flow**:

- a `main` é sempre estável e protegida;
- todo trabalho acontece em uma branch curta (`feature/...`, `fix/...`, `docs/...`);
- a integração é sempre por Pull Request, com revisão de outro integrante e pipeline verde.

**Por que GitHub Flow:** o projeto tem uma única versão em produção e entrega contínua. GitFlow
adicionaria as branches `develop` e `release` sem benefício para um projeto deste tamanho.

Commits seguem o padrão Conventional Commits em português (`feat:`, `fix:`, `test:`, `ci:`,
`docs:`, `chore:`, `sec:`).

| Branch | Conteúdo |
|---|---|
| `feature/api-viagens` | CRUD de viagens |
| `feature/guia-viagem` | tabela de países e integração com as APIs externas |
| `feature/testes-api` | testes automatizados |
| `feature/observabilidade` | logs, tratamento de erros e métricas |
| `feature/docker` | Dockerfile |
| `feature/ci-pipeline` | pipeline do GitHub Actions |
| `feature/docker-compose` | Docker Compose e `.env.example` |
| `feature/tabela-vistos` | mais países na tabela |
| `feature/seguranca-ci` | pip-audit e Bandit no pipeline |
| `feature/limite-duracao-viagem` | viagem de no máximo 30 dias |
| `fix/demonstracao-falha-ci` | falha proposital e correção |
| `feature/trivy-scan` | escaneamento da imagem |
| `feature/o-que-levar` | sugestão do que levar (v1.1.0) |
| `docs/readme-final` | este README |

## Pipeline de CI/CD

Arquivo: [.github/workflows/ci-cd.yml](.github/workflows/ci-cd.yml)

**Gatilhos:** push em qualquer branch, push de tags `v*` e Pull Request para a `main`.

```
push / pull request
  │
  ├── test ────── checkout → Python 3.12 → dependências → ruff → pytest → resultado dos testes
  │
  ├── security ── pip-audit (dependências) → Bandit (código)
  │
  └── build ───── (só roda se test e security passarem)
                  build da imagem → smoke test → Trivy → publicação no GHCR
```

| Etapa | O que garante |
|---|---|
| `ruff` | código sem erros de estilo ou imports quebrados |
| `pytest` | regras de negócio e endpoints funcionando; se um teste falha, o pipeline para |
| `pip-audit` | nenhuma dependência com vulnerabilidade conhecida |
| `Bandit` | nenhum padrão inseguro no código Python |
| build | a imagem Docker é construída a partir do código testado |
| smoke test | o container realmente sobe e responde em `/health` e `/version` |
| Trivy | a imagem final não tem vulnerabilidades críticas ou altas com correção disponível |
| publicação | a imagem vai para o GHCR com tags rastreáveis; não acontece em Pull Requests |

### Demonstração de falha

Para mostrar que o pipeline bloqueia código quebrado, a branch `fix/demonstracao-falha-ci`
adicionou um teste que falha de propósito:

```python
def test_falha_proposital_demonstracao_ci():
    assert 1 + 1 == 3
```

- **Erro:** o passo `Testes (pytest)` do job `test` falhou com `AssertionError: assert 2 == 3`.
- **Como foi identificado:** a execução ficou vermelha na aba Actions e no Pull Request. O log do
  passo `pytest` mostra o nome do teste e a asserção que falhou. Como o `build` depende do `test`,
  nenhuma imagem foi gerada, e a proteção da `main` impediu o merge.
- **Correção:** a asserção foi corrigida para `1 + 1 == 2` em um novo commit, e o pipeline voltou a
  ficar verde.

Links das execuções na seção [Evidências](#evidências).

## Testes automatizados

São mais de 40 testes com pytest, organizados assim:

| Arquivo | O que cobre |
|---|---|
| `test_health.py` | `/health`, `/version` e `/docs` |
| `test_viagens.py` | CRUD de viagens e validações (datas, código do país, cidade, limite de 30 dias) |
| `test_paises.py` | tabela de países e vistos, endpoint `/paises` |
| `test_guia.py` | escolha entre previsão e clima típico, guia completo, guia com API fora do ar |
| `test_externo.py` | cache, timeout, moeda não suportada, consulta do ano anterior |
| `test_levar.py` | regras do que levar na mala |
| `test_observabilidade.py` | logs, `/metrics` e erro 500 sem vazar detalhes |

Os testes **não acessam a internet**: as APIs externas são substituídas por respostas fixas. Assim
os resultados são sempre os mesmos, e o pipeline não quebra se uma API de terceiros cair. Cada teste
começa com o repositório e o cache vazios.

```bash
ruff check .
pytest -v
```

No pipeline, o resultado vai para o arquivo `test-results.xml`, disponível para download em cada
execução do GitHub Actions (artefato `resultado-testes`).

## Artefato

O artefato é uma **imagem Docker**, construída pelo job `build` e publicada no GitHub Container
Registry: `ghcr.io/daviddanillo/goready`.

| Tag | Quando é criada | Para que serve |
|---|---|---|
| `sha-abc1234` | todo push | saber exatamente de qual commit a imagem veio |
| nome da branch (ex.: `main`) | push em branch | última imagem daquela branch |
| `1.0.0`, `1.1.0` | push de tag `v1.0.0`, `v1.1.0` | versões estáveis, usadas no deploy |
| `latest` | push na `main` | última versão da `main` |

A versão fica gravada dentro da imagem (`APP_VERSION`), e o endpoint `/version` mostra qual
artefato está rodando.

**Dockerfile:** construção em duas etapas, imagem base `python:3.12-slim`, usuário sem privilégios
de root e `HEALTHCHECK` chamando `/health`.

## Implantação, atualização e rollback

**Estratégia:** entrega contínua de imagens Docker versionadas, com implantação via Docker Compose.
A imagem que roda no ambiente é a mesma que passou pelo pipeline, sem recompilar nada.

| Etapa | O que acontece | Onde |
|---|---|---|
| Construção | instalar dependências e gerar a imagem | job `build` |
| Teste | lint, testes, pip-audit, Bandit, smoke test e Trivy | jobs `test`, `security` e `build` |
| Entrega | publicar a imagem com tag de versão no GHCR | job `build` (publicação) |
| Implantação | trocar a imagem em execução pela versão escolhida | `docker compose` no ambiente |

### Implantar uma versão

```bash
IMAGE=ghcr.io/daviddanillo/goready:1.0.0 docker compose up -d
curl http://localhost:8000/version        # {"version":"1.0.0"}
```

No PowerShell:

```powershell
$env:IMAGE="ghcr.io/daviddanillo/goready:1.0.0"; docker compose up -d
```

### Atualizar

```bash
git checkout main && git pull
git tag v1.1.0 && git push origin v1.1.0           # o pipeline publica a imagem 1.1.0
IMAGE=ghcr.io/daviddanillo/goready:1.1.0 docker compose up -d
curl http://localhost:8000/version                  # {"version":"1.1.0"}
```

A v1.1.0 adiciona o campo `o_que_levar` no guia da viagem.

### Rollback

```bash
IMAGE=ghcr.io/daviddanillo/goready:1.0.0 docker compose up -d
curl http://localhost:8000/version                  # volta para {"version":"1.0.0"}
```

Funciona porque cada versão publicada continua disponível no GHCR e uma tag de versão nunca é
reaproveitada para outro código. Voltar é só apontar o Compose para a imagem anterior.

## Infraestrutura e configuração

**Requisitos:**
- Docker 24 ou superior, com Docker Compose v2.24 ou superior;
- Git;
- Python 3.12 (opcional, só para rodar sem Docker);
- acesso à internet (para as APIs de clima, cotação e Wikipedia).

**Variáveis de ambiente** (exemplo em [.env.example](.env.example)):

| Variável | Padrão | Descrição |
|---|---|---|
| `APP_VERSION` | `dev` | versão exibida em `/version`; nas imagens publicadas, vem do pipeline |
| `LOG_LEVEL` | `INFO` | nível dos logs (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `IMAGE` | `goready:local` | usada pelo Compose para escolher qual imagem rodar |

O [docker-compose.yml](docker-compose.yml) define o serviço `api` com porta 8000, reinício
automático e healthcheck em `/health`. Sem a variável `IMAGE`, ele constrói a imagem a partir do
código local; com ela, usa a imagem publicada.

## Segurança

| Prática | Como contribui |
|---|---|
| Nenhuma credencial no repositório | `.env` está no `.gitignore` e no `.dockerignore`; a aplicação só usa APIs públicas sem chave |
| `GITHUB_TOKEN` para publicar no GHCR | o token é criado pelo GitHub a cada execução e expira sozinho; nenhuma senha precisa ser guardada |
| Permissões mínimas no workflow | o pipeline só tem leitura do código; só o job `build` pode escrever pacotes |
| pip-audit | impede que uma dependência com vulnerabilidade conhecida chegue à imagem |
| Bandit | encontra padrões inseguros no código, como uso de `eval`, comandos de shell montados com texto do usuário ou senhas escritas no código |
| Trivy | verifica a imagem inteira, incluindo os pacotes do sistema operacional, não só as bibliotecas Python |
| Usuário sem root no container | se a aplicação for explorada, o atacante não tem controle total do container |
| Imagem `slim` em duas etapas | menos pacotes instalados, menos pontos de ataque |
| Pacotes do sistema atualizados no build | correções de segurança do Debian entram na imagem mesmo antes de a imagem base oficial ser atualizada |
| `.dockerignore` | impede que `.env`, `.git` e testes entrem na imagem |
| Erro 500 genérico | o cliente nunca vê stack trace ou detalhes internos; eles ficam só no log |
| Timeout nas chamadas externas | uma API lenta não trava a aplicação |
| Actions de terceiros fixadas | a action do Trivy é fixada pelo hash do commit, evitando que uma versão alterada rode no pipeline |

Se no futuro a aplicação precisar de uma chave, ela vai para os **GitHub Secrets** e para o `.env`
local, nunca para o código.

## Observabilidade

- **Logs na saída padrão**, com nível definido por `LOG_LEVEL`. Cada requisição gera uma linha com
  método, caminho, status e duração. Cada chamada a uma API externa também é registrada com o
  tempo de resposta.
- **Erros não tratados** são registrados com stack trace no nível `ERROR`, e o cliente recebe só
  `{"detail": "Erro interno do servidor"}`.
- **`/health`** é usado pelo `HEALTHCHECK` do Dockerfile e pelo healthcheck do Compose.
- **`/metrics`** expõe métricas no formato do Prometheus (quantidade de requisições, latência e
  status por rota).

Exemplo de log:

```
2026-12-07 19:14:46,865 INFO goready GET /viagens status=200 duracao_ms=5.0
2026-12-07 19:15:02,118 INFO app.externo api externa https://api.frankfurter.dev/v1/latest status=200 duracao_ms=88
```

### Como identificar uma falha depois da implantação

| Situação | Como perceber |
|---|---|
| A aplicação parou de responder | `docker compose ps` mostra o container como `unhealthy` |
| Erros dentro da aplicação | `docker compose logs -f api` mostra as linhas `ERROR` com stack trace |
| Versão errada no ar | `curl http://localhost:8000/version` mostra qual imagem está rodando |
| API externa fora do ar | o guia traz a mensagem em `avisos`, e o log mostra a falha da chamada |

Em um ambiente real, o Prometheus leria o `/metrics` periodicamente e o Grafana mostraria painéis
de requisições, erros e latência. Alertas seriam disparados, por exemplo, quando a taxa de erros
500 passar de 5% ou quando o `/health` parar de responder.

## Evidências

Os links completos estão em [docs/EVIDENCIAS.md](docs/EVIDENCIAS.md).

| Evidência | Link |
|---|---|
| Execução com sucesso do pipeline | [run #27](https://github.com/Daviddanillo/GoReady/actions/runs/47898225749) |
| Execução com falha (passo `pytest`) | [run #15](https://github.com/Daviddanillo/GoReady/actions/runs/47693285248/job/146220434712) |
| Execução com sucesso após a correção | [run #17](https://github.com/Daviddanillo/GoReady/actions/runs/47693869222) |
| Pull Request da demonstração de falha | [#12](https://github.com/Daviddanillo/GoReady/pull/12) |
| Pacote no GHCR com as tags | [ghcr.io/daviddanillo/goready](https://github.com/Daviddanillo/GoReady/pkgs/container/goready) |
| Lista de Pull Requests com revisões | [15 PRs revisados](https://github.com/Daviddanillo/GoReady/pulls?q=is%3Apr+is%3Aclosed) |
| Implantação da v1.0.0 | [print](docs/evidencias/01_deploy_v1.0.0.png) |
| Atualização para a v1.1.0 | [print](docs/evidencias/02_deploy_v1.1.0.png) |
| Rollback para a v1.0.0 | [print](docs/evidencias/03_rollback_v1.0.0.png) |
| Logs, healthcheck e métricas | [print](docs/evidencias/04_observabilidade.png) |

Decisões de projeto registradas em [docs/DECISOES.md](docs/DECISOES.md).
