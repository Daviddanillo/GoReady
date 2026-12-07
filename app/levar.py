"""Sugestões do que colocar na mala com base no clima da viagem."""


def o_que_levar(dias: list[dict]) -> list[str]:
    itens = []
    if any(dia["min"] < 0 for dia in dias):
        itens.append("roupa térmica, luvas e gorro")
    elif any(dia["min"] < 12 for dia in dias):
        itens.append("casaco")
    if any(dia["chuva_mm"] > 1 for dia in dias):
        itens.append("guarda-chuva")
    if any(dia["max"] > 28 for dia in dias):
        itens.append("protetor solar e roupas leves")
    return itens
