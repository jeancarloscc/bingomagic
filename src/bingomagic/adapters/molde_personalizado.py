from __future__ import annotations

import io
import json
import logging

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)

_Quadrado = dict  # {"x", "y", "width", "height", "center_x", "center_y", "area"}
_Configuracao = dict  # {"celulas": [...]}


class MoldePersonalizado:
    """Gerencia moldes personalizados de bingo com configuração manual ou automática."""

    def __init__(self, font_path: str) -> None:
        self.font_path = font_path

    # ------------------------------------------------------------------
    # Configuração de grade
    # ------------------------------------------------------------------

    def criar_configuracao_padrao(self, largura_img: int, altura_img: int) -> _Configuracao:
        """Cria uma grade uniforme 5×5 centralizada sobre o molde."""
        margem_x = largura_img * 0.15
        margem_y = altura_img * 0.15
        espaco_x = (largura_img - 2 * margem_x) / 5
        espaco_y = (altura_img - 2 * margem_y) / 5

        celulas = [
            {
                "linha": linha,
                "coluna": coluna,
                "coluna_bingo": "BINGO"[coluna],
                "centro_x": int(margem_x + coluna * espaco_x + espaco_x / 2),
                "centro_y": int(margem_y + linha * espaco_y + espaco_y / 2),
            }
            for linha in range(5)
            for coluna in range(5)
        ]
        return {"celulas": celulas}

    # ------------------------------------------------------------------
    # Geração de cartela
    # ------------------------------------------------------------------

    def gerar_cartela(self, molde_bytes: bytes, bingo_card, configuracao: _Configuracao,
                      numero_cartela: int = 1, tamanho_fonte: int = 60) -> tuple[io.BytesIO, str]:
        """Renderiza os números sobre o molde e retorna (imagem PNG, JSON com dados)."""
        imagem = Image.open(io.BytesIO(molde_bytes)).convert("RGBA")
        font = ImageFont.truetype(self.font_path, tamanho_fonte)
        draw = ImageDraw.Draw(imagem)
        matriz = bingo_card.to_matrix()

        dados_json: dict = {"numero_cartela": numero_cartela, "celulas": []}

        for celula in configuracao["celulas"]:
            valor = matriz[celula["linha"]][celula["coluna"]]
            pos_x, pos_y = self._posicao_centralizada(draw, font, valor,
                                                       celula["centro_x"], celula["centro_y"])
            draw.text((pos_x, pos_y), valor, fill=(0, 0, 0), font=font)
            dados_json["celulas"].append({
                "linha": celula["linha"],
                "coluna": celula["coluna"],
                "coluna_bingo": celula["coluna_bingo"],
                "numero": valor,
                "coordenadas": {"centro_x": celula["centro_x"], "centro_y": celula["centro_y"]},
            })

        return self._imagem_para_buffer(imagem), json.dumps(dados_json, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # Visualização
    # ------------------------------------------------------------------

    def visualizar_grade(self, molde_bytes: bytes, configuracao: _Configuracao) -> io.BytesIO:
        """Sobrepõe pontos vermelhos nos centros configurados (para preview)."""
        imagem = Image.open(io.BytesIO(molde_bytes)).convert("RGBA")
        draw = ImageDraw.Draw(imagem)
        font = ImageFont.truetype(self.font_path, 20)

        for celula in configuracao["celulas"]:
            x, y = celula["centro_x"], celula["centro_y"]
            raio = 5
            draw.ellipse([x - raio, y - raio, x + raio, y + raio], fill="red", outline="red")
            draw.text((x + 10, y - 10), f"{celula['linha']},{celula['coluna']}",
                      fill=(255, 0, 0), font=font)

        return self._imagem_para_buffer(imagem)

    # ------------------------------------------------------------------
    # Detecção automática — orquestrador
    # ------------------------------------------------------------------

    def detectar_quadrados_brancos(self, molde_bytes: bytes, min_area: int = 500,
                                   max_area: int = 50000,
                                   esperado: int = 24) -> _Configuracao | None:
        """
        Detecta os quadrados do molde via OpenCV e retorna a configuração de células.

        Retorna None se a quantidade detectada não bater com `esperado`.
        """
        img = self._decodificar(molde_bytes)
        if img is None:
            return None

        quadrados = self._detectar_retangulos(img, min_area, max_area)
        quadrados = self._remover_duplicatas(quadrados)
        linhas = self._agrupar_em_linhas(quadrados)

        contagens = [5, 5, 4, 5, 5] if esperado == 24 else [5] * 5
        # Bottom-up so a detected BINGO header row above the grid is skipped.
        for inicio in reversed(range(len(linhas) - 4)):
            if [len(l) for l in linhas[inicio:inicio + 5]] == contagens:
                linhas_validas = linhas[inicio:inicio + 5]
                break
        else:
            logger.debug("Squares per row: %s", [len(l) for l in linhas])
            return None

        if esperado == 24:
            linhas_validas = self._inserir_free(linhas_validas)

        return self._construir_configuracao(linhas_validas)

    def visualizar_deteccao(self, molde_bytes: bytes, min_area: int = 500,
                            max_area: int = 50000,
                            esperado: int = 24) -> tuple[io.BytesIO | None, _Configuracao | None]:
        """Retorna preview com pontos verdes sobre os quadrados detectados."""
        configuracao = self.detectar_quadrados_brancos(molde_bytes, min_area, max_area, esperado)
        if configuracao is None:
            return None, None

        img = self._decodificar(molde_bytes)
        for celula in configuracao["celulas"]:
            x, y = celula["centro_x"], celula["centro_y"]
            cv2.circle(img, (x, y), 8, (0, 255, 0), -1)
            cv2.putText(img, f"{celula['linha']},{celula['coluna']}", (x + 15, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        buffer = self._imagem_para_buffer(Image.fromarray(img_rgb))
        return buffer, configuracao

    # ------------------------------------------------------------------
    # Detecção automática — métodos privados (SRP)
    # ------------------------------------------------------------------

    def _detectar_retangulos(self, img, min_area: int,
                              max_area: int) -> list[_Quadrado]:
        """Encontra contornos quadrangulares dentro do intervalo de área especificado."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(edges, kernel, iterations=2)

        contours, _ = cv2.findContours(dilated, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        quadrados: list[_Quadrado] = []

        for contour in contours:
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
            if len(approx) != 4:
                continue

            x, y, w, h = cv2.boundingRect(approx)
            area = w * h
            proporcao = w / float(h) if h > 0 else 0

            if min_area < area < max_area and 0.7 < proporcao < 1.4:
                quadrados.append({
                    "x": x, "y": y, "width": w, "height": h,
                    "center_x": x + w // 2, "center_y": y + h // 2,
                    "area": area,
                })

        return quadrados

    def _remover_duplicatas(self, quadrados: list[_Quadrado],
                             distancia_minima: int = 20) -> list[_Quadrado]:
        """Remove quadrados cujos centros estão a menos de `distancia_minima` pixels."""
        unicos: list[_Quadrado] = []
        for candidato in quadrados:
            if not any(
                np.sqrt((candidato["center_x"] - u["center_x"]) ** 2
                        + (candidato["center_y"] - u["center_y"]) ** 2) < distancia_minima
                for u in unicos
            ):
                unicos.append(candidato)
        return unicos

    def _agrupar_em_linhas(self, quadrados: list[_Quadrado],
                            tolerancia_y: int = 30) -> list[list[_Quadrado]]:
        """Agrupa quadrados em linhas horizontais por proximidade vertical."""
        ordenados = sorted(quadrados, key=lambda q: (q["center_y"], q["center_x"]))
        linhas: list[list[_Quadrado]] = []
        linha_atual: list[_Quadrado] = []
        y_anterior: int | None = None

        for quadrado in ordenados:
            if y_anterior is None or abs(quadrado["center_y"] - y_anterior) < tolerancia_y:
                linha_atual.append(quadrado)
            else:
                linhas.append(sorted(linha_atual, key=lambda q: q["center_x"]))
                linha_atual = [quadrado]
            y_anterior = quadrado["center_y"]

        if linha_atual:
            linhas.append(sorted(linha_atual, key=lambda q: q["center_x"]))

        return linhas

    def _inserir_free(self, linhas: list[list[_Quadrado]]) -> list[list[_Quadrado]]:
        """Insere o centro do FREE na posição N da linha do meio (que tem 4 quadrados)."""
        linha_meio = linhas[2]
        linha_meio.insert(2, {
            "center_x": (linha_meio[1]["center_x"] + linha_meio[2]["center_x"]) // 2,
            "center_y": linha_meio[1]["center_y"],
        })
        return linhas

    def _construir_configuracao(self, linhas: list[list[_Quadrado]]) -> _Configuracao:
        """Converte linhas de quadrados detectados em dicionário de configuração."""
        celulas = [
            {
                "linha": i,
                "coluna": j,
                "coluna_bingo": "BINGO"[j],
                "centro_x": quadrado["center_x"],
                "centro_y": quadrado["center_y"],
            }
            for i, linha in enumerate(linhas)
            for j, quadrado in enumerate(linha)
        ]
        return {"celulas": celulas}

    # ------------------------------------------------------------------
    # Utilitário
    # ------------------------------------------------------------------

    @staticmethod
    def _decodificar(molde_bytes: bytes):
        return cv2.imdecode(np.frombuffer(molde_bytes, np.uint8), cv2.IMREAD_COLOR)

    @staticmethod
    def _posicao_centralizada(draw: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont,
                               texto: str, centro_x: int, centro_y: int) -> tuple[int, int]:
        bbox = draw.textbbox((0, 0), texto, font=font)
        return (centro_x - (bbox[2] - bbox[0]) // 2,
                centro_y - (bbox[3] - bbox[1]) // 2)

    @staticmethod
    def _imagem_para_buffer(imagem: Image.Image) -> io.BytesIO:
        buffer = io.BytesIO()
        imagem.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
