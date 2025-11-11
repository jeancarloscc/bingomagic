from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from typing import List, Optional
import os
from core.premio_manager import Premio


class PremioCardGenerator:
    """Gera lista de prêmios no formato tabular, 6 listas por página A4."""

    # Página A4 em pixels (300 DPI): 21cm x 29.7cm = 2480px x 3508px
    A4_WIDTH = 2480
    A4_HEIGHT = 3508

    # Dimensões de cada lista de prêmios (1/6 da página com margens)
    # Aproximadamente 11.5cm x 12.5cm = 1358px x 1476px
    LIST_WIDTH = 1150
    LIST_HEIGHT = 1580

    # Margens e espaçamentos
    MARGIN_X = 50
    MARGIN_Y = 50
    SPACING_X = 30
    SPACING_Y = 30

    def __init__(self, font_path: str):
        """
        Inicializa o gerador de listas de prêmios.

        Args:
            font_path: Caminho para o arquivo de fonte a ser usado
        """
        self.font_path = font_path
        self.use_default_font = not os.path.exists(font_path)
        if self.use_default_font:
            print(
                f"⚠️ Fonte não encontrada: {font_path}. Usando fonte padrão.")

    def _criar_lista_premios(self, premios: List[Premio],
                             titulo: str = "Bingo Entre Amigos",
                             data: str = "",
                             hora: str = "",
                             local: str = "",
                             valor: str = "") -> Image.Image:
        """
        Cria uma lista de prêmios no formato tabular (similar à imagem de exemplo).

        Args:
            premios: Lista de até 10 prêmios
            titulo: Título do evento
            data: Data do evento
            hora: Hora do evento
            local: Local do evento
            valor: Valor da cartela

        Returns:
            Imagem PIL da lista
        """
        # Cria uma imagem branca
        img = Image.new('RGB', (self.LIST_WIDTH, self.LIST_HEIGHT), 'white')
        draw = ImageDraw.Draw(img)

        # Carrega fontes
        try:
            if not self.use_default_font:
                font_titulo = ImageFont.truetype(self.font_path, 65)
                font_info = ImageFont.truetype(self.font_path, 32)
                font_info_bold = ImageFont.truetype(self.font_path, 36)
                font_premio_num = ImageFont.truetype(self.font_path, 28)
                font_premio_text = ImageFont.truetype(self.font_path, 24)
            else:
                font_titulo = ImageFont.load_default()
                font_info = ImageFont.load_default()
                font_info_bold = ImageFont.load_default()
                font_premio_num = ImageFont.load_default()
                font_premio_text = ImageFont.load_default()
        except:
            font_titulo = ImageFont.load_default()
            font_info = ImageFont.load_default()
            font_info_bold = ImageFont.load_default()
            font_premio_num = ImageFont.load_default()
            font_premio_text = ImageFont.load_default()

        y_offset = 20

        # Título
        titulo_bbox = draw.textbbox((0, 0), titulo, font=font_titulo)
        titulo_width = titulo_bbox[2] - titulo_bbox[0]
        titulo_x = (self.LIST_WIDTH - titulo_width) // 2
        draw.text((titulo_x, y_offset), titulo, fill='black', font=font_titulo)
        y_offset += 85

        # Linha separadora
        draw.line([(20, y_offset), (self.LIST_WIDTH - 20, y_offset)],
                  fill='black', width=2)
        y_offset += 15

        # Informações do evento (Data, Hora, Local, Valor)
        info_y = y_offset

        # Coluna esquerda (Data e Hora)
        if data:
            draw.text((20, info_y), f"Data: {data}",
                      fill='black', font=font_info_bold)
            info_y += 40
        if hora:
            draw.text((20, info_y), f"Hora: {hora}",
                      fill='black', font=font_info)
            info_y += 40

        # Coluna direita (Valor e Local)
        info_y = y_offset
        if valor:
            valor_text = f"Valor: {valor}"
            valor_bbox = draw.textbbox((0, 0), valor_text, font=font_info_bold)
            valor_width = valor_bbox[2] - valor_bbox[0]
            draw.text((self.LIST_WIDTH - valor_width - 20, info_y),
                      valor_text, fill='red', font=font_info_bold)
            info_y += 40
        if local:
            local_text = f"Local: {local}"
            draw.text((self.LIST_WIDTH - 450, info_y),
                      local_text, fill='black', font=font_info)

        y_offset += 90

        # Linha separadora antes da tabela
        draw.line([(20, y_offset), (self.LIST_WIDTH - 20, y_offset)],
                  fill='black', width=2)
        y_offset += 10

        # Tabela de prêmios (2 colunas)
        table_start_y = y_offset
        col_width = (self.LIST_WIDTH - 60) // 2
        row_height = 115

        # Desenha até 10 prêmios (5 linhas x 2 colunas)
        for idx, premio in enumerate(premios[:10]):
            col = idx % 2
            row = idx // 2

            # Posição da célula
            cell_x = 20 + col * (col_width + 20)
            cell_y = table_start_y + row * row_height

            # Desenha borda da célula
            draw.rectangle(
                [cell_x, cell_y, cell_x + col_width, cell_y + row_height - 5],
                outline='black',
                width=2
            )

            # Desenha número do prêmio (ex: "1º Quina:")
            premio_num_text = f"{premio.ordem}º {premio.tipo}:"
            draw.text((cell_x + 10, cell_y + 10), premio_num_text,
                      fill='black', font=font_premio_num)

            # Desenha descrição do prêmio (quebra em múltiplas linhas se necessário)
            desc_lines = self._quebrar_texto_celula(premio.descricao,
                                                    font_premio_text,
                                                    col_width - 20)
            desc_y = cell_y + 45
            for line in desc_lines[:3]:  # Máximo 3 linhas
                draw.text((cell_x + 10, desc_y), line,
                          fill='black', font=font_premio_text)
                desc_y += 25

        return img

    def _quebrar_texto_celula(self, texto: str, font: ImageFont, max_width: int) -> List[str]:
        """
        Quebra o texto em múltiplas linhas para caber na célula.

        Args:
            texto: Texto a ser quebrado
            font: Fonte utilizada
            max_width: Largura máxima em pixels

        Returns:
            Lista de linhas de texto
        """
        palavras = texto.split()
        linhas = []
        linha_atual = []

        for palavra in palavras:
            teste_linha = ' '.join(linha_atual + [palavra])
            # Cria um draw temporário para medir o texto
            temp_img = Image.new('RGB', (1, 1))
            temp_draw = ImageDraw.Draw(temp_img)
            try:
                bbox = temp_draw.textbbox((0, 0), teste_linha, font=font)
                width = bbox[2] - bbox[0]
            except:
                width = len(teste_linha) * 8  # Fallback aproximado

            if width <= max_width:
                linha_atual.append(palavra)
            else:
                if linha_atual:
                    linhas.append(' '.join(linha_atual))
                linha_atual = [palavra]

        if linha_atual:
            linhas.append(' '.join(linha_atual))

        return linhas if linhas else [texto]

    def _criar_pagina_a4(self,
                         todas_listas_premios: List[List[Premio]],
                         titulo: str = "Bingo Entre Amigos",
                         data: str = "",
                         hora: str = "",
                         local: str = "",
                         valor: str = "") -> Image.Image:
        """
        Cria uma página A4 com até 6 listas de prêmios (2 colunas x 3 linhas).

        Args:
            todas_listas_premios: Lista contendo até 6 listas de prêmios
            titulo: Título do evento
            data: Data do evento
            hora: Hora do evento
            local: Local do evento
            valor: Valor da cartela

        Returns:
            Imagem PIL da página A4
        """
        # Cria página A4 branca
        pagina = Image.new('RGB', (self.A4_WIDTH, self.A4_HEIGHT), 'white')

        # Calcula posições para grade 2x3
        for idx, lista_premios in enumerate(todas_listas_premios[:6]):
            if not lista_premios:
                continue

            col = idx % 2
            row = idx // 3

            # Calcula posição
            x = self.MARGIN_X + col * (self.LIST_WIDTH + self.SPACING_X)
            y = self.MARGIN_Y + row * (self.LIST_HEIGHT + self.SPACING_Y)

            # Cria e cola a lista
            lista_img = self._criar_lista_premios(
                lista_premios,
                titulo=titulo,
                data=data,
                hora=hora,
                local=local,
                valor=valor
            )
            pagina.paste(lista_img, (x, y))

        return pagina

    def gerar_pdf_premios(self,
                          premios: List[Premio],
                          titulo: str = "Bingo Entre Amigos",
                          data: str = "",
                          hora: str = "",
                          local: str = "",
                          valor: str = "",
                          copias_por_lista: int = 1) -> BytesIO:
        """
        Gera um PDF com listas de prêmios, 6 listas por página A4.

        Args:
            premios: Lista de prêmios
            titulo: Título do evento
            data: Data do evento
            hora: Hora do evento
            local: Local do evento
            valor: Valor da cartela
            copias_por_lista: Quantas cópias da lista incluir (padrão: 1, máx: 6)

        Returns:
            BytesIO contendo o PDF gerado
        """
        if not premios:
            raise ValueError("Lista de prêmios está vazia")

        # Cria listas (cada lista tem todos os prêmios)
        # copias_por_lista define quantas vezes a mesma lista aparece na página
        listas_para_pagina = []
        for _ in range(min(copias_por_lista, 6)):
            listas_para_pagina.append(premios)

        # Cria a página
        pagina = self._criar_pagina_a4(
            listas_para_pagina,
            titulo=titulo,
            data=data,
            hora=hora,
            local=local,
            valor=valor
        )

        # Salva como PDF
        output = BytesIO()
        pagina.save(output, format='PDF', resolution=300.0)
        output.seek(0)
        return output

    def gerar_imagens_premios(self,
                              premios: List[Premio],
                              titulo: str = "Bingo Entre Amigos",
                              data: str = "",
                              hora: str = "",
                              local: str = "",
                              valor: str = "",
                              copias_por_lista: int = 6) -> List[BytesIO]:
        """
        Gera imagens PNG de listas de prêmios.

        Args:
            premios: Lista de prêmios
            titulo: Título do evento
            data: Data do evento
            hora: Hora do evento
            local: Local do evento
            valor: Valor da cartela
            copias_por_lista: Quantas cópias da lista incluir (padrão: 6)

        Returns:
            Lista de BytesIO contendo as imagens PNG
        """
        if not premios:
            raise ValueError("Lista de prêmios está vazia")

        # Cria listas
        listas_para_pagina = []
        for _ in range(min(copias_por_lista, 6)):
            listas_para_pagina.append(premios)

        # Cria a página
        pagina = self._criar_pagina_a4(
            listas_para_pagina,
            titulo=titulo,
            data=data,
            hora=hora,
            local=local,
            valor=valor
        )

        output = BytesIO()
        pagina.save(output, format='PNG')
        output.seek(0)
        return [output]
