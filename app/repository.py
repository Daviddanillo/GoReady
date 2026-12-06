"""Viagens salvas em memória.

Os dados são perdidos quando a aplicação reinicia. Foi uma escolha para manter o projeto simples.
"""

from datetime import UTC, datetime
from threading import Lock

from app.models import Viagem, ViagemEntrada


class ViagemRepository:
    def __init__(self) -> None:
        self._lock = Lock()
        self.limpar()

    def limpar(self) -> None:
        self._viagens: dict[int, Viagem] = {}
        self._proximo_id = 1

    def listar(self) -> list[Viagem]:
        return list(self._viagens.values())

    def buscar(self, viagem_id: int) -> Viagem | None:
        return self._viagens.get(viagem_id)

    def criar(self, dados: ViagemEntrada) -> Viagem:
        with self._lock:
            viagem = Viagem(
                id=self._proximo_id, criada_em=datetime.now(UTC), **dados.model_dump()
            )
            self._viagens[viagem.id] = viagem
            self._proximo_id += 1
            return viagem

    def atualizar(self, viagem_id: int, dados: ViagemEntrada) -> Viagem | None:
        with self._lock:
            atual = self._viagens.get(viagem_id)
            if atual is None:
                return None
            viagem = atual.model_copy(update=dados.model_dump())
            self._viagens[viagem_id] = viagem
            return viagem

    def remover(self, viagem_id: int) -> bool:
        with self._lock:
            return self._viagens.pop(viagem_id, None) is not None


repository = ViagemRepository()
