import random


class BingoDraw:
    """Controla o sorteio de números do Bingo."""

    def __init__(self):
        self.sorteados: set[int] = set()

    def sortear_numero(self) -> int | None:
        """Sorteia um novo número entre 1 e 75 (sem repetir)."""
        numeros_restantes = [n for n in range(1, 76) if n not in self.sorteados]
        if not numeros_restantes:
            return None
        sorteado = random.choice(numeros_restantes)
        self.sorteados.add(sorteado)
        return sorteado

    def numero_ja_sorteado(self, num: int) -> bool:
        """Retorna True se o número já foi sorteado."""
        return num in self.sorteados

    def adicionar_numero(self, num: int) -> None:
        """Registra um número sorteado manualmente."""
        self.sorteados.add(num)

    def reiniciar(self) -> None:
        """Reinicia o sorteio."""
        self.sorteados.clear()
