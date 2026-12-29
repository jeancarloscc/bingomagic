"""
Testes do app com o Streamlit simulado, numa cópia temporária para não tocar nos dados do evento.
"""
import json
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

SRC = Path(__file__).parent.parent / "src"
COLUNAS = {
    "B": [1, 2, 3, 4, 5],
    "I": [16, 17, 18, 19, 20],
    "N": [31, 32, 33, 34],
    "G": [46, 47, 48, 49, 50],
    "O": [61, 62, 63, 64, 65],
}


def copiar_app(pasta: str) -> Path:
    shutil.copytree(SRC, Path(pasta) / "src")
    return Path(pasta)


def abrir(raiz: Path, aba: str) -> AppTest:
    app = AppTest.from_file(str(raiz / "src/bingomagic/app.py"), default_timeout=60).run()
    app.sidebar.radio[0].set_value(aba).run()
    assert not app.exception, app.exception
    return app


def clicar(app: AppTest, rotulo: str) -> None:
    next(b for b in app.button if b.label == rotulo).click().run()
    assert not app.exception, app.exception


def telao(app: AppTest) -> str:
    return "".join(m.value for m in app.main.markdown)


def test_cartelas_ficam_registradas_e_limpar_zera_o_evento():
    with tempfile.TemporaryDirectory() as pasta:
        raiz = copiar_app(pasta)
        clicar(abrir(raiz, "Gerar Cartelas"), "🎲 Gerar Cartelas")
        app = abrir(raiz, "Gerar Cartelas")
        clicar(app, "🎲 Gerar Cartelas")
        assert len(json.loads((raiz / "cartelas.json").read_text())["cartelas"]) == 10

        app.text_input[0].set_value("1-3, 7")
        clicar(app, "Gerar PDF")
        assert not app.error
        app.text_input[0].set_value("99")
        clicar(app, "Gerar PDF")
        assert "0099" in app.error[0].value

        (raiz / "sorteio.json").write_text("[1, 2]")
        (raiz / "encerrados.json").write_text('["Quina"]')
        (raiz / "conferencia.json").write_text("1")
        clicar(app, "Sim, apagar registro")
        assert not (raiz / "cartelas.json").exists()
        assert json.loads((raiz / "sorteio.json").read_text()) == []
        assert json.loads((raiz / "encerrados.json").read_text()) == []
        abrir(raiz, "Sorteio")


def test_sorteio_encerra_premio_e_outra_janela_acompanha():
    with tempfile.TemporaryDirectory() as pasta:
        raiz = copiar_app(pasta)
        (raiz / "cartelas.json").write_text(json.dumps(
            {"cartelas": {"1": {"columns": COLUNAS, "tem_free": True}}, "vendidas": [1]}))
        (raiz / "sorteio.json").write_text("[1, 16, 31, 46]")
        operador, janela_telao = abrir(raiz, "Sorteio"), abrir(raiz, "Sorteio")
        assert "BINGO!" not in telao(operador)

        operador.sidebar.text_input[0].set_value("61")
        clicar(operador, "➕ Adicionar")
        assert "Quina: Nº 0001" in telao(operador)
        clicar(operador, "✅ Encerrar Quina")
        assert "BINGO!" not in telao(operador)

        operador.sidebar.text_input[1].set_value("1")
        clicar(operador, "Mostrar no telão")
        janela_telao.run()
        assert "Cartela Nº 0001" in telao(janela_telao)
        assert "Quina: prêmio já entregue" in telao(janela_telao)
        clicar(operador, "✖️ Fechar conferência")
        assert "Cartela Nº 0001" not in telao(operador)

        clicar(operador, "Sim, apagar tudo")
        assert json.loads((raiz / "sorteio.json").read_text()) == []
        assert json.loads((raiz / "encerrados.json").read_text()) == []


def test_premios_sobrevivem_e_texto_longo_e_recusado():
    with tempfile.TemporaryDirectory() as pasta:
        raiz = copiar_app(pasta)
        for descricao in ("Panela", "cesta " * 60):
            app = abrir(raiz, "Lista de Prêmios")
            app.text_input[0].set_value(descricao)
            clicar(app, "➕ Adicionar Prêmio")

        app = abrir(raiz, "Lista de Prêmios")
        clicar(app, "🎨 Gerar PDF com Prêmios")
        assert "2º prêmio não cabe" in app.error[0].value
        app.button(key="remover_1").click().run()
        clicar(app, "🎨 Gerar PDF com Prêmios")
        assert not app.error


def test_cartela_de_molde_vale_no_sorteio():
    with tempfile.TemporaryDirectory() as pasta:
        raiz = copiar_app(pasta)
        clicar(abrir(raiz, "Gerar Cartelas"), "🎲 Gerar Cartelas")
        # AppTest cannot upload files.
        with patch("streamlit.file_uploader",
                   return_value=raiz / "src/bingomagic/assets/moldes/molde1.png"):
            app = abrir(raiz, "Molde Personalizado")
            assert not app.error
            app.checkbox[0].check().run()
            clicar(app, "🎲 Gerar Cartelas")
        cartelas = json.loads((raiz / "cartelas.json").read_text())["cartelas"]
        assert list(cartelas) == ["1", "2", "3", "4", "5", "6"]

        app = abrir(raiz, "Cartelas Vendidas")
        app.text_input[0].set_value("6")
        clicar(app, "✅ Cadastrar como vendidas")
        (raiz / "sorteio.json").write_text(json.dumps(cartelas["6"]["columns"]["B"]))
        assert "Coluna/diagonal: Nº 0006" in telao(abrir(raiz, "Sorteio"))


def test_molde_invalido_mostra_erro():
    with tempfile.TemporaryDirectory() as pasta:
        raiz = copiar_app(pasta)
        (raiz / "molde.png").write_text("isto não é uma imagem")
        with patch("streamlit.file_uploader", return_value=raiz / "molde.png"):
            assert "Não foi possível abrir" in abrir(raiz, "Molde Personalizado").error[0].value


if __name__ == "__main__":
    test_cartelas_ficam_registradas_e_limpar_zera_o_evento()
    test_sorteio_encerra_premio_e_outra_janela_acompanha()
    test_premios_sobrevivem_e_texto_longo_e_recusado()
    test_cartela_de_molde_vale_no_sorteio()
    test_molde_invalido_mostra_erro()
    print("\n✅ Todos os testes passaram com sucesso!")
