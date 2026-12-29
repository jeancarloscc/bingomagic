from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFont

from bingomagic.core.premio_manager import Premio


@dataclass(frozen=True)
class EventoInfo:
    """Metadados de um evento de bingo usados no cabeçalho da lista."""
    titulo: str = "Bingo Entre Amigos"
    data: str = ""
    hora: str = ""
    local: str = ""
    valor: str = ""


class _FontSet(NamedTuple):
    titulo: ImageFont.FreeTypeFont
    info: ImageFont.FreeTypeFont
    info_bold: ImageFont.FreeTypeFont
    premio_num: ImageFont.FreeTypeFont
    premio_texto: ImageFont.FreeTypeFont


class PremioCardGenerator:
    """Renderiza listas de prêmios em página A4 (6 listas — 2 colunas × 3 linhas)."""

    # Página A4 a 300 DPI: 2480 × 3508 px
    A4_WIDTH = 2480
    A4_HEIGHT = 3508

    LIST_WIDTH = 1150
    # 3 rows must fit the A4 height: (3508 - 2*50 - 2*30) // 3 = 1116.
    LIST_HEIGHT = 1116

    MARGIN_X = 50
    MARGIN_Y = 50
    SPACING_X = 30
    SPACING_Y = 30

    def __init__(self, font_path: str) -> None:
        self.font_path = font_path

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------

    def gerar_premios(self, premios: list[Premio], evento: EventoInfo,
                      copias_por_lista: int = 6) -> tuple[BytesIO, BytesIO]:
        """Monta a página A4 com até 6 cópias da lista e a devolve como (PDF, PNG para preview)."""
        pagina = self._montar_pagina(premios, evento, copias_por_lista)
        pdf, png = BytesIO(), BytesIO()
        pagina.save(pdf, format="PDF", resolution=300.0)
        pagina.save(png, format="PNG")
        pdf.seek(0)
        png.seek(0)
        return pdf, png

    # ------------------------------------------------------------------
    # Montagem de página
    # ------------------------------------------------------------------

    def _montar_pagina(self, premios: list[Premio], evento: EventoInfo,
                       copias_por_lista: int) -> Image.Image:
        if not premios:
            raise ValueError("Lista de prêmios está vazia")
        listas = [premios] * min(copias_por_lista, 6)
        return self._criar_pagina_a4(listas, evento)

    def _criar_pagina_a4(self, listas: list[list[Premio]],
                         evento: EventoInfo) -> Image.Image:
        pagina = Image.new("RGB", (self.A4_WIDTH, self.A4_HEIGHT), "white")
        for idx, lista in enumerate(listas[:6]):
            if not lista:
                continue
            col = idx % 2
            row = idx // 2
            x = self.MARGIN_X + col * (self.LIST_WIDTH + self.SPACING_X)
            y = self.MARGIN_Y + row * (self.LIST_HEIGHT + self.SPACING_Y)
            pagina.paste(self._criar_lista_premios(lista, evento), (x, y))
        return pagina

    def _criar_lista_premios(self, premios: list[Premio],
                             evento: EventoInfo) -> Image.Image:
        img = Image.new("RGB", (self.LIST_WIDTH, self.LIST_HEIGHT), "white")
        draw = ImageDraw.Draw(img)
        fontes = self._carregar_fontes()

        y = self._desenhar_titulo(draw, evento.titulo, fontes, y_offset=20)
        y = self._desenhar_separador(draw, y)
        y = self._desenhar_info_evento(draw, evento, fontes, y_offset=y)
        y = self._desenhar_separador(draw, y)
        self._desenhar_tabela_premios(draw, premios, fontes, y_inicio=y)

        return img

    # ------------------------------------------------------------------
    # Desenho — cada método faz exatamente uma coisa
    # ------------------------------------------------------------------

    def _carregar_fontes(self) -> _FontSet:
        def font(tamanho: int) -> ImageFont.FreeTypeFont:
            return ImageFont.truetype(self.font_path, tamanho)

        return _FontSet(
            titulo=font(65),
            info=font(32),
            info_bold=font(36),
            premio_num=font(28),
            premio_texto=font(24),
        )

    def _desenhar_titulo(self, draw: ImageDraw.ImageDraw, titulo: str,
                         fontes: _FontSet, y_offset: int) -> int:
        bbox = draw.textbbox((0, 0), titulo, font=fontes.titulo)
        if bbox[2] - bbox[0] > self.LIST_WIDTH - 40:
            raise ValueError("O título do evento não cabe na lista. Use um texto mais curto.")
        x = (self.LIST_WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((x, y_offset), titulo, fill="black", font=fontes.titulo)
        return y_offset + 85

    def _desenhar_separador(self, draw: ImageDraw.ImageDraw, y_offset: int) -> int:
        draw.line([(20, y_offset), (self.LIST_WIDTH - 20, y_offset)],
                  fill="black", width=2)
        return y_offset + 15

    def _desenhar_info_evento(self, draw: ImageDraw.ImageDraw, evento: EventoInfo,
                              fontes: _FontSet, y_offset: int) -> int:
        esquerda_y = y_offset
        if evento.data:
            draw.text((20, esquerda_y), f"Data: {evento.data}",
                      fill="black", font=fontes.info_bold)
            esquerda_y += 40
        if evento.hora:
            draw.text((20, esquerda_y), f"Hora: {evento.hora}",
                      fill="black", font=fontes.info)

        direita_y = y_offset
        if evento.valor:
            texto_valor = f"Valor: {evento.valor}"
            bbox = draw.textbbox((0, 0), texto_valor, font=fontes.info_bold)
            x = self.LIST_WIDTH - (bbox[2] - bbox[0]) - 20
            draw.text((x, direita_y), texto_valor, fill="red", font=fontes.info_bold)
            direita_y += 40
        if evento.local:
            if fontes.info.getlength(f"Local: {evento.local}") > 430:
                raise ValueError("O local do evento não cabe na lista. Use um texto mais curto.")
            draw.text((self.LIST_WIDTH - 450, direita_y),
                      f"Local: {evento.local}", fill="black", font=fontes.info)

        return y_offset + 90

    def _desenhar_tabela_premios(self, draw: ImageDraw.ImageDraw,
                                 premios: list[Premio], fontes: _FontSet,
                                 y_inicio: int) -> None:
        col_width = (self.LIST_WIDTH - 60) // 2
        row_height = 115

        max_premios = (self.LIST_HEIGHT - y_inicio) // row_height * 2
        if len(premios) > max_premios:
            raise ValueError(f"A lista comporta no máximo {max_premios} prêmios")
        for idx, premio in enumerate(premios):
            col = idx % 2
            row = idx // 2
            cell_x = 20 + col * (col_width + 20)
            cell_y = y_inicio + row * row_height
            self._desenhar_celula_premio(draw, premio, cell_x, cell_y,
                                         col_width, row_height, fontes)

    def _desenhar_celula_premio(self, draw: ImageDraw.ImageDraw, premio: Premio,
                                cell_x: int, cell_y: int, col_width: int,
                                row_height: int, fontes: _FontSet) -> None:
        draw.rectangle(
            [cell_x, cell_y, cell_x + col_width, cell_y + row_height - 5],
            outline="black", width=2
        )
        draw.text((cell_x + 10, cell_y + 10),
                  f"{premio.ordem}º {premio.tipo}:",
                  fill="black", font=fontes.premio_num)

        linhas = self._quebrar_texto(premio.descricao, fontes.premio_texto, col_width - 20)
        if len(linhas) > 3 or any(fontes.premio_texto.getlength(l) > col_width - 20 for l in linhas):
            raise ValueError(f"A descrição do {premio.ordem}º prêmio não cabe na lista. "
                             "Use um texto mais curto.")
        desc_y = cell_y + 45
        for linha in linhas:
            draw.text((cell_x + 10, desc_y), linha, fill="black", font=fontes.premio_texto)
            desc_y += 25

    def _quebrar_texto(self, texto: str, font: ImageFont.FreeTypeFont,
                       largura_maxima: int) -> list[str]:
        """Quebra o texto em linhas que cabem dentro de `largura_maxima` pixels."""
        palavras = texto.split()
        linhas: list[str] = []
        linha_atual: list[str] = []

        for palavra in palavras:
            candidato = " ".join(linha_atual + [palavra])
            bbox = font.getbbox(candidato)
            largura = bbox[2] - bbox[0]

            if largura <= largura_maxima:
                linha_atual.append(palavra)
            else:
                if linha_atual:
                    linhas.append(" ".join(linha_atual))
                linha_atual = [palavra]

        if linha_atual:
            linhas.append(" ".join(linha_atual))

        return linhas or [texto]
