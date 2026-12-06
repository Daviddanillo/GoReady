def test_criar_viagem_valida_retorna_201(client, viagem_japao):
    resposta = client.post("/viagens", json=viagem_japao)

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["id"] == 1
    assert corpo["pais"] == "JP"
    assert corpo["cidade"] == "Tokyo"
    assert "criada_em" in corpo


def test_codigo_do_pais_e_convertido_para_maiusculo(client, viagem_japao):
    viagem_japao["pais"] = "jp"

    assert client.post("/viagens", json=viagem_japao).json()["pais"] == "JP"


def test_criar_viagem_com_cidade_vazia_retorna_422(client, viagem_japao):
    viagem_japao["cidade"] = "   "

    assert client.post("/viagens", json=viagem_japao).status_code == 422


def test_criar_viagem_com_codigo_de_pais_invalido_retorna_422(client, viagem_japao):
    viagem_japao["pais"] = "JPN"

    assert client.post("/viagens", json=viagem_japao).status_code == 422


def test_criar_viagem_com_volta_antes_da_ida_retorna_422(client, viagem_japao):
    viagem_japao["data_volta"] = "2030-04-01"

    assert client.post("/viagens", json=viagem_japao).status_code == 422


def test_listar_viagens_retorna_as_viagens_criadas(client, viagem_japao):
    client.post("/viagens", json=viagem_japao)
    client.post("/viagens", json={**viagem_japao, "cidade": "Kyoto"})

    cidades = [v["cidade"] for v in client.get("/viagens").json()]

    assert cidades == ["Tokyo", "Kyoto"]


def test_buscar_viagem_inexistente_retorna_404(client):
    assert client.get("/viagens/999").status_code == 404


def test_atualizar_viagem_altera_os_dados(client, viagem_japao):
    client.post("/viagens", json=viagem_japao)

    resposta = client.put("/viagens/1", json={**viagem_japao, "cidade": "Osaka"})

    assert resposta.status_code == 200
    assert resposta.json()["cidade"] == "Osaka"
    assert client.get("/viagens/1").json()["cidade"] == "Osaka"


def test_atualizar_viagem_inexistente_retorna_404(client, viagem_japao):
    assert client.put("/viagens/42", json=viagem_japao).status_code == 404


def test_remover_viagem_e_depois_buscar_retorna_404(client, viagem_japao):
    client.post("/viagens", json=viagem_japao)

    assert client.delete("/viagens/1").status_code == 204
    assert client.get("/viagens/1").status_code == 404
    assert client.delete("/viagens/1").status_code == 404


def test_criar_viagem_com_mais_de_30_dias_retorna_422(client, viagem_japao):
    viagem_japao["data_ida"] = "2030-04-01"
    viagem_japao["data_volta"] = "2030-05-02"

    assert client.post("/viagens", json=viagem_japao).status_code == 422


def test_criar_viagem_com_exatamente_30_dias_retorna_201(client, viagem_japao):
    viagem_japao["data_ida"] = "2030-04-01"
    viagem_japao["data_volta"] = "2030-05-01"

    assert client.post("/viagens", json=viagem_japao).status_code == 201
