"""
Teste básico do sistema de gerenciamento de prêmios.
"""
from bingomagic.core.premio_manager import PremioManager, TipoPremio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


def test_adicionar_premio():
    manager = PremioManager()

    # Adiciona alguns prêmios
    manager.adicionar_premio("Cesta Básica", TipoPremio.QUINTA.value)
    manager.adicionar_premio("R$ 100,00", TipoPremio.QUINA.value)
    manager.adicionar_premio("Panela Elétrica", TipoPremio.CARTELA_CHEIA.value)

    assert manager.total_premios() == 3
    print("✅ Teste de adicionar prêmio passou!")


def test_remover_premio():
    manager = PremioManager()

    manager.adicionar_premio("Prêmio 1", TipoPremio.QUINTA.value)
    manager.adicionar_premio("Prêmio 2", TipoPremio.QUINA.value)
    manager.adicionar_premio("Prêmio 3", TipoPremio.CARTELA_CHEIA.value)

    manager.remover_premio(1)  # Remove o segundo prêmio

    assert manager.total_premios() == 2
    premios = manager.obter_premios()
    assert premios[0].descricao == "Prêmio 1"
    assert premios[1].descricao == "Prêmio 3"
    assert premios[1].ordem == 2  # Ordem deve ser atualizada

    print("✅ Teste de remover prêmio passou!")


def test_limpar_premios():
    manager = PremioManager()

    manager.adicionar_premio("Prêmio 1", TipoPremio.QUINTA.value)
    manager.adicionar_premio("Prêmio 2", TipoPremio.QUINA.value)

    manager.limpar_premios()

    assert manager.total_premios() == 0
    print("✅ Teste de limpar prêmios passou!")


if __name__ == "__main__":
    test_adicionar_premio()
    test_remover_premio()
    test_limpar_premios()
    print("\n✅ Todos os testes passaram com sucesso!")
