from datetime import date

from app import externo
from app.guia import escolher_fonte_clima

HOJE = date(2030, 1, 1)


def test_viagem_nos_proximos_dias_usa_previsao():
    assert escolher_fonte_clima(date(2030, 1, 5), date(2030, 1, 10), HOJE) == "previsao"


def test_viagem_distante_usa_clima_tipico():
    assert escolher_fonte_clima(date(2030, 6, 1), date(2030, 6, 10), HOJE) == "clima_tipico"


def test_viagem_que_termina_depois_da_janela_de_previsao_usa_clima_tipico():
    assert escolher_fonte_clima(date(2030, 1, 10), date(2030, 1, 20), HOJE) == "clima_tipico"


def test_guia_completo_reune_todas_as_informacoes(client, viagem_japao, apis_falsas):
    client.post("/viagens", json=viagem_japao)

    resposta = client.get("/viagens/1/guia")

    assert resposta.status_code == 200
    guia = resposta.json()
    assert guia["pais"]["moeda"] == "JPY"
    assert guia["cotacao"]["valor"] == 28.0
    assert guia["clima"]["dias"][0]["max"] == 18.0
    assert guia["resumo"].startswith("Tóquio")
    assert "Senso-ji" in guia["o_que_fazer"]
    assert guia["avisos"] == []


def test_guia_de_viagem_inexistente_retorna_404(client):
    assert client.get("/viagens/99/guia").status_code == 404


def test_guia_continua_funcionando_quando_api_de_clima_cai(
    client, viagem_japao, apis_falsas, monkeypatch
):
    def clima_fora_do_ar(*args):
        raise externo.ServicoIndisponivel("open-meteo")

    monkeypatch.setattr(externo, "buscar_clima", clima_fora_do_ar)
    client.post("/viagens", json=viagem_japao)

    resposta = client.get("/viagens/1/guia")

    assert resposta.status_code == 200
    assert resposta.json()["clima"] is None
    assert resposta.json()["cotacao"] is not None
    assert any("clima" in aviso for aviso in resposta.json()["avisos"])


def test_guia_avisa_quando_pais_nao_esta_na_tabela(client, viagem_japao, apis_falsas):
    client.post("/viagens", json={**viagem_japao, "pais": "ZZ"})

    guia = client.get("/viagens/1/guia").json()

    assert guia["pais"] is None
    assert any("ZZ" in aviso for aviso in guia["avisos"])
