"""
BingoMagic - Aplicação completa para geração de cartelas de bingo.

Este pacote fornece ferramentas para:
- Geração de cartelas de bingo padrão e personalizadas
- Gerenciamento de sorteios
- Criação de listas de prêmios profissionais
"""

__version__ = "1.0.0"
__author__ = "Jean Carlos"
__email__ = "jeancc.costa@gmail.com"

# Exports principais
from .core.bingo_generator import BingoGenerator, BingoCard
from .core.bingo_draw import BingoDraw
from .core.premio_manager import PremioManager, Premio, TipoPremio

__all__ = [
    "BingoGenerator",
    "BingoCard",
    "BingoDraw",
    "PremioManager",
    "Premio",
    "TipoPremio",
]
