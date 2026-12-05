"""Chamadas às APIs públicas usadas no guia.

Todas são gratuitas e não precisam de chave. Cada chamada tem timeout e as respostas
ficam em cache na memória para não repetir requisições.
"""

import logging
import time
from datetime import date, timedelta

import httpx

logger = logging.getLogger(__name__)

TIMEOUT = 5.0
# A Wikipedia exige um User-Agent com contato do projeto
HEADERS = {"User-Agent": "GoReady/1.0 (https://github.com/Daviddanillo/GoReady)"}

UMA_HORA = 3600
UM_DIA = 24 * UMA_HORA

_cache: dict[tuple, tuple[float, object]] = {}


class ServicoIndisponivel(Exception):
    """Uma API externa não respondeu ou respondeu com erro."""


def limpar_cache() -> None:
    _cache.clear()


def _get_json(url: str, params: dict, ttl: int):
    """Faz um GET e devolve o JSON. Devolve None se a API responder 404."""
    chave = (url, tuple(sorted(params.items())))
    agora = time.monotonic()
    if chave in _cache and _cache[chave][0] > agora:
        return _cache[chave][1]

    inicio = time.perf_counter()
    try:
        resposta = httpx.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
    except httpx.HTTPError as erro:
        logger.warning("falha ao chamar %s: %s", url, erro)
        raise ServicoIndisponivel(url) from erro
    duracao = (time.perf_counter() - inicio) * 1000
    logger.info("api externa %s status=%s duracao_ms=%.0f", url, resposta.status_code, duracao)

    if resposta.status_code == 404:
        dados = None
    elif resposta.is_success:
        dados = resposta.json()
    else:
        raise ServicoIndisponivel(url)

    _cache[chave] = (agora + ttl, dados)
    return dados


def buscar_cidade(nome: str, codigo_pais: str) -> dict | None:
    dados = _get_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": nome, "countryCode": codigo_pais, "count": 1, "language": "pt"},
        UM_DIA,
    )
    resultados = (dados or {}).get("results") or []
    if not resultados:
        return None
    cidade = resultados[0]
    return {
        "nome": cidade["name"],
        "latitude": cidade["latitude"],
        "longitude": cidade["longitude"],
        "fuso": cidade.get("timezone"),
    }


def _ano_anterior(dia: date) -> date:
    try:
        return dia.replace(year=dia.year - 1)
    except ValueError:  # 29 de fevereiro
        return dia.replace(year=dia.year - 1, day=28)


def buscar_clima(latitude: float, longitude: float, ida: date, volta: date, fonte: str) -> dict:
    """Busca o clima dia a dia.

    fonte="previsao": previsão real (até 16 dias à frente).
    fonte="clima_tipico": o que aconteceu nas mesmas datas do ano anterior.
    """
    if fonte == "previsao":
        url = "https://api.open-meteo.com/v1/forecast"
        inicio, fim = ida, volta
    else:
        url = "https://archive-api.open-meteo.com/v1/archive"
        inicio, fim = _ano_anterior(ida), _ano_anterior(volta)

    dados = _get_json(
        url,
        {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": inicio.isoformat(),
            "end_date": fim.isoformat(),
            "daily": "temperature_2m_min,temperature_2m_max,precipitation_sum",
            "timezone": "auto",
        },
        UMA_HORA,
    )
    diario = (dados or {}).get("daily") or {}
    minimas = diario.get("temperature_2m_min", [])
    maximas = diario.get("temperature_2m_max", [])
    chuvas = diario.get("precipitation_sum", [])

    dias = []
    for i in range(len(minimas)):
        dias.append(
            {
                "data": (ida + timedelta(days=i)).isoformat(),
                "min": minimas[i],
                "max": maximas[i],
                "chuva_mm": chuvas[i] or 0.0,
            }
        )
    return {"fonte": fonte, "dias": dias}


def buscar_cotacao(moeda: str) -> dict | None:
    """Quanto vale 1 real na moeda do destino. None se a moeda não for suportada."""
    dados = _get_json(
        "https://api.frankfurter.dev/v1/latest", {"base": "BRL", "symbols": moeda}, UMA_HORA
    )
    if not dados or moeda not in dados.get("rates", {}):
        return None
    return {"de": "BRL", "para": moeda, "valor": dados["rates"][moeda], "data": dados["date"]}


def buscar_resumo(titulo: str) -> str | None:
    dados = _get_json(
        "https://pt.wikipedia.org/w/api.php",
        {
            "action": "query",
            "prop": "extracts",
            "exintro": 1,
            "explaintext": 1,
            "redirects": 1,
            "titles": titulo,
            "format": "json",
        },
        UM_DIA,
    )
    paginas = (dados or {}).get("query", {}).get("pages", {})
    for pagina in paginas.values():
        texto = (pagina.get("extract") or "").strip()
        if texto:
            return texto.split("\n")[0]
    return None


def buscar_atracoes(latitude: float, longitude: float, cidade: str) -> list[str]:
    """Lugares com artigo na Wikipedia em um raio de 10 km da cidade."""
    dados = _get_json(
        "https://pt.wikipedia.org/w/api.php",
        {
            "action": "query",
            "list": "geosearch",
            "gscoord": f"{latitude}|{longitude}",
            "gsradius": 10000,
            "gslimit": 10,
            "format": "json",
        },
        UM_DIA,
    )
    lugares = (dados or {}).get("query", {}).get("geosearch", [])
    return [lugar["title"] for lugar in lugares if lugar["title"] != cidade]
