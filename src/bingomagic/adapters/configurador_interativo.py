from PIL import Image, ImageDraw, ImageFont
import io


class ConfiguradorInterativo:
    """Monta a configuração do molde a partir das coordenadas informadas pelo usuário."""

    def __init__(self, font_path: str):
        self.font_path = font_path

    def _criar_configuracao_dos_pontos(self, pontos):
        """Cria a configuração a partir dos pontos (24 com FREE no centro, ou 25)."""
        tem_free = len(pontos) == 24
        restantes = iter(pontos)
        celulas = []

        for i in range(25):
            linha, coluna = i // 5, i % 5
            if tem_free and linha == 2 and coluna == 2:
                # FREE sits between the two points around the center of the middle row.
                x = (pontos[11][0] + pontos[12][0]) // 2
                y = pontos[11][1]
            else:
                x, y = next(restantes)
            celulas.append({
                "linha": linha,
                "coluna": coluna,
                "coluna_bingo": "BINGO"[coluna],
                "centro_x": int(x),
                "centro_y": int(y),
            })

        return {"celulas": celulas}

    def desenhar_pontos_marcados(self, molde_bytes: bytes, pontos):
        """Desenha os pontos marcados sobre a imagem para visualização."""
        img = Image.open(io.BytesIO(molde_bytes)).convert("RGBA")
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype(self.font_path, 20)

        for i, (x, y) in enumerate(pontos):
            raio = 10
            draw.ellipse([x-raio, y-raio, x+raio, y+raio],
                         fill='green', outline='darkgreen', width=3)

            numero = str(i + 1)
            bbox = draw.textbbox((0, 0), numero, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            draw.text((x - text_width//2, y - text_height//2),
                      numero, fill='white', font=font)

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
