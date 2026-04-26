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

    def to_matrix(self) -> list[list[str]]:
        """Converte as colunas em matriz 5×5 de strings formatadas."""
        return [
            [self._valor_celula(col, linha) for col in "BINGO"]
            for linha in range(5)
        ]

    def _valor_celula(self, coluna: str, linha: int) -> str:
        """Retorna o valor formatado de uma célula, ou espaço para o FREE central."""
        numeros = self.columns[coluna]
        if coluna == "N" and self.tem_free:
            if linha == 2:
                return "  "
            indice = linha if linha < 2 else linha - 1
            return f"{numeros[indice]:02}"
        if linha < len(numeros):
            return f"{numeros[linha]:02}"
        return "  "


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
