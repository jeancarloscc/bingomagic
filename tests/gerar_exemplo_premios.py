"""
Script de teste para gerar um PDF de exemplo com prêmios.
"""
from bingomagic.adapters.premio_card_generator import PremioCardGenerator
from bingomagic.core.premio_manager import PremioManager, TipoPremio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


def main():
    # Caminho da fonte
    BASE_DIR = os.path.dirname(__file__)
    FONT_PATH = os.path.join(
        BASE_DIR, "..", "src", "bingomagic", "assets", "fonts", "BebasNeue-Regular.ttf")

    if not os.path.exists(FONT_PATH):
        print(f"⚠️ Fonte não encontrada em: {FONT_PATH}")
        print("O sistema usará a fonte padrão.")

    # Cria o gerenciador de prêmios
    manager = PremioManager()

    # Adiciona prêmios de exemplo (conforme a imagem)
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

    # Lista os prêmios
    print("\n📋 Lista de Prêmios:")
    for premio in manager.obter_premios():
        print(f"  {premio.ordem}º {premio.tipo}: {premio.descricao}")

    # Gera o PDF
    print("\n🎨 Gerando PDF...")
    try:
        card_generator = PremioCardGenerator(FONT_PATH)
        pdf_buffer = card_generator.gerar_pdf_premios(
            manager.obter_premios(),
            titulo="Bingo Entre Amigos",
            data="06 / 12",
            hora="17:30h",
            local="Casa da Deuza",
            valor="R$ 20,00",
            copias_por_lista=6
        )

        # Salva o arquivo
        output_path = os.path.join(
            os.path.dirname(__file__), "exemplo_premios.pdf")
        with open(output_path, "wb") as f:
            f.write(pdf_buffer.getvalue())

        print(f"✅ PDF gerado com sucesso!")
        print(f"📄 Arquivo salvo em: {output_path}")
        print(f"📊 6 listas por página")

    except Exception as e:
        print(f"❌ Erro ao gerar PDF: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


def main():
    # Caminho da fonte
    BASE_DIR = os.path.dirname(__file__)
    FONT_PATH = os.path.join(
        BASE_DIR, "..", "src", "bingomagic", "assets", "fonts", "BebasNeue-Regular.ttf")

    if not os.path.exists(FONT_PATH):
        print(f"⚠️ Fonte não encontrada em: {FONT_PATH}")
        print("O sistema usará a fonte padrão.")

    # Cria o gerenciador de prêmios
    manager = PremioManager()

    # Adiciona prêmios de exemplo
    print("➕ Adicionando prêmios...")
    manager.adicionar_premio("Cesta Básica Grande", TipoPremio.QUINTA.value)
    manager.adicionar_premio("R$ 50,00 em Dinheiro", TipoPremio.QUINTA.value)
    manager.adicionar_premio("Panela Elétrica", TipoPremio.QUINA.value)
    manager.adicionar_premio("Ventilador de Mesa", TipoPremio.QUINA.value)
    manager.adicionar_premio("R$ 200,00 em Dinheiro",
                             TipoPremio.CARTELA_CHEIA.value)
    manager.adicionar_premio("Kit de Beleza Completo",
                             TipoPremio.DIAGONAL.value)
    manager.adicionar_premio(
        "Jogo de Panelas (5 peças)", TipoPremio.LINHA.value)
    manager.adicionar_premio("Air Fryer 4L", TipoPremio.COLUNA.value)

    print(f"✅ {manager.total_premios()} prêmios adicionados!")

    # Lista os prêmios
    print("\n📋 Lista de Prêmios:")
    for premio in manager.obter_premios():
        print(f"  #{premio.ordem} - {premio.tipo}: {premio.descricao}")

    # Gera o PDF
    print("\n🎨 Gerando PDF...")
    try:
        card_generator = PremioCardGenerator(FONT_PATH)
        pdf_buffer = card_generator.gerar_pdf_premios(manager.obter_premios())

        # Salva o arquivo
        output_path = os.path.join(
            os.path.dirname(__file__), "exemplo_premios.pdf")
        with open(output_path, "wb") as f:
            f.write(pdf_buffer.getvalue())

        print(f"✅ PDF gerado com sucesso!")
        print(f"📄 Arquivo salvo em: {output_path}")
        print(f"📊 Total de páginas: {(manager.total_premios() + 5) // 6}")

    except Exception as e:
        print(f"❌ Erro ao gerar PDF: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
