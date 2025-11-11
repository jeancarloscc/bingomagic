import random


class BingoDraw:
    """Controla o sorteio de números do Bingo."""

    def __init__(self):
        self.sorteados = []

    def sortear_numero(self):
        """Sorteia um novo número entre 1 e 75 (sem repetir)."""
        numeros_restantes = [n for n in range(1, 76) if n not in self.sorteados]
        if not numeros_restantes:
            return None
        sorteado = random.choice(numeros_restantes)
        self.sorteados.append(sorteado)
        return sorteado

    def reiniciar(self):
        """Reinicia o sorteio."""
        self.sorteados.clear()
