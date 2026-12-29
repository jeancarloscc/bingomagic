"""
Testes do Molde Personalizado, com moldes desenhados no teste.
"""
import io
import os

from PIL import Image, ImageDraw

from bingomagic.adapters.molde_personalizado import MoldePersonalizado
from bingomagic.core.bingo_generator import BingoGenerator

FONT_PATH = os.path.join(os.path.dirname(__file__), "..", "src", "bingomagic",
                         "assets", "fonts", "BebasNeue-Regular.ttf")
LADO, PASSO, X0, Y0 = 120, 150, 100, 250


def desenhar_molde(free: bool, cabecalho: bool, linhas: int = 5) -> Image.Image:
    """Molde em tons de cinza com grade 5×N de quadrados de borda preta."""
    img = Image.new("L", (900, 1100), 255)
    draw = ImageDraw.Draw(img)
    for linha in ([-1] if cabecalho else []) + list(range(linhas)):
        for coluna in range(5):
            if free and linha == 2 and coluna == 2:
                continue
            x, y = X0 + coluna * PASSO, Y0 + linha * PASSO
            draw.rectangle([x, y, x + LADO, y + LADO], outline=0, width=4)
    return img.convert("RGB")


def centro_esperado(linha: int, coluna: int) -> tuple[int, int]:
    return X0 + coluna * PASSO + LADO // 2, Y0 + linha * PASSO + LADO // 2


def conferir_grade(centros: list[tuple[int, int]]) -> None:
    assert len(centros) == 25
    for i, (x, y) in enumerate(centros):
        esperado_x, esperado_y = centro_esperado(i // 5, i % 5)
        assert abs(x - esperado_x) <= 5 and abs(y - esperado_y) <= 5, (i, x, y)


def test_detecta_grade_com_free_e_cabecalho():
    molde = MoldePersonalizado(FONT_PATH)
    centros = molde.detectar_centros(desenhar_molde(True, True), 3000, 20000, 24)

    conferir_grade(centros)  # cabeçalho ignorado e FREE no centro


def test_detecta_grade_de_25_quadrados():
    molde = MoldePersonalizado(FONT_PATH)

    conferir_grade(molde.detectar_centros(desenhar_molde(False, False), 3000, 20000, 25))
    conferir_grade(molde.detectar_centros(desenhar_molde(False, True), 3000, 20000, 25))


def test_falha_quando_a_grade_nao_bate_com_o_tipo():
    molde = MoldePersonalizado(FONT_PATH)

    assert molde.detectar_centros(desenhar_molde(True, False), 3000, 20000, 25) is None
    assert molde.detectar_centros(desenhar_molde(False, False), 3000, 20000, 24) is None
    assert molde.detectar_centros(
        desenhar_molde(False, False, linhas=4), 3000, 20000, 25) is None


def test_grade_uniforme_usa_as_bordas():
    centros = MoldePersonalizado(FONT_PATH).grade_uniforme(Image.new("RGB", (1000, 2000)),
                                                          (50, 100), (0, 50))

    assert centros[0] == (550, 100)
    assert centros[24] == (950, 900)


def test_abre_foto_girada_e_fundo_transparente():
    girada, transparente = io.BytesIO(), io.BytesIO()
    exif = Image.Exif()
    exif[0x0112] = 6  # orientation: rotated 90 degrees
    Image.new("RGB", (200, 100)).save(girada, format="JPEG", exif=exif)
    Image.new("RGBA", (10, 10), (0, 0, 0, 0)).save(transparente, format="PNG")
    molde = MoldePersonalizado(FONT_PATH)

    assert molde.abrir(girada).size == (100, 200)
    assert molde.abrir(transparente).getpixel((0, 0)) == (255, 255, 255)


def test_segundo_numero_so_quando_pedido():
    gerador = MoldePersonalizado(FONT_PATH)
    molde = Image.new("RGB", (1000, 1000), "white")
    centros = gerador.grade_uniforme(molde, (0, 50), (0, 50))
    card = BingoGenerator().gerar_cartela()

    def tem_tinta_no_quadro(segundo_numero) -> bool:
        imagem = Image.open(gerador.gerar_cartela(molde, card, centros, 1, 40, segundo_numero))
        return imagem.convert("L").crop((750, 250, 850, 350)).getextrema()[0] < 128

    assert not tem_tinta_no_quadro(None)
    assert tem_tinta_no_quadro((800, 300))


if __name__ == "__main__":
    test_detecta_grade_com_free_e_cabecalho()
    test_detecta_grade_de_25_quadrados()
    test_falha_quando_a_grade_nao_bate_com_o_tipo()
    test_grade_uniforme_usa_as_bordas()
    test_abre_foto_girada_e_fundo_transparente()
    test_segundo_numero_so_quando_pedido()
    print("\n✅ Todos os testes passaram com sucesso!")
