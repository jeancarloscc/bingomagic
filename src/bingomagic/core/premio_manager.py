from dataclasses import dataclass
from typing import List
from enum import Enum


class TipoPremio(Enum):
    """Tipos de prêmios possíveis no bingo."""
    QUINTA = "Quinta"
    QUINA = "Quina"
    CARTELA_CHEIA = "Cartela Cheia"
    DIAGONAL = "Diagonal"
    LINHA = "Linha"
    COLUNA = "Coluna"
    QUATRO_CANTOS = "Quatro Cantos"
    PERSONALIZADO = "Personalizado"


@dataclass
class Premio:
    """Representa um prêmio do bingo."""
    descricao: str
    tipo: str  # Tipo do prêmio (quinta, cartela cheia, etc.)
    ordem: int = 0  # Ordem de sorteio

    def __str__(self):
        return f"{self.tipo}: {self.descricao}"


class PremioManager:
    """Gerenciador de prêmios do bingo."""

    def __init__(self):
        self.premios: List[Premio] = []

    def adicionar_premio(self, descricao: str, tipo: str):
        """Adiciona um prêmio à lista."""
        ordem = len(self.premios) + 1
        premio = Premio(descricao=descricao, tipo=tipo, ordem=ordem)
        self.premios.append(premio)
        return premio

    def remover_premio(self, index: int):
        """Remove um prêmio da lista."""
        if 0 <= index < len(self.premios):
            self.premios.pop(index)
            # Reordena os prêmios restantes
            for i, premio in enumerate(self.premios):
                premio.ordem = i + 1

    def limpar_premios(self):
        """Remove todos os prêmios."""
        self.premios.clear()

    def obter_premios(self) -> List[Premio]:
        """Retorna a lista de prêmios."""
        return self.premios

    def total_premios(self) -> int:
        """Retorna o total de prêmios cadastrados."""
        return len(self.premios)
