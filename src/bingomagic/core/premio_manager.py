from dataclasses import dataclass
from enum import Enum


class TipoPremio(Enum):
    # Same names faltantes_por_tipo uses, so the printed prize matches the announced one.
    CARTELA_CHEIA = "Cartela cheia"
    QUINA = "Quina"
    COLUNA_DIAGONAL = "Coluna/diagonal"
    QUATRO_CANTOS = "Quatro cantos"
    PERSONALIZADO = "Personalizado"


@dataclass
class Premio:
    descricao: str
    tipo: str
    ordem: int = 0


class PremioManager:
    """Gerencia a lista ordenada de prêmios de um evento de bingo."""

    def __init__(self) -> None:
        self._premios: list[Premio] = []

    def adicionar_premio(self, descricao: str, tipo: str) -> Premio:
        premio = Premio(descricao=descricao, tipo=tipo, ordem=len(self._premios) + 1)
        self._premios.append(premio)
        return premio

    def remover_premio(self, index: int) -> None:
        if 0 <= index < len(self._premios):
            self._premios.pop(index)
            self._reordenar()

    def limpar_premios(self) -> None:
        self._premios.clear()

    def obter_premios(self) -> list[Premio]:
        return list(self._premios)

    def total_premios(self) -> int:
        return len(self._premios)

    def _reordenar(self) -> None:
        for i, premio in enumerate(self._premios):
            premio.ordem = i + 1
