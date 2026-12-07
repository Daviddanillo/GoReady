from app.levar import o_que_levar


def dia(minima=15.0, maxima=22.0, chuva=0.0):
    return {"data": "2030-01-01", "min": minima, "max": maxima, "chuva_mm": chuva}


def test_dia_frio_sugere_casaco():
    assert "casaco" in o_que_levar([dia(minima=8)])


def test_temperatura_negativa_sugere_roupa_termica_em_vez_de_casaco():
    itens = o_que_levar([dia(minima=-3)])

    assert "roupa térmica, luvas e gorro" in itens
    assert "casaco" not in itens


def test_dia_de_chuva_sugere_guarda_chuva():
    assert "guarda-chuva" in o_que_levar([dia(chuva=5)])


def test_dia_quente_sugere_protetor_solar():
    assert "protetor solar e roupas leves" in o_que_levar([dia(maxima=33)])


def test_clima_ameno_nao_sugere_nada():
    assert o_que_levar([dia(), dia()]) == []


def test_guia_traz_o_que_levar(client, viagem_japao, apis_falsas):
    client.post("/viagens", json=viagem_japao)

    guia = client.get("/viagens/1/guia").json()

    assert guia["o_que_levar"] == ["casaco"]
