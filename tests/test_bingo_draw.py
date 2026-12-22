"""
Testes do sorteio: registro dos números, conferência das cartelas e leitura dos Nº vendidos.
"""
from bingomagic.core.bingo_draw import BingoDraw, faltantes_por_tipo, ler_numeros
from bingomagic.core.bingo_generator import BingoCard

# Grade com FREE:
#   B   I   N   G   O
#   1  16  31  46  61
#   2  17  32  47  62
#   3  18  --  48  63
#   4  19  33  49  64
#   5  20  34  50  65
COLUNAS = {
    "B": [1, 2, 3, 4, 5],
    "I": [16, 17, 18, 19, 20],
    "N": [31, 32, 33, 34],
    "G": [46, 47, 48, 49, 50],
    "O": [61, 62, 63, 64, 65],
}
CARTELA = BingoCard(columns=COLUNAS, tem_free=True)


def test_sorteio_guarda_ordem_e_desfaz():
    draw = BingoDraw()
    for num in (42, 7, 75):
        draw.adicionar_numero(num)

    assert draw.sorteados == [42, 7, 75]
    assert draw.numero_ja_sorteado(7)
    assert draw.desfazer_ultimo() == 75
    assert draw.sorteados == [42, 7]

    draw.reiniciar()
    assert draw.sorteados == []
    assert draw.desfazer_ultimo() is None


def test_sortear_numero_nao_repete():
    draw = BingoDraw()
    sorteados = [draw.sortear_numero() for _ in range(75)]

    assert sorted(sorteados) == list(range(1, 76))
    assert draw.sortear_numero() is None


def test_nenhum_numero_sorteado():
    faltam = faltantes_por_tipo(CARTELA, [])

    assert faltam["Quina"] == [3, 18, 48, 63]  # linha do meio tem o FREE
    assert len(faltam["Coluna/diagonal"]) == 4
    assert len(faltam["Cartela cheia"]) == 24


def test_quina_falta_um_e_completa():
    assert faltantes_por_tipo(CARTELA, [1, 16, 31, 46])["Quina"] == [61]
    assert faltantes_por_tipo(CARTELA, [1, 16, 31, 46, 61])["Quina"] == []


def test_coluna_e_diagonal_contam_o_free():
    assert faltantes_por_tipo(CARTELA, [31, 32, 33, 34])["Coluna/diagonal"] == []
    assert faltantes_por_tipo(CARTELA, [1, 17, 49, 65])["Coluna/diagonal"] == []
    assert faltantes_por_tipo(CARTELA, [61, 47, 19, 5])["Coluna/diagonal"] == []


def test_cartela_cheia():
    todos = [n for numeros in COLUNAS.values() for n in numeros]

    assert faltantes_por_tipo(CARTELA, todos[:-1])["Cartela cheia"] == [todos[-1]]
    assert faltantes_por_tipo(CARTELA, todos)["Cartela cheia"] == []


def test_cartela_sem_free_exige_o_centro():
    cartela = BingoCard(columns={**COLUNAS, "N": [31, 32, 35, 33, 34]}, tem_free=False)

    assert faltantes_por_tipo(cartela, [3, 18, 48, 63])["Quina"] == [35]


def test_numeros_fora_da_cartela_nao_contam():
    faltam = faltantes_por_tipo(CARTELA, [6, 21, 36, 51, 66])

    assert len(faltam["Cartela cheia"]) == 24


def test_ler_numeros_listas_e_intervalos():
    assert ler_numeros("1-5, 8, 10-12") == {1, 2, 3, 4, 5, 8, 10, 11, 12}
    assert ler_numeros(" 7 ") == {7}
    assert ler_numeros("3;4") == {3, 4}
    assert ler_numeros("2 - 4") == {2, 3, 4}
    assert ler_numeros("5, 5, 4-5") == {4, 5}
    assert ler_numeros("") == set()


def test_ler_numeros_recusa_formato_invalido():
    for texto in ("abc", "5-2", "1-", "-3", "1-2-3", "1,,x"):
        try:
            ler_numeros(texto)
        except ValueError:
            continue
        raise AssertionError(f"deveria recusar {texto!r}")


if __name__ == "__main__":
    test_sorteio_guarda_ordem_e_desfaz()
    test_sortear_numero_nao_repete()
    test_nenhum_numero_sorteado()
    test_quina_falta_um_e_completa()
    test_coluna_e_diagonal_contam_o_free()
    test_cartela_cheia()
    test_cartela_sem_free_exige_o_centro()
    test_numeros_fora_da_cartela_nao_contam()
    test_ler_numeros_listas_e_intervalos()
    test_ler_numeros_recusa_formato_invalido()
    print("\n✅ Todos os testes passaram com sucesso!")
