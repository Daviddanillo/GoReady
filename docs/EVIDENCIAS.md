# Evidências

## Pipeline

| Evidência | Link | Observação |
|---|---|---|
| Execução com sucesso | | |
| Execução com falha | | passo `Testes (pytest)` do job `test` |
| Execução com sucesso após a correção | | |
| Resultado dos testes (artefato `resultado-testes`) | | |

## Pull Requests e revisões

| PR | Autor | Revisor | Link |
|---|---|---|---|
| | | | |

## Artefato

| Evidência | Link |
|---|---|
| Pacote `goready` no GHCR | |
| Tag `1.0.0` | |
| Tag `1.1.0` | |

## Implantação, atualização e rollback

Prints do terminal mostrando `/version` em cada momento:

| Momento | Saída esperada | Print |
|---|---|---|
| Implantação da v1.0.0 | `{"version":"1.0.0"}` | |
| Atualização para a v1.1.0 | `{"version":"1.1.0"}` | |
| Rollback para a v1.0.0 | `{"version":"1.0.0"}` | |

## Observabilidade

| Evidência | Print |
|---|---|
| `docker compose ps` mostrando `healthy` | |
| `docker compose logs api` com as requisições | |
| `/metrics` | |
