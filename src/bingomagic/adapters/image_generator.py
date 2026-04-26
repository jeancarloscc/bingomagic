from PIL import Image, ImageDraw, ImageFont
import io

from core.bingo_generator import BingoCard


class ImageGenerator:
    """Gera imagens das cartelas usando um molde padrão."""

    # Coordenadas calibradas para o molde padrão (molde1.png).
    # Se o molde mudar, ajuste estas constantes.
    _X_INICIAL = 80
    _Y_INICIAL = 100
    _PASSO = 130

    def __init__(self, molde_path: str, font_path: str):
        self.molde_path = molde_path
        self.font_path = font_path

    def gerar_imagem(self, bingo_card: BingoCard, tamanho_fonte: int = 80) -> io.BytesIO:
        """
        Desenha os números na imagem do molde padrão.

        Returns:
            Buffer com a imagem PNG
        """
        imagem = Image.open(self.molde_path)
        font = ImageFont.truetype(self.font_path, tamanho_fonte)
        draw = ImageDraw.Draw(imagem)

        for y, linha in enumerate(bingo_card.to_matrix()):
            for x, valor in enumerate(linha):
                pos_x = self._X_INICIAL + (x * self._PASSO)
                pos_y = self._Y_INICIAL + (y * self._PASSO)
                draw.text((pos_x, pos_y), valor, fill=(0, 0, 0), font=font)

        buffer = io.BytesIO()
        imagem.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
