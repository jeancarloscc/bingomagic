import random

from bingomagic.core.bingo_generator import BingoCard


class BingoDraw:
    """Controla o sorteio de números do Bingo."""

    def __init__(self):
        self.sorteados: list[int] = []  # draw order

    def sortear_numero(self) -> int | None:
        """Sorteia um novo número entre 1 e 75 (sem repetir)."""
        numeros_restantes = [n for n in range(1, 76) if n not in self.sorteados]
        if not numeros_restantes:
            return None
        sorteado = random.choice(numeros_restantes)
        self.sorteados.append(sorteado)
        return sorteado

    def numero_ja_sorteado(self, num: int) -> bool:
        """Retorna True se o número já foi sorteado."""
        return num in self.sorteados

    def adicionar_numero(self, num: int) -> None:
        """Registra um número sorteado manualmente."""
        self.sorteados.append(num)

    def desfazer_ultimo(self) -> int | None:
        """Remove e retorna o último número registrado."""
        return self.sorteados.pop() if self.sorteados else None

    def reiniciar(self) -> None:
        """Reinicia o sorteio."""
        self.sorteados.clear()


def faltantes_por_tipo(card: BingoCard, sorteados: list[int]) -> dict[str, list[int]]:
    """Para cada tipo de vitória, os números que faltam no padrão mais perto de completar.

    Lista vazia significa que a cartela ganhou naquele tipo. O FREE conta como marcado.
    """
    marcados = set(sorteados)
    linhas = card.grade()
    colunas = [list(coluna) for coluna in zip(*linhas)]
    diagonais = [[linhas[i][i] for i in range(5)], [linhas[4 - i][i] for i in range(5)]]
    padroes = {
        "Quina": linhas,
        "Coluna/diagonal": colunas + diagonais,
        "Cartela cheia": [[n for coluna in colunas for n in coluna]],
    }

    def faltam(celulas: list[int | None]) -> list[int]:
        return [n for n in celulas if n is not None and n not in marcados]

    return {tipo: min((faltam(p) for p in grupo), key=len) for tipo, grupo in padroes.items()}


def ler_numeros(texto: str) -> set[int]:
    """Converte '1-5, 8, 10-12' em {1, 2, 3, 4, 5, 8, 10, 11, 12}. Lança ValueError se inválido."""
    numeros: set[int] = set()
    for parte in texto.replace(";", ",").split(","):
        parte = parte.strip()
        if not parte:
            continue
        inicio, hifen, fim = parte.partition("-")
        inicio, fim = int(inicio), int(fim if hifen else inicio)
        if inicio > fim:
            raise ValueError(f"invalid range: {parte}")
        numeros.update(range(inicio, fim + 1))
    return numeros
