import pytest
from fastapi.testclient import TestClient

from app import externo
from app.main import app
from app.repository import repository


@pytest.fixture(autouse=True)
def estado_limpo():
    repository.limpar()
    externo.limpar_cache()
    yield
    repository.limpar()
    externo.limpar_cache()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def viagem_japao():
    return {"pais": "JP", "cidade": "Tokyo", "data_ida": "2030-04-05", "data_volta": "2030-04-07"}


@pytest.fixture
def apis_falsas(monkeypatch):
    """Substitui as APIs externas por respostas fixas: os testes não usam internet."""
    toquio = {"nome": "Tóquio", "latitude": 35.68, "longitude": 139.69, "fuso": "Asia/Tokyo"}
    monkeypatch.setattr(externo, "buscar_cidade", lambda nome, pais: toquio)
    monkeypatch.setattr(
        externo,
        "buscar_clima",
        lambda lat, lon, ida, volta, fonte: {
            "fonte": fonte,
            "dias": [{"data": ida.isoformat(), "min": 9.0, "max": 18.0, "chuva_mm": 0.0}],
        },
    )
    monkeypatch.setattr(
        externo,
        "buscar_cotacao",
        lambda moeda: {"de": "BRL", "para": moeda, "valor": 28.0, "data": "2030-01-01"},
    )
    monkeypatch.setattr(externo, "buscar_resumo", lambda titulo: "Tóquio é a capital do Japão.")
    monkeypatch.setattr(
        externo, "buscar_atracoes", lambda lat, lon, cidade: ["Senso-ji", "Meiji Jingu"]
    )
