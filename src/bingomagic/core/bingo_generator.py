import random
from dataclasses import dataclass, field

RANGES_POR_COLUNA: dict[str, tuple[int, int]] = {
    "B": (1, 15),
    "I": (16, 30),
    "N": (31, 45),
    "G": (46, 60),
    "O": (61, 75),
}


@dataclass
class BingoCard:
    columns: dict[str, list[int]] = field(default_factory=dict)
    tem_free: bool = True

    def grade(self) -> list[list[int | None]]:
        """Matriz 5×5 (linha a linha) com os números da cartela; None no FREE central."""
        colunas: list[list[int | None]] = []
        for letra in "BINGO":
            numeros: list[int | None] = list(self.columns[letra])
            if letra == "N" and self.tem_free:
                numeros.insert(2, None)
            colunas.append(numeros)
        return [list(linha) for linha in zip(*colunas)]

    def to_matrix(self) -> list[list[str]]:
        """Matriz 5×5 de strings formatadas, com espaços no FREE central."""
        return [["  " if n is None else f"{n:02}" for n in linha] for linha in self.grade()]


class BingoGenerator:
    """Gera cartelas de Bingo com números únicos por coluna."""

    def gerar_cartela(self, tem_free: bool = True) -> BingoCard:
        """
        Gera uma cartela de bingo.

        Args:
            tem_free: Se True, centro livre (24 números). Se False, 25 números.
        """
        columns = {
            coluna: self._gerar_coluna(coluna, tem_free)
            for coluna in "BINGO"
        }
        return BingoCard(columns=columns, tem_free=tem_free)

    def _gerar_coluna(self, coluna: str, tem_free: bool) -> list[int]:
        inicio, fim = RANGES_POR_COLUNA[coluna]
        qtd = 4 if (coluna == "N" and tem_free) else 5
        return random.sample(range(inicio, fim + 1), qtd)
