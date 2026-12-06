"""Tabela própria de países.

Guarda dados básicos e a exigência de visto para brasileiros. Visto muda com o tempo,
por isso a resposta sempre traz a data da última conferência e um aviso.
"""

import json
from functools import cache
from pathlib import Path

ARQUIVO = Path(__file__).parent / "data" / "paises.json"
AVISO_VISTO = "Confirme no consulado antes de viajar"


@cache
def carregar_tabela() -> dict:
    return json.loads(ARQUIVO.read_text(encoding="utf-8"))


def listar_codigos() -> list[str]:
    return sorted(carregar_tabela()["paises"])


def buscar_pais(codigo: str) -> dict | None:
    tabela = carregar_tabela()
    pais = tabela["paises"].get(codigo.upper())
    if pais is None:
        return None
    visto = {
        **pais["visto"],
        "atualizado_em": tabela["atualizado_em"],
        "fonte": tabela["fonte_visto"],
        "aviso": AVISO_VISTO,
    }
    return {"codigo": codigo.upper(), **pais, "visto": visto}
