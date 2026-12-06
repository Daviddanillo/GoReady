import logging

from fastapi.testclient import TestClient

from app import main


def test_metrics_expoe_metricas_prometheus(client):
    client.get("/health")

    resposta = client.get("/metrics")

    assert resposta.status_code == 200
    assert "http_requests_total" in resposta.text


def test_requisicao_gera_log_com_metodo_caminho_e_status(client, caplog):
    with caplog.at_level(logging.INFO, logger="goready"):
        client.get("/health")

    assert any("GET /health status=200" in m for m in caplog.messages)


def test_erro_inesperado_retorna_500_sem_detalhes_internos(monkeypatch, caplog):
    def explode():
        raise RuntimeError("senha=123 detalhe interno")

    monkeypatch.setattr(main.repository, "listar", explode)
    client = TestClient(main.app, raise_server_exceptions=False)

    with caplog.at_level(logging.ERROR, logger="goready"):
        resposta = client.get("/viagens")

    assert resposta.status_code == 500
    assert resposta.json() == {"detail": "Erro interno do servidor"}
    assert "detalhe interno" not in resposta.text
    assert any(r.levelno == logging.ERROR for r in caplog.records)
