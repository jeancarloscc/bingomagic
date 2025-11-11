from PIL import Image, ImageDraw, ImageFont
import json
import io
import os

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


class MoldePersonalizado:
    """Gerencia moldes personalizados de bingo com configuração manual."""

    def __init__(self, font_path: str):
        self.font_path = font_path

    def criar_configuracao_padrao(self, largura_img, altura_img):
        """Cria uma configuração padrão de grade 5x5."""
        # Define margens e calcula posições
        margem_x = largura_img * 0.15
        margem_y = altura_img * 0.15

        area_util_x = largura_img - (2 * margem_x)
        area_util_y = altura_img - (2 * margem_y)

        espaco_x = area_util_x / 5
        espaco_y = area_util_y / 5

        configuracao = {
            "dimensoes": {
                "largura": largura_img,
                "altura": altura_img
            },
            "celulas": []
        }

        for linha in range(5):
            for coluna in range(5):
                centro_x = int(margem_x + (coluna * espaco_x) + (espaco_x / 2))
                centro_y = int(margem_y + (linha * espaco_y) + (espaco_y / 2))

                configuracao["celulas"].append({
                    "linha": linha,
                    "coluna": coluna,
                    "coluna_bingo": "BINGO"[coluna],
                    "centro_x": centro_x,
                    "centro_y": centro_y
                })

        return configuracao

    def salvar_configuracao(self, configuracao, caminho):
        """Salva a configuração do molde em JSON."""
        with open(caminho, 'w', encoding='utf-8') as f:
            json.dump(configuracao, indent=2, ensure_ascii=False, fp=f)

    def carregar_configuracao(self, caminho):
        """Carrega a configuração do molde de um JSON."""
        with open(caminho, 'r', encoding='utf-8') as f:
            return json.load(f)

    def gerar_cartela(self, molde_path, bingo_card, configuracao, numero_cartela=1, tamanho_fonte=60):
        """Gera uma cartela preenchida usando a configuração fornecida."""
        # Carrega o molde
        imagem = Image.open(molde_path)
        font = ImageFont.truetype(self.font_path, tamanho_fonte)
        draw = ImageDraw.Draw(imagem)

        # Pega a matriz de números
        matriz = bingo_card.to_matrix()

        # Prepara dados para JSON
        dados_json = {
            'numero_cartela': numero_cartela,
            'celulas': []
        }

        # Preenche os números nas posições configuradas
        for celula in configuracao["celulas"]:
            linha = celula["linha"]
            coluna = celula["coluna"]
            valor = matriz[linha][coluna]

            # Pega as coordenadas do centro
            centro_x = celula["centro_x"]
            centro_y = celula["centro_y"]

            # Calcula posição do texto (centralizado)
            text_bbox = draw.textbbox((0, 0), valor, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]

            pos_x = centro_x - text_width // 2
            pos_y = centro_y - text_height // 2

            # Desenha o texto
            draw.text((pos_x, pos_y), valor, fill=(0, 0, 0), font=font)

            # Adiciona ao JSON
            dados_json['celulas'].append({
                'linha': linha,
                'coluna': coluna,
                'coluna_bingo': celula["coluna_bingo"],
                'numero': valor,
                'coordenadas': {
                    'centro_x': centro_x,
                    'centro_y': centro_y
                }
            })

        # Salva a imagem
        buffer_img = io.BytesIO()
        imagem.save(buffer_img, format="PNG")
        buffer_img.seek(0)

        # Salva o JSON
        json_str = json.dumps(dados_json, indent=2, ensure_ascii=False)

        return buffer_img, json_str

    def visualizar_grade(self, molde_path, configuracao):
        """Visualiza a grade de posições sobre o molde (para preview)."""
        imagem = Image.open(molde_path)
        draw = ImageDraw.Draw(imagem)

        # Desenha círculos nos centros configurados
        for celula in configuracao["celulas"]:
            x = celula["centro_x"]
            y = celula["centro_y"]
            linha = celula["linha"]
            coluna = celula["coluna"]

            # Desenha um círculo pequeno
            raio = 5
            draw.ellipse([x-raio, y-raio, x+raio, y+raio],
                         fill='red', outline='red')

            # Desenha o índice
            font = ImageFont.truetype(self.font_path, 20)
            draw.text((x+10, y-10), f"{linha},{coluna}",
                      fill=(255, 0, 0), font=font)

        buffer = io.BytesIO()
        imagem.save(buffer, format="PNG")
        buffer.seek(0)

        return buffer

    def detectar_quadrados_brancos(self, imagem_path: str, min_area=500, max_area=50000, esperado=24):
        """
        Detecta automaticamente os quadrados brancos/claros no molde.

        Args:
            imagem_path: Caminho para a imagem do molde
            min_area: Área mínima do quadrado em pixels
            max_area: Área máxima do quadrado em pixels
            esperado: Quantidade esperada de quadrados (24 ou 25)

        Returns:
            Configuração com as posições detectadas ou None se falhar
        """
        if not CV2_AVAILABLE:
            raise ImportError(
                "OpenCV não está instalado. Instale com: pip install opencv-python numpy"
            )

        # Carrega a imagem
        img = cv2.imread(imagem_path)
        if img is None:
            return None

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Aplica blur para reduzir ruído
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Detecta bordas usando Canny
        edges = cv2.Canny(blurred, 50, 150)

        # Dilata as bordas para conectar linhas quebradas
        kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(edges, kernel, iterations=2)

        # Encontra contornos
        contours, _ = cv2.findContours(
            dilated, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        # Filtra retângulos/quadrados
        quadrados = []
        for contour in contours:
            # Aproxima o contorno
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * peri, True)

            # Se tem 4 vértices, pode ser um quadrado/retângulo
            if len(approx) == 4:
                x, y, w, h = cv2.boundingRect(approx)
                area = w * h
                aspect_ratio = w / float(h) if h > 0 else 0

                # Filtra por tamanho e proporção (deve ser aproximadamente quadrado)
                if min_area < area < max_area and 0.7 < aspect_ratio < 1.4:
                    quadrados.append({
                        'x': x,
                        'y': y,
                        'width': w,
                        'height': h,
                        'center_x': x + w // 2,
                        'center_y': y + h // 2,
                        'area': area
                    })

        # Remove duplicatas (quadrados muito próximos)
        quadrados_filtrados = []
        for q1 in quadrados:
            duplicata = False
            for q2 in quadrados_filtrados:
                dist = np.sqrt((q1['center_x'] - q2['center_x'])**2 +
                               (q1['center_y'] - q2['center_y'])**2)
                if dist < 20:  # Se estão muito próximos, é duplicata
                    duplicata = True
                    break
            if not duplicata:
                quadrados_filtrados.append(q1)

        quadrados = quadrados_filtrados

        # Ordena por posição (top-to-bottom, left-to-right)
        quadrados = sorted(quadrados, key=lambda q: (
            q['center_y'], q['center_x']))

        # Agrupa em linhas (tolerância na vertical)
        linhas = []
        linha_atual = []
        y_anterior = None
        tolerancia_y = 30  # pixels

        for quadrado in quadrados:
            if y_anterior is None or abs(quadrado['center_y'] - y_anterior) < tolerancia_y:
                linha_atual.append(quadrado)
            else:
                if linha_atual:
                    linhas.append(
                        sorted(linha_atual, key=lambda q: q['center_x']))
                linha_atual = [quadrado]
            y_anterior = quadrado['center_y']

        if linha_atual:
            linhas.append(sorted(linha_atual, key=lambda q: q['center_x']))

        # Verifica se temos 5 linhas (podem ter 4 ou 5 quadrados cada)
        # A linha do meio pode ter apenas 4 se o centro for FREE
        linhas_validas = [linha for linha in linhas if 4 <= len(linha) <= 5]

        if len(linhas_validas) < 5:
            # Retorna informação de debug
            total_quadrados = len(quadrados)
            print(f"DEBUG: Encontrados {total_quadrados} quadrados no total")
            print(f"DEBUG: Linhas formadas: {len(linhas)}")
            for i, linha in enumerate(linhas):
                print(f"DEBUG: Linha {i}: {len(linha)} quadrados")
            return None

        # Pega as primeiras 5 linhas válidas
        linhas = linhas_validas[:5]

        # Verifica se o total detectado corresponde ao esperado
        # Se esperado é 24, deve ter uma linha com 4 quadrados (centro FREE)
        # Se esperado é 25, todas as linhas devem ter 5 quadrados
        total_detectado = sum(len(linha) for linha in linhas)

        if esperado == 24:
            # Deve ter exatamente 24 quadrados (uma linha com 4)
            if total_detectado != 24:
                print(
                    f"DEBUG: Esperado 24 quadrados, mas detectou {total_detectado}")
                return None

            # Procura a linha do meio (índice 2) com 4 quadrados e adiciona o FREE
            linha_meio_idx = 2
            if len(linhas) > linha_meio_idx and len(linhas[linha_meio_idx]) == 4:
                linha_meio = linhas[linha_meio_idx]

                # Calcula a posição do FREE
                # Os 4 quadrados são: B(0), I(1), G(2), O(3)
                # O N (FREE) deve ficar entre I(1) e G(2)
                x_medio = (linha_meio[1]['center_x'] +
                           linha_meio[2]['center_x']) // 2
                y_medio = linha_meio[1]['center_y']

                # Insere o FREE na posição 2 (índice N)
                linha_meio.insert(2, {
                    'x': x_medio - 50,
                    'y': y_medio - 50,
                    'width': 100,
                    'height': 100,
                    'center_x': x_medio,
                    'center_y': y_medio,
                    'area': 10000,
                    'is_free': True
                })
        elif esperado == 25:
            # Deve ter exatamente 25 quadrados (todas as linhas com 5)
            if total_detectado != 25:
                print(
                    f"DEBUG: Esperado 25 quadrados, mas detectou {total_detectado}")
                return None

        # Cria a configuração
        configuracao = {
            "dimensoes": {
                "largura": img.shape[1],
                "altura": img.shape[0]
            },
            "celulas": []
        }

        for i, linha in enumerate(linhas):
            for j, quadrado in enumerate(linha):
                celula = {
                    "linha": i,
                    "coluna": j,
                    "coluna_bingo": "BINGO"[j],
                    "centro_x": quadrado['center_x'],
                    "centro_y": quadrado['center_y']
                }
                # Marca o centro como FREE
                if i == 2 and j == 2:
                    celula["is_free"] = True
                configuracao["celulas"].append(celula)

        return configuracao

    def visualizar_deteccao(self, imagem_path: str, min_area=500, max_area=50000, esperado=24):
        """Visualiza os quadrados brancos detectados (para debug)."""
        if not CV2_AVAILABLE:
            raise ImportError(
                "OpenCV não está instalado. Instale com: pip install opencv-python numpy"
            )

        configuracao = self.detectar_quadrados_brancos(
            imagem_path, min_area, max_area, esperado=esperado)

        if configuracao is None:
            return None, None

        # Carrega a imagem original
        img = cv2.imread(imagem_path)

        # Desenha os quadrados detectados
        for celula in configuracao["celulas"]:
            x = celula["centro_x"]
            y = celula["centro_y"]
            linha = celula["linha"]
            coluna = celula["coluna"]

            # Desenha um círculo verde
            cv2.circle(img, (x, y), 8, (0, 255, 0), -1)

            # Desenha o índice
            cv2.putText(img, f"{linha},{coluna}", (x+15, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

        # Converte para PIL
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)

        buffer = io.BytesIO()
        pil_img.save(buffer, format="PNG")
        buffer.seek(0)

        return buffer, configuracao
