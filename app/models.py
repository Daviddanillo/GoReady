from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, model_validator

CodigoPais = Annotated[
    str, StringConstraints(strip_whitespace=True, to_upper=True, pattern=r"^[A-Za-z]{2}$")
]
Cidade = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class ViagemEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pais: CodigoPais
    cidade: Cidade
    data_ida: date
    data_volta: date

    @model_validator(mode="after")
    def validar_datas(self):
        if self.data_volta < self.data_ida:
            raise ValueError("A data de volta não pode ser anterior à data de ida")
        return self


class Viagem(ViagemEntrada):
    id: int
    criada_em: datetime
