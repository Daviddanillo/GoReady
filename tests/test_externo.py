from datetime import date

import httpx
import pytest

from app import externo


class RespostaFalsa:
    def __init__(self, status_code, dados=None):
        self.status_code = status_code
        self._dados = dados
        self.is_success = 200 <= status_code < 300

    def json(self):
        return self._dados


def test_cache_evita_chamar_a_api_duas_vezes(monkeypatch):
    chamadas = []

    def get_falso(url, **kwargs):
        chamadas.append(url)
        return RespostaFalsa(200, {"base": "BRL", "date": "2030-01-01", "rates": {"JPY": 28.0}})

    monkeypatch.setattr(httpx, "get", get_falso)

    externo.buscar_cotacao("JPY")
    externo.buscar_cotacao("JPY")

    assert len(chamadas) == 1


def test_moeda_nao_suportada_retorna_none(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda url, **kwargs: RespostaFalsa(404))

    assert externo.buscar_cotacao("ARS") is None


def test_timeout_vira_servico_indisponivel(monkeypatch):
    def get_lento(url, **kwargs):
        raise httpx.ReadTimeout("demorou demais")

    monkeypatch.setattr(httpx, "get", get_lento)

    with pytest.raises(externo.ServicoIndisponivel):
        externo.buscar_cotacao("JPY")


def test_clima_tipico_consulta_o_ano_anterior_e_mantem_as_datas_da_viagem(monkeypatch):
    parametros = {}

    def get_falso(url, params, **kwargs):
        parametros.update(params)
        return RespostaFalsa(
            200,
            {
                "daily": {
                    "temperature_2m_min": [10.0],
                    "temperature_2m_max": [20.0],
                    "precipitation_sum": [None],
                }
            },
        )

    monkeypatch.setattr(httpx, "get", get_falso)

    clima = externo.buscar_clima(1.0, 2.0, date(2030, 7, 10), date(2030, 7, 10), "clima_tipico")

    assert parametros["start_date"] == "2029-07-10"
    assert clima["dias"] == [{"data": "2030-07-10", "min": 10.0, "max": 20.0, "chuva_mm": 0.0}]
