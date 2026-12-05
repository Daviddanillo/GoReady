"""Monta o guia de uma viagem juntando a tabela de países e as APIs externas.

Se uma API externa falhar, aquela parte fica vazia e entra um aviso. O resto do guia
continua funcionando.
"""

from datetime import date, timedelta

from app import externo, paises
from app.levar import o_que_levar
from app.models import Viagem

DIAS_DE_PREVISAO = 15


def escolher_fonte_clima(ida: date, volta: date, hoje: date) -> str:
    """Previsão só existe para os próximos dias. Fora disso usamos o clima típico."""
    if ida >= hoje and volta <= hoje + timedelta(days=DIAS_DE_PREVISAO):
        return "previsao"
    return "clima_tipico"


def _tentar(funcao, *args, avisos: list[str], o_que: str):
    try:
        return funcao(*args)
    except externo.ServicoIndisponivel:
        avisos.append(f"Não foi possível obter {o_que} agora")
        return None


def montar_guia(viagem: Viagem, hoje: date | None = None) -> dict:
    hoje = hoje or date.today()
    avisos: list[str] = []
    guia = {
        "viagem": viagem.model_dump(mode="json"),
        "pais": None,
        "cotacao": None,
        "cidade": None,
        "clima": None,
        "o_que_levar": [],
        "resumo": None,
        "o_que_fazer": [],
        "avisos": avisos,
    }

    pais = paises.buscar_pais(viagem.pais)
    if pais is None:
        avisos.append(f"País {viagem.pais} ainda não está na nossa tabela (moeda e visto)")
    else:
        guia["pais"] = pais
        cotacao = _tentar(externo.buscar_cotacao, pais["moeda"], avisos=avisos, o_que="a cotação")
        if cotacao is None and not any("cotação" in a for a in avisos):
            avisos.append(f"Cotação indisponível para {pais['moeda']}")
        guia["cotacao"] = cotacao

    cidade = _tentar(
        externo.buscar_cidade, viagem.cidade, viagem.pais, avisos=avisos, o_que="a cidade"
    )
    if cidade is None:
        if not any("cidade" in a for a in avisos):
            avisos.append(f"Cidade {viagem.cidade} não encontrada")
        return guia
    guia["cidade"] = cidade

    fonte = escolher_fonte_clima(viagem.data_ida, viagem.data_volta, hoje)
    guia["clima"] = _tentar(
        externo.buscar_clima,
        cidade["latitude"],
        cidade["longitude"],
        viagem.data_ida,
        viagem.data_volta,
        fonte,
        avisos=avisos,
        o_que="o clima",
    )
    if guia["clima"]:
        guia["o_que_levar"] = o_que_levar(guia["clima"]["dias"])
    guia["resumo"] = _tentar(externo.buscar_resumo, cidade["nome"], avisos=avisos, o_que="o resumo")
    guia["o_que_fazer"] = (
        _tentar(
            externo.buscar_atracoes,
            cidade["latitude"],
            cidade["longitude"],
            cidade["nome"],
            avisos=avisos,
            o_que="o que fazer",
        )
        or []
    )
    return guia
