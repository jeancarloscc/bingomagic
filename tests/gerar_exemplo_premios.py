"""
Script de exemplo: gera tests/exemplo_premios.pdf com uma lista de prêmios.
"""
import os

from bingomagic.adapters.premio_card_generator import EventoInfo, PremioCardGenerator
from bingomagic.core.premio_manager import PremioManager, TipoPremio


def main():
    base_dir = os.path.dirname(__file__)
    font_path = os.path.join(
        base_dir, "..", "src", "bingomagic", "assets", "fonts", "BebasNeue-Regular.ttf")

    manager = PremioManager()

    print("➕ Adicionando prêmios...")
    manager.adicionar_premio(
        "1 Mascara Renew facial\n1 esfoliante facial", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 esfoliante facial renew\n1 hidradante facial\nvitamina C", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 sabonete em gel facial\n1 mascara facial", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 sabonete em gel facial\n1 mascara facial", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 sabonete em gel facial\n1 luva de silicone", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "2 protetor solar da natura", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 loção perfumada\n1 luva de silicone", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 caixa surpresa recheada\nde produtos", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 caixa surpresa recheada\nde produtos", TipoPremio.QUINA.value)
    manager.adicionar_premio(
        "1 caixa surpresa recheada\nde produtos", TipoPremio.QUINA.value)

    print(f"✅ {manager.total_premios()} prêmios adicionados!")

    print("\n📋 Lista de Prêmios:")
    for premio in manager.obter_premios():
        print(f"  {premio.ordem}º {premio.tipo}: {premio.descricao}")

    print("\n🎨 Gerando PDF...")
    evento = EventoInfo(
        titulo="Bingo Entre Amigos",
        data="06 / 12",
        hora="17:30h",
        local="Casa da Deuza",
        valor="R$ 20,00",
    )
    pdf_buffer, _ = PremioCardGenerator(font_path).gerar_premios(
        manager.obter_premios(), evento, copias_por_lista=6)

    output_path = os.path.join(base_dir, "exemplo_premios.pdf")
    with open(output_path, "wb") as f:
        f.write(pdf_buffer.getvalue())

    print("✅ PDF gerado com sucesso!")
    print(f"📄 Arquivo salvo em: {output_path}")
    print("📊 6 listas por página")


if __name__ == "__main__":
    main()
