import io

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from bingomagic.core.bingo_generator import BingoCard

Ponto = tuple[int, int]


class MoldePersonalizado:
    """Escreve cartelas sobre um molde. As posições são 25 centros (x, y), linha a linha."""

    def __init__(self, font_path: str) -> None:
        self.font_path = font_path

    def abrir(self, arquivo) -> Image.Image:
        """Abre o molde em RGB, em pé e com fundo branco. Lança OSError se não for uma imagem."""
        # Phone photos store the rotation apart from the pixels.
        imagem = ImageOps.exif_transpose(Image.open(arquivo)).convert("RGBA")
        fundo = Image.new("RGB", imagem.size, "white")
        fundo.paste(imagem, mask=imagem)
        return fundo

    def gerar_cartela(self, molde: Image.Image, bingo_card: BingoCard, centros: list[Ponto],
                      numero_cartela: int, tamanho_fonte: int,
                      segundo_numero: Ponto | None) -> io.BytesIO:
        """Escreve os números e o Nº da cartela sobre o molde e retorna o PNG.

        O Nº sai no canto inferior direito e, se informado, também centrado em `segundo_numero`.
        """
        imagem = molde.copy()
        draw = ImageDraw.Draw(imagem)
        fonte = ImageFont.truetype(self.font_path, tamanho_fonte)
        valores = [valor for linha in bingo_card.to_matrix() for valor in linha]
        for centro, valor in zip(centros, valores):
            draw.text(centro, valor, fill="black", font=fonte, anchor="mm")

        # The white outline keeps the number readable over any artwork.
        fonte_numero = ImageFont.truetype(self.font_path, max(20, imagem.height // 35))
        posicoes = [((imagem.width * 0.97, imagem.height * 0.98), "rb")]
        if segundo_numero:
            posicoes.append((segundo_numero, "mm"))
        for posicao, ancora in posicoes:
            draw.text(posicao, f"Nº {numero_cartela:04}", fill="black", font=fonte_numero,
                      anchor=ancora, stroke_width=3, stroke_fill="white")

        buffer = io.BytesIO()
        imagem.save(buffer, format="PNG", compress_level=1)  # 3x faster on a detailed mold
        buffer.seek(0)
        return buffer

    def grade_uniforme(self, molde: Image.Image, largura: tuple[int, int],
                       altura: tuple[int, int]) -> list[Ponto]:
        """Grade 5×5 entre as bordas (início, fim) dadas em % da largura e da altura da imagem."""
        passo_x = (largura[1] - largura[0]) / 5
        passo_y = (altura[1] - altura[0]) / 5
        return [
            (int(molde.width * (largura[0] + (coluna + 0.5) * passo_x) / 100),
             int(molde.height * (altura[0] + (linha + 0.5) * passo_y) / 100))
            for linha in range(5)
            for coluna in range(5)
        ]

    def detectar_centros(self, molde: Image.Image, min_area: int, max_area: int,
                         esperado: int) -> list[Ponto] | None:
        """Detecta os quadrados do molde; None se a grade não tiver `esperado` (24 ou 25)."""
        linhas = self._agrupar_em_linhas(self._detectar_quadrados(molde, min_area, max_area))

        contagens = [5, 5, 4, 5, 5] if esperado == 24 else [5] * 5
        # Bottom-up so a detected BINGO header row above the grid is skipped.
        for inicio in reversed(range(len(linhas) - 4)):
            grade = linhas[inicio:inicio + 5]
            if [len(linha) for linha in grade] == contagens:
                break
        else:
            return None

        if esperado == 24:
            meio = grade[2]
            meio.insert(2, ((meio[1][0] + meio[2][0]) // 2, meio[1][1]))
        return [centro for linha in grade for centro in linha]

    def _detectar_quadrados(self, molde: Image.Image, min_area: int, max_area: int) -> list[Ponto]:
        """Centros dos contornos quadrangulares dentro do intervalo de área, sem repetir."""
        gray = cv2.cvtColor(np.array(molde), cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 50, 150)
        dilated = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=2)
        contours, _ = cv2.findContours(dilated, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        centros: list[Ponto] = []
        for contour in contours:
            approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
            if len(approx) != 4:
                continue
            x, y, w, h = cv2.boundingRect(approx)
            if not (min_area < w * h < max_area and 0.7 < w / h < 1.4):
                continue
            centro = (x + w // 2, y + h // 2)
            # The inner and outer edges of a border give two contours with the same center.
            if all(np.hypot(centro[0] - cx, centro[1] - cy) >= 20 for cx, cy in centros):
                centros.append(centro)
        return centros

    def _agrupar_em_linhas(self, centros: list[Ponto], tolerancia_y: int = 30) -> list[list[Ponto]]:
        """Agrupa os centros em linhas por proximidade vertical, da esquerda para a direita."""
        linhas: list[list[Ponto]] = []
        y_anterior = None
        for centro in sorted(centros, key=lambda c: (c[1], c[0])):
            if y_anterior is None or centro[1] - y_anterior >= tolerancia_y:
                linhas.append([])
            linhas[-1].append(centro)
            y_anterior = centro[1]
        return [sorted(linha) for linha in linhas]
