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


def test_portugal_nao_exige_visto_por_ser_espaco_schengen():
    visto = paises.buscar_pais("PT")["visto"]

    assert visto["exigido"] is False
    assert "Schengen" in visto["observacao"]


def test_tabela_tem_pelo_menos_10_paises():
    assert len(paises.listar_codigos()) >= 10


def test_todos_os_paises_tem_os_campos_obrigatorios():
    for codigo in paises.listar_codigos():
        pais = paises.buscar_pais(codigo)
        for campo in ("nome", "capital", "idioma", "moeda", "visto"):
            assert pais[campo] is not None, f"{codigo} sem {campo}"
        assert isinstance(pais["visto"]["exigido"], bool)
