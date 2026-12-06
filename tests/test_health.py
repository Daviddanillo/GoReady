def test_health_retorna_200_e_status_ok(client):
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_version_retorna_versao_configurada(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.2.3")

    assert client.get("/version").json() == {"version": "1.2.3"}


def test_version_padrao_e_dev(client, monkeypatch):
    monkeypatch.delenv("APP_VERSION", raising=False)

    assert client.get("/version").json() == {"version": "dev"}


def test_documentacao_disponivel_em_docs(client):
    assert client.get("/docs").status_code == 200
