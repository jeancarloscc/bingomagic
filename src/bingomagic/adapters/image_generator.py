from PIL import Image, ImageDraw, ImageFont, ImageOps
import io

from bingomagic.core.bingo_generator import BingoCard


class ImageGenerator:
    """Desenha cartelas de bingo simples (título, grade 5×5 e FREE), sem molde."""

    _CELULA = 200
    _ESPACO = 14
    _MARGEM = 40
    _ALTURA_TITULO = 170
    _ALTURA_RODAPE = 70

    def __init__(self, font_path: str):
        self.font_path = font_path

    def gerar_imagem(self, bingo_card: BingoCard, numero_cartela: int,
                     tamanho_fonte: int = 80) -> io.BytesIO:
        passo = self._CELULA + self._ESPACO
        largura = 2 * self._MARGEM + 5 * passo - self._ESPACO
        altura = self._ALTURA_TITULO + 5 * passo - self._ESPACO + self._ALTURA_RODAPE

        imagem = Image.new("RGB", (largura, altura), "white")
        draw = ImageDraw.Draw(imagem)
        fonte_titulo = ImageFont.truetype(self.font_path, 150)
        fonte_numero = ImageFont.truetype(self.font_path, tamanho_fonte)
        fonte_free = ImageFont.truetype(self.font_path, 70)
        fonte_rodape = ImageFont.truetype(self.font_path, 40)

        for coluna, letra in enumerate("BINGO"):
            centro_x = self._MARGEM + coluna * passo + self._CELULA // 2
            draw.text((centro_x, self._ALTURA_TITULO // 2 + 10), letra,
                      fill="black", font=fonte_titulo, anchor="mm")

        for linha, valores in enumerate(bingo_card.to_matrix()):
            for coluna, valor in enumerate(valores):
                x = self._MARGEM + coluna * passo
                y = self._ALTURA_TITULO + linha * passo
                draw.rounded_rectangle([x, y, x + self._CELULA, y + self._CELULA],
                                       radius=16, outline="black", width=4)
                centro = (x + self._CELULA // 2, y + self._CELULA // 2)
                if valor.strip():
                    draw.text(centro, valor, fill="black", font=fonte_numero, anchor="mm")
                else:
                    draw.text(centro, "FREE", fill="black", font=fonte_free, anchor="mm")

        y_rodape = altura - self._ALTURA_RODAPE // 2
        draw.text((self._MARGEM, y_rodape), f"Nº {numero_cartela:04}",
                  fill="black", font=fonte_rodape, anchor="lm")

        buffer = io.BytesIO()
        imagem.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer

    def gerar_pdf(self, cartelas: list[io.BytesIO]) -> io.BytesIO:
        """Monta um PDF A4 (300 DPI) com 4 cartelas por folha, em grade 2×2."""
        largura_a4, altura_a4, margem = 2480, 3508, 100
        largura_vaga = (largura_a4 - 3 * margem) // 2
        altura_vaga = (altura_a4 - 3 * margem) // 2

        paginas = []
        for inicio in range(0, len(cartelas), 4):
            pagina = Image.new("RGB", (largura_a4, altura_a4), "white")
            for posicao, buffer in enumerate(cartelas[inicio:inicio + 4]):
                # st.image may already have read the buffer; reopen from its bytes.
                # contain also enlarges, so a small custom mold still fills its slot.
                cartela = ImageOps.contain(Image.open(io.BytesIO(buffer.getvalue())),
                                           (largura_vaga, altura_vaga))
                coluna, linha = posicao % 2, posicao // 2
                x = margem + coluna * (largura_vaga + margem) + (largura_vaga - cartela.width) // 2
                y = margem + linha * (altura_vaga + margem) + (altura_vaga - cartela.height) // 2
                pagina.paste(cartela, (x, y))
            paginas.append(pagina)

        saida = io.BytesIO()
        paginas[0].save(saida, format="PDF", save_all=True,
                        append_images=paginas[1:], resolution=300.0)
        saida.seek(0)
        return saida
