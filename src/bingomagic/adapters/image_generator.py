from PIL import Image, ImageDraw, ImageFont
import io


class ImageGenerator:
    """Gera imagens das cartelas usando um molde padrão."""

    def __init__(self, molde_path: str, font_path: str):
        self.molde_path = molde_path
        self.font_path = font_path

    def gerar_imagem(self, bingo_card, tamanho_fonte=80):
        """
        Desenha os números na imagem do molde padrão.

        Args:
            bingo_card: Cartela de bingo gerada
            tamanho_fonte: Tamanho da fonte para os números

        Returns:
            Buffer com a imagem PNG
        """
        imagem = Image.open(self.molde_path)
        font = ImageFont.truetype(self.font_path, tamanho_fonte)
        draw = ImageDraw.Draw(imagem)

        matriz = bingo_card.to_matrix()
        x_inicial, y_inicial = (80, 100)
        passo = 130

        for y, linha in enumerate(matriz):
            for x, valor in enumerate(linha):
                pos_x = x_inicial + (x * passo)
                pos_y = y_inicial + (y * passo)
                draw.text((pos_x, pos_y), valor, fill=(0, 0, 0), font=font)

        buffer = io.BytesIO()
        imagem.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
