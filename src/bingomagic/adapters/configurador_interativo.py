import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import json
import io


class ConfiguradorInterativo:
    """Permite ao usuário configurar interativamente as posições dos números."""

    def __init__(self, font_path: str):
        self.font_path = font_path

    def criar_interface_cliques(self, imagem_path: str):
        """
        Cria uma interface onde o usuário clica nos 25 pontos do molde.
        Retorna a configuração com as coordenadas.
        """
        img = Image.open(imagem_path)

        if 'pontos_clicados' not in st.session_state:
            st.session_state.pontos_clicados = []

        st.markdown("""
        ### 📍 Instruções:
        1. Clique no **centro** de cada um dos 25 quadrados
        2. Clique na ordem: **linha por linha, da esquerda para direita**
        3. Comece pela linha superior (B, I, N, G, O)
        4. O sistema marcará cada clique com um número
        5. Você pode limpar e recomeçar se errar
        """)

        total_pontos = len(st.session_state.pontos_clicados)
        st.progress(total_pontos / 25)
        st.write(f"**Pontos marcados: {total_pontos}/25**")

        if total_pontos < 25:
            st.info(f"👆 Clique no quadrado número {total_pontos + 1}")
        else:
            st.success("✅ Todos os 25 pontos foram marcados!")

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("🗑️ Limpar Tudo"):
                st.session_state.pontos_clicados = []
                st.rerun()
        with col2:
            if st.button("⬅️ Desfazer Último") and st.session_state.pontos_clicados:
                st.session_state.pontos_clicados.pop()
                st.rerun()
        with col3:
            concluir = st.button("✅ Concluir", disabled=(total_pontos != 25))

        if concluir and total_pontos == 25:
            return self._criar_configuracao_dos_pontos(
                st.session_state.pontos_clicados, img.width, img.height)

        return None

    def _criar_configuracao_dos_pontos(self, pontos, largura, altura):
        """Cria a configuração a partir dos pontos clicados."""
        configuracao = {
            "dimensoes": {"largura": largura, "altura": altura},
            "celulas": []
        }

        total_pontos = len(pontos)
        tem_free = (total_pontos == 24)
        ponto_idx = 0

        for i in range(25):
            linha = i // 5
            coluna = i % 5

            if tem_free and linha == 2 and coluna == 2:
                if ponto_idx >= 12:
                    x_free = (pontos[11][0] + pontos[12][0]) // 2
                    y_free = pontos[11][1]
                else:
                    x_free = largura // 2
                    y_free = altura // 2

                configuracao["celulas"].append({
                    "linha": linha,
                    "coluna": coluna,
                    "coluna_bingo": "BINGO"[coluna],
                    "centro_x": int(x_free),
                    "centro_y": int(y_free),
                    "is_free": True
                })
            else:
                if ponto_idx < len(pontos):
                    x, y = pontos[ponto_idx]
                    configuracao["celulas"].append({
                        "linha": linha,
                        "coluna": coluna,
                        "coluna_bingo": "BINGO"[coluna],
                        "centro_x": int(x),
                        "centro_y": int(y)
                    })
                    ponto_idx += 1

        return configuracao

    def desenhar_pontos_marcados(self, imagem_path: str, pontos):
        """Desenha os pontos marcados sobre a imagem para visualização."""
        img = Image.open(imagem_path)
        draw = ImageDraw.Draw(img)

        try:
            font = ImageFont.truetype(self.font_path, 20)
        except (OSError, IOError):
            font = ImageFont.load_default()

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

    def exportar_configuracao(self, configuracao):
        """Exporta a configuração para JSON."""
        return json.dumps(configuracao, indent=2, ensure_ascii=False)

    def importar_configuracao(self, json_str):
        """Importa uma configuração de JSON."""
        try:
            return json.loads(json_str)
        except (json.JSONDecodeError, ValueError):
            return None
