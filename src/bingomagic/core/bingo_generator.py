import random
from dataclasses import dataclass, field


@dataclass
class BingoCard:
    columns: dict = field(default_factory=dict)
    # True para 24 quadrados (centro FREE), False para 25
    tem_free: bool = True

    def to_matrix(self):
        """Converte o dicionário de colunas em matriz de bingo."""
        matrix = []
        for i in range(5):
            row = []
            for col in "BINGO":
                numbers = self.columns[col]

                # Coluna N tem tratamento especial se tem FREE
                if col == "N" and self.tem_free:
                    if i == 2:
                        row.append("  ")  # Espaço central FREE
                    elif i < 2:
                        # Índices 0,1 mapeiam para 0,1
                        row.append(f"{numbers[i]:02}")
                    else:  # i > 2 (índices 3,4)
                        # Índices 3,4 mapeiam para 2,3
                        row.append(f"{numbers[i-1]:02}")
                else:
                    # Outras colunas ou coluna N sem FREE (todas têm 5 números)
                    if i < len(numbers):
                        row.append(f"{numbers[i]:02}")
                    else:
                        row.append("  ")
            matrix.append(row)
        return matrix


class BingoGenerator:
    """Responsável por gerar cartelas de Bingo únicas."""

    @staticmethod
    def gerar_coluna(inicio, fim, qtd):
        return random.sample(range(inicio, fim + 1), qtd)

    def gerar_cartela(self, tem_free=True):
        """
        Gera uma cartela de bingo.

        Args:
            tem_free: Se True, gera 24 números (centro FREE). 
                     Se False, gera 25 números (todos preenchidos).
        """
        # Coluna N: 4 números se tem FREE, 5 se não tem
        qtd_n = 4 if tem_free else 5

        columns = {
            "B": self.gerar_coluna(1, 15, 5),
            "I": self.gerar_coluna(16, 30, 5),
            "N": self.gerar_coluna(31, 45, qtd_n),
            "G": self.gerar_coluna(46, 60, 5),
            "O": self.gerar_coluna(61, 75, 5),
        }
        return BingoCard(columns=columns, tem_free=tem_free)
