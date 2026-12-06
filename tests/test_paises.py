from app import paises


def test_japao_nao_exige_visto():
    assert paises.buscar_pais("JP")["visto"]["exigido"] is False


def test_estados_unidos_exige_visto():
    assert paises.buscar_pais("US")["visto"]["exigido"] is True


def test_pais_fora_da_tabela_retorna_none():
    assert paises.buscar_pais("XX") is None


def test_visto_sempre_traz_aviso_e_data_de_atualizacao():
    visto = paises.buscar_pais("jp")["visto"]

    assert visto["aviso"]
    assert visto["atualizado_em"]


def test_endpoint_pais_existente_retorna_moeda_e_visto(client):
    corpo = client.get("/paises/JP").json()

    assert corpo["moeda"] == "JPY"
    assert "visto" in corpo


def test_endpoint_pais_fora_da_tabela_retorna_404(client):
    assert client.get("/paises/XX").status_code == 404


def test_endpoint_pais_com_codigo_invalido_retorna_422(client):
    assert client.get("/paises/JAPAO").status_code == 422
