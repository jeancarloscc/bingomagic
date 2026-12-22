"""
Testes da detecção automática de quadrados do Molde Personalizado, com moldes desenhados no teste.
"""
import io
import os

from PIL import Image, ImageDraw

from bingomagic.adapters.molde_personalizado import MoldePersonalizado

FONT_PATH = os.path.join(os.path.dirname(__file__), "..", "src", "bingomagic",
                         "assets", "fonts", "BebasNeue-Regular.ttf")
LADO, PASSO, X0, Y0 = 120, 150, 100, 250


def desenhar_molde(free: bool, cabecalho: bool, linhas: int = 5) -> bytes:
    """Molde em tons de cinza com grade 5×N de quadrados de borda preta."""
    img = Image.new("L", (900, 1100), 255)
    draw = ImageDraw.Draw(img)
    for linha in ([-1] if cabecalho else []) + list(range(linhas)):
        for coluna in range(5):
            if free and linha == 2 and coluna == 2:
                continue
            x, y = X0 + coluna * PASSO, Y0 + linha * PASSO
            draw.rectangle([x, y, x + LADO, y + LADO], outline=0, width=4)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def centro_esperado(linha: int, coluna: int) -> tuple[int, int]:
    return X0 + coluna * PASSO + LADO // 2, Y0 + linha * PASSO + LADO // 2


def conferir_grade(configuracao: dict) -> None:
    celulas = configuracao["celulas"]
    assert len(celulas) == 25
    for celula in celulas:
        x, y = centro_esperado(celula["linha"], celula["coluna"])
        assert abs(celula["centro_x"] - x) <= 5 and abs(celula["centro_y"] - y) <= 5, celula
        assert celula["coluna_bingo"] == "BINGO"[celula["coluna"]]


def test_detecta_grade_com_free_e_cabecalho():
    molde = MoldePersonalizado(FONT_PATH)
    configuracao = molde.detectar_quadrados_brancos(desenhar_molde(True, True), 3000, 20000, 24)

    conferir_grade(configuracao)  # cabeçalho ignorado e FREE no centro


def test_detecta_grade_de_25_quadrados():
    molde = MoldePersonalizado(FONT_PATH)

    conferir_grade(molde.detectar_quadrados_brancos(desenhar_molde(False, False), 3000, 20000, 25))
    conferir_grade(molde.detectar_quadrados_brancos(desenhar_molde(False, True), 3000, 20000, 25))


def test_falha_quando_a_grade_nao_bate_com_o_tipo():
    molde = MoldePersonalizado(FONT_PATH)

    assert molde.detectar_quadrados_brancos(desenhar_molde(True, False), 3000, 20000, 25) is None
    assert molde.detectar_quadrados_brancos(desenhar_molde(False, False), 3000, 20000, 24) is None
    assert molde.detectar_quadrados_brancos(
        desenhar_molde(False, False, linhas=4), 3000, 20000, 25) is None


if __name__ == "__main__":
    test_detecta_grade_com_free_e_cabecalho()
    test_detecta_grade_de_25_quadrados()
    test_falha_quando_a_grade_nao_bate_com_o_tipo()
    print("\n✅ Todos os testes passaram com sucesso!")
