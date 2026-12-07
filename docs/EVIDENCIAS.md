# Evidências

Repositório: https://github.com/Daviddanillo/GoReady

## Pipeline

| Evidência | Link | Observação |
|---|---|---|
| Execução com sucesso | [run #27](https://github.com/Daviddanillo/GoReady/actions/runs/47898225749) | merge do PR #15 na `main`: test, security e build verdes |
| Execução com falha | [run #15](https://github.com/Daviddanillo/GoReady/actions/runs/47693285248/job/146220434712) | PR #12: falha no passo `Testes (pytest)` do job `test`, e o build nem roda |
| Execução com sucesso após a correção | [run #17](https://github.com/Daviddanillo/GoReady/actions/runs/47693869222) | mesmo PR #12, depois do commit de correção |
| Resultado dos testes (artefato `resultado-testes`) | [artefato](https://github.com/Daviddanillo/GoReady/actions/runs/47898225749/artifacts/16093144255) | relatório JUnit do pytest |
| Publicação da `1.0.0` | [run #19](https://github.com/Daviddanillo/GoReady/actions/runs/47694415459) | disparada pela tag `v1.0.0` |
| Publicação da `1.1.0` | [run #28](https://github.com/Daviddanillo/GoReady/actions/runs/47898750910) | disparada pela tag `v1.1.0` |

## Pull Requests e revisões

Todos os PRs foram integrados na `main` com merge commit, pipeline verde e aprovação de outro
integrante. Lista completa: https://github.com/Daviddanillo/GoReady/pulls?q=is%3Apr+is%3Aclosed

| PR | Tema | Autor | Revisor |
|---|---|---|---|
| [#1](https://github.com/Daviddanillo/GoReady/pull/1) | CRUD de viagens | David | Adan |
| [#2](https://github.com/Daviddanillo/GoReady/pull/2) | guia da viagem (clima, cotação, resumo, atrações) | David | Heitor |
| [#3](https://github.com/Daviddanillo/GoReady/pull/3) | testes automatizados | David | Adan |
| [#4](https://github.com/Daviddanillo/GoReady/pull/4) | logs, tratamento de erros e /metrics | David | Heitor |
| [#5](https://github.com/Daviddanillo/GoReady/pull/5) | Dockerfile multi-stage | David | Adan |
| [#6](https://github.com/Daviddanillo/GoReady/pull/6) | pipeline de CI/CD | David | Heitor |
| [#7](https://github.com/Daviddanillo/GoReady/pull/7) | mais países na tabela de vistos | David | Adan |
| [#8](https://github.com/Daviddanillo/GoReady/pull/8) | limite de 30 dias por viagem | David | Heitor |
| [#9](https://github.com/Daviddanillo/GoReady/pull/9) | scan da imagem com Trivy | David | Adan |
| [#10](https://github.com/Daviddanillo/GoReady/pull/10) | Docker Compose | Adan | Heitor |
| [#11](https://github.com/Daviddanillo/GoReady/pull/11) | pip-audit e Bandit no pipeline | Heitor | David |
| [#12](https://github.com/Daviddanillo/GoReady/pull/12) | demonstração de falha no CI e correção | Heitor | David |
| [#13](https://github.com/Daviddanillo/GoReady/pull/13) | correção do Compose e do .env.example | Adan | David |
| [#14](https://github.com/Daviddanillo/GoReady/pull/14) | indentação do Compose | David | Adan |
| [#15](https://github.com/Daviddanillo/GoReady/pull/15) | o que levar na mala (v1.1.0) | David | Heitor |

## Artefato

| Evidência | Link |
|---|---|
| Pacote `goready` no GHCR | https://github.com/Daviddanillo/GoReady/pkgs/container/goready |
| Tag `1.0.0` | `ghcr.io/daviddanillo/goready:1.0.0` (tag git [`v1.0.0`](https://github.com/Daviddanillo/GoReady/tree/v1.0.0)) |
| Tag `1.1.0` | `ghcr.io/daviddanillo/goready:1.1.0` (tag git [`v1.1.0`](https://github.com/Daviddanillo/GoReady/tree/v1.1.0)) |

## Implantação, atualização e rollback

Feitos com Docker Compose, usando as imagens publicadas pelo pipeline, sem build local.

| Momento | Saída esperada | Print |
|---|---|---|
| Implantação da v1.0.0 | `{"version":"1.0.0"}` | [01_deploy_v1.0.0.png](evidencias/01_deploy_v1.0.0.png) |
| Atualização para a v1.1.0 | `{"version":"1.1.0"}` e o campo `o_que_levar` no guia | [02_deploy_v1.1.0.png](evidencias/02_deploy_v1.1.0.png) |
| Rollback para a v1.0.0 | `{"version":"1.0.0"}` e o guia sem `o_que_levar` | [03_rollback_v1.0.0.png](evidencias/03_rollback_v1.0.0.png) |

### Implantação da v1.0.0

![Implantação da v1.0.0](evidencias/01_deploy_v1.0.0.png)

### Atualização para a v1.1.0

![Atualização para a v1.1.0](evidencias/02_deploy_v1.1.0.png)

### Rollback para a v1.0.0

![Rollback para a v1.0.0](evidencias/03_rollback_v1.0.0.png)

## Observabilidade

O mesmo print mostra as três evidências: `docker compose ps` com o container `healthy`,
`docker compose logs api` com uma linha por requisição (método, caminho, status e duração) e o
contador `http_requests_total` do `/metrics`, separado por rota, método e status.

![Observabilidade](evidencias/04_observabilidade.png)
