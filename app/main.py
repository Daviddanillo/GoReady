import logging
import time

from fastapi import FastAPI, HTTPException, Path, Request, Response, status
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator

from app import paises
from app.config import get_settings
from app.externo import ServicoIndisponivel
from app.guia import montar_guia
from app.logging_config import configurar_logs
from app.models import Viagem, ViagemEntrada
from app.repository import repository

settings = get_settings()
configurar_logs(settings.log_level)
logger = logging.getLogger("goready")

app = FastAPI(
    title="GoReady",
    description="Informações de viagem reunidas em um só lugar.",
    version=settings.app_version,
)
Instrumentator().instrument(app).expose(app, include_in_schema=False)


@app.middleware("http")
async def registrar_requisicao(request: Request, call_next):
    inicio = time.perf_counter()
    try:
        resposta = await call_next(request)
    except Exception:
        logger.exception("erro não tratado em %s %s", request.method, request.url.path)
        resposta = JSONResponse(status_code=500, content={"detail": "Erro interno do servidor"})
    duracao = (time.perf_counter() - inicio) * 1000
    logger.info(
        "%s %s status=%s duracao_ms=%.1f",
        request.method,
        request.url.path,
        resposta.status_code,
        duracao,
    )
    return resposta


@app.exception_handler(ServicoIndisponivel)
def servico_indisponivel(request: Request, erro: ServicoIndisponivel):
    logger.warning("serviço externo indisponível: %s", erro)
    return JSONResponse(status_code=503, content={"detail": "Serviço externo indisponível"})


def viagem_nao_encontrada(viagem_id: int) -> HTTPException:
    return HTTPException(status_code=404, detail=f"Viagem {viagem_id} não encontrada")


@app.get("/health", tags=["infra"])
def health():
    return {"status": "ok"}


@app.get("/version", tags=["infra"])
def version():
    return {"version": get_settings().app_version}


@app.get("/viagens", response_model=list[Viagem], tags=["viagens"])
def listar_viagens():
    return repository.listar()


@app.post("/viagens", response_model=Viagem, status_code=201, tags=["viagens"])
def criar_viagem(dados: ViagemEntrada):
    return repository.criar(dados)


@app.get("/viagens/{viagem_id}", response_model=Viagem, tags=["viagens"])
def buscar_viagem(viagem_id: int):
    viagem = repository.buscar(viagem_id)
    if viagem is None:
        raise viagem_nao_encontrada(viagem_id)
    return viagem


@app.put("/viagens/{viagem_id}", response_model=Viagem, tags=["viagens"])
def atualizar_viagem(viagem_id: int, dados: ViagemEntrada):
    viagem = repository.atualizar(viagem_id, dados)
    if viagem is None:
        raise viagem_nao_encontrada(viagem_id)
    return viagem


@app.delete("/viagens/{viagem_id}", status_code=204, tags=["viagens"])
def remover_viagem(viagem_id: int):
    if not repository.remover(viagem_id):
        raise viagem_nao_encontrada(viagem_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/viagens/{viagem_id}/guia", tags=["viagens"])
def guia_da_viagem(viagem_id: int):
    viagem = repository.buscar(viagem_id)
    if viagem is None:
        raise viagem_nao_encontrada(viagem_id)
    return montar_guia(viagem)


@app.get("/paises", tags=["paises"])
def listar_paises():
    return {"paises": paises.listar_codigos()}


@app.get("/paises/{codigo}", tags=["paises"])
def buscar_pais(codigo: str = Path(pattern=r"^[A-Za-z]{2}$")):
    pais = paises.buscar_pais(codigo)
    if pais is None:
        raise HTTPException(status_code=404, detail=f"País {codigo.upper()} não está na tabela")
    return pais
