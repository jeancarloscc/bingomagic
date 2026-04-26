import streamlit as st
import os
import tempfile
import json

from PIL import Image
from adapters.configurador_interativo import ConfiguradorInterativo
from core.bingo_generator import BingoGenerator
from core.bingo_draw import BingoDraw
from core.premio_manager import PremioManager, TipoPremio
from adapters.image_generator import ImageGenerator
from adapters.molde_personalizado import MoldePersonalizado
from adapters.premio_card_generator import PremioCardGenerator, EventoInfo

# --- Configuração inicial ---
st.set_page_config(page_title="Bingo App", layout="centered")
st.title("🎲 Bingo App — Clean Architecture")

# --- Inicialização de estados ---
if "draw" not in st.session_state:
    st.session_state.draw = BingoDraw()

if "premio_manager" not in st.session_state:
    st.session_state.premio_manager = PremioManager()

# --- Definição de abas ---
aba = st.sidebar.radio(
    "Escolha:", ["Gerar Cartelas", "Molde Personalizado", "Lista de Prêmios", "Sorteio"])

# --- Caminhos ---
BASE_DIR = os.path.dirname(__file__)
FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "BebasNeue-Regular.ttf")
MOLDE_PATH = os.path.join(BASE_DIR, "assets", "moldes", "molde1.png")

# Verifica se os arquivos essenciais existem
if not os.path.exists(FONT_PATH):
    st.error(f"❌ Fonte não encontrada: {FONT_PATH}")
    st.stop()
if not os.path.exists(MOLDE_PATH):
    st.warning(f"⚠️ Molde padrão não encontrado: {MOLDE_PATH}")


# ---------------------------------------------------------------------------
# Aba 1: Gerar cartelas
# ---------------------------------------------------------------------------

def render_gerar_cartelas():
    st.header("🧾 Gerar Cartelas de Bingo")
    st.markdown("Gere cartelas de bingo usando o molde padrão.")

    qtd = st.number_input("Quantidade de cartelas:", 1, 50, 5,
                          help="Escolha quantas cartelas deseja gerar")
    tamanho_fonte = st.slider("Tamanho da fonte:", 40, 120, 80,
                              help="Ajuste o tamanho dos números")

    if st.button("🎲 Gerar Cartelas"):
        if not os.path.exists(MOLDE_PATH):
            st.error("❌ Molde padrão não encontrado. Use a aba 'Molde Personalizado'.")
            return

        generator = BingoGenerator()
        image_gen = ImageGenerator(MOLDE_PATH, FONT_PATH)

        for i in range(qtd):
            card = generator.gerar_cartela()
            img = image_gen.gerar_imagem(card, tamanho_fonte=tamanho_fonte)

            col1, col2 = st.columns([3, 1])
            with col1:
                st.image(img, caption=f"Cartela {i+1}", width='stretch')
            with col2:
                st.download_button(
                    label="⬇️ Download PNG",
                    data=img.getvalue(),
                    file_name=f"cartela_{i+1}.png",
                    mime="image/png",
                    key=f"download_padrao_{i}"
                )


# ---------------------------------------------------------------------------
# Aba 2: Molde personalizado — submodos de detecção de posição
# ---------------------------------------------------------------------------

def _render_modo_interativo(tmp_path, total_quadrados, molde_gen):
    st.info("👆 **Modo Interativo Simplificado:** Insira as coordenadas X e Y de cada quadrado")
    st.markdown(f"""
    **Como usar:**
    1. Abra a imagem do molde em um editor (Paint, Photoshop, etc.)
    2. Posicione o mouse no centro de cada quadrado e anote as coordenadas X,Y
    3. Insira as coordenadas abaixo, linha por linha (B, I, N, G, O)
    4. **Total necessário:** {total_quadrados} coordenadas
    """)

    configurador = ConfiguradorInterativo(FONT_PATH)

    if 'pontos_clicados' not in st.session_state:
        st.session_state.pontos_clicados = []

    if st.session_state.pontos_clicados:
        preview = configurador.desenhar_pontos_marcados(
            tmp_path, st.session_state.pontos_clicados)
        st.image(preview,
                 caption=f"Pontos marcados: {len(st.session_state.pontos_clicados)}/{total_quadrados}",
                 width='stretch')
    else:
        st.image(tmp_path, caption="Seu molde", width='stretch')

    with st.form("adicionar_ponto"):
        st.write(f"**Ponto {len(st.session_state.pontos_clicados) + 1}/{total_quadrados}**")
        col1, col2 = st.columns(2)
        with col1:
            x = st.number_input("Coordenada X:", min_value=0, value=0, step=1)
        with col2:
            y = st.number_input("Coordenada Y:", min_value=0, value=0, step=1)

        if st.form_submit_button("➕ Adicionar Ponto"):
            if len(st.session_state.pontos_clicados) < total_quadrados:
                st.session_state.pontos_clicados.append((x, y))
                st.rerun()

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🗑️ Limpar Tudo") and st.session_state.pontos_clicados:
            st.session_state.pontos_clicados = []
            st.rerun()
    with col2:
        if st.button("⬅️ Remover Último") and st.session_state.pontos_clicados:
            st.session_state.pontos_clicados.pop()
            st.rerun()
    with col3:
        pontos_validos = len(st.session_state.pontos_clicados) == total_quadrados
        concluir = st.button("✅ Concluir", disabled=not pontos_validos)

    if concluir and pontos_validos:
        img_temp = Image.open(tmp_path)
        config = configurador._criar_configuracao_dos_pontos(
            st.session_state.pontos_clicados, img_temp.width, img_temp.height)
        st.session_state.configuracao_molde = config
        st.session_state.pontos_clicados = []
        st.success("✅ Configuração salva! Agora você pode gerar as cartelas.")

    if 'configuracao_molde' not in st.session_state and not pontos_validos:
        st.warning(f"⚠️ Complete os {total_quadrados} pontos antes de gerar cartelas")
        st.stop()


def _render_modo_automatico(tmp_path, total_quadrados, molde_gen):
    st.info("💡 O sistema vai detectar automaticamente os quadrados brancos/claros do molde")

    with st.expander("🔧 Ajustar Sensibilidade (Avançado)"):
        col_a, col_b = st.columns(2)
        with col_a:
            min_area = st.number_input("Área mínima (px²):", 100, 20000, 3000,
                                       help="Tamanho mínimo dos quadrados a detectar")
        with col_b:
            max_area = st.number_input("Área máxima (px²):", 5000, 100000, 20000,
                                       help="Tamanho máximo dos quadrados a detectar")

    if st.button("🔍 Detectar Quadrados Automaticamente"):
        try:
            preview, config = molde_gen.visualizar_deteccao(
                tmp_path, min_area, max_area, esperado=total_quadrados)

            if preview is not None and config is not None:
                st.session_state.configuracao_molde = config
                st.image(preview,
                         caption="✅ Quadrados detectados (pontos verdes = centros)",
                         width='stretch')
                st.success(f"✅ Detectados {len(config['celulas'])} quadrados! Configuração salva.")
            else:
                st.error(f"❌ Não foi possível detectar {total_quadrados} quadrados.")
                st.info("""
                **Dicas para melhorar a detecção:**
                - Ajuste "Área mínima" para 3.000-5.000 px²
                - Ajuste "Área máxima" para 15.000-20.000 px²
                - Certifique-se de que os quadrados têm bordas bem definidas
                - Se o centro for FREE (sem quadrado), isso é normal - o sistema detectará 24 quadrados
                - Ou use "👆 Clique Interativo" ou "📐 Grade Manual" como alternativa

                Verifique o terminal/console para ver quantos quadrados foram detectados.
                """)
        except Exception as e:
            st.error(f"Erro na detecção: {str(e)}")
            st.info("💡 Dica: Instale o OpenCV com: pip install opencv-python numpy")


def render_molde_personalizado():
    st.header("🎨 Gerar Cartelas com Molde Personalizado")
    st.markdown("""
    **Instruções:**
    1. Faça upload de um molde de cartela de bingo (PNG, JPG ou PDF)
    2. Ajuste as configurações da grade (tamanho da fonte, posições)
    3. Gere as cartelas preenchidas automaticamente
    """)

    uploaded_file = st.file_uploader(
        "Escolha uma imagem do molde", type=["png", "jpg", "jpeg", "pdf"])

    if uploaded_file is None:
        return

    # Persiste o arquivo temporário no session_state para sobreviver a re-runs.
    # Cria um novo arquivo apenas quando o upload muda (file_id é único por upload).
    file_id = uploaded_file.file_id
    if st.session_state.get("_molde_file_id") != file_id:
        old_path = st.session_state.get("_molde_tmp_path")
        if old_path and os.path.exists(old_path):
            try:
                os.unlink(old_path)
            except OSError:
                pass
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            st.session_state["_molde_tmp_path"] = tmp_file.name
        st.session_state["_molde_file_id"] = file_id

    tmp_path = st.session_state["_molde_tmp_path"]

    st.image(uploaded_file, caption="Molde carregado", width='stretch')

    molde_gen = MoldePersonalizado(FONT_PATH)

    st.subheader("🔍 Definição das Posições")

    col_tipo1, _ = st.columns(2)
    with col_tipo1:
        tipo_bingo = st.radio(
            "Quantos quadrados tem o seu molde?",
            ["24 quadrados (centro FREE)", "25 quadrados (todos preenchidos)"],
            help="Escolha se o centro é FREE (vazio) ou também tem número"
        )

    total_quadrados = 24 if "24" in tipo_bingo else 25
    st.session_state.total_quadrados = total_quadrados

    modo_deteccao = st.radio(
        "Como deseja definir onde os números serão colocados?",
        ["👆 Clique Interativo (Recomendado)", "🤖 Detecção Automática", "📐 Grade Manual"],
        help=f"Escolha como definir as posições dos {total_quadrados} números"
    )

    if modo_deteccao == "👆 Clique Interativo (Recomendado)":
        _render_modo_interativo(tmp_path, total_quadrados, molde_gen)
    elif modo_deteccao == "🤖 Detecção Automática":
        _render_modo_automatico(tmp_path, total_quadrados, molde_gen)
    else:
        st.info("📐 O sistema criará uma grade uniforme de 5x5 sobre o molde")

    st.subheader("⚙️ Configurações")
    col1, col2 = st.columns(2)
    with col1:
        tamanho_fonte = st.slider("Tamanho da fonte:", 40, 120, 60)
    with col2:
        qtd_cartelas = st.number_input("Quantidade de cartelas:", 1, 50, 1)

    if "configuracao_molde" not in st.session_state:
        if modo_deteccao == "📐 Grade Manual":
            img_temp = Image.open(tmp_path)
            st.session_state.configuracao_molde = molde_gen.criar_configuracao_padrao(
                img_temp.width, img_temp.height)
        else:
            st.warning("⚠️ Configure as posições primeiro antes de gerar cartelas")
            st.stop()

    if st.button("👁️ Visualizar Grade"):
        try:
            preview = molde_gen.visualizar_grade(
                tmp_path, st.session_state.configuracao_molde)
            st.image(preview,
                     caption="Preview da grade (pontos vermelhos = centros dos números)",
                     width='stretch')
            st.success("✅ Grade configurada! Você pode ajustar as posições editando o JSON abaixo se necessário.")
        except Exception as e:
            st.error(f"Erro ao visualizar: {str(e)}")

    with st.expander("🔧 Editar Configuração (Avançado)"):
        config_json = st.text_area(
            "Configuração JSON (edite as coordenadas se necessário):",
            value=json.dumps(st.session_state.configuracao_molde, indent=2),
            height=300
        )
        if st.button("💾 Salvar Configuração Editada"):
            try:
                st.session_state.configuracao_molde = json.loads(config_json)
                st.success("✅ Configuração atualizada!")
            except Exception as e:
                st.error(f"Erro ao salvar: {str(e)}")

    if st.button("🎲 Gerar Cartelas"):
        try:
            generator = BingoGenerator()
            tem_free = (total_quadrados == 24)

            for i in range(qtd_cartelas):
                card = generator.gerar_cartela(tem_free=tem_free)
                img_buffer, json_data = molde_gen.gerar_cartela(
                    tmp_path, card, st.session_state.configuracao_molde,
                    numero_cartela=i + 1, tamanho_fonte=tamanho_fonte)

                st.image(img_buffer, caption=f"Cartela {i+1}", width='stretch')

                col_a, col_b = st.columns(2)
                with col_a:
                    st.download_button(
                        label=f"⬇️ Baixar PNG {i+1}",
                        data=img_buffer.getvalue(),
                        file_name=f"cartela_{i+1}.png",
                        mime="image/png",
                        key=f"png_{i}"
                    )
                with col_b:
                    st.download_button(
                        label=f"⬇️ Baixar JSON {i+1}",
                        data=json_data,
                        file_name=f"cartela_{i+1}_dados.json",
                        mime="application/json",
                        key=f"json_{i}"
                    )
                st.divider()

            st.success(f"✅ {qtd_cartelas} cartela(s) gerada(s) com sucesso!")
        except Exception as e:
            st.error(f"Erro ao gerar cartelas: {str(e)}")


# ---------------------------------------------------------------------------
# Aba 3: Lista de prêmios
# ---------------------------------------------------------------------------

def render_lista_premios():
    st.header("🏆 Lista de Prêmios")
    st.markdown("""
    Crie a lista de prêmios do seu bingo no formato de tabela!
    O PDF gerado organiza 6 listas por página A4 (2 colunas × 3 linhas).
    """)

    st.subheader("➕ Adicionar Prêmio")

    with st.form("adicionar_premio", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            descricao_premio = st.text_input(
                "Descrição do Prêmio:",
                placeholder="Ex: Cesta Básica, R$ 100,00, Panela...",
                help="Digite o nome ou descrição do prêmio"
            )
        with col2:
            tipo_premio = st.selectbox(
                "Tipo:",
                options=[tipo.value for tipo in TipoPremio],
                help="Selecione o tipo de premiação"
            )

        if st.form_submit_button("➕ Adicionar Prêmio"):
            if descricao_premio:
                st.session_state.premio_manager.adicionar_premio(descricao_premio, tipo_premio)
                st.success(f"✅ Prêmio '{descricao_premio}' adicionado!")
                st.rerun()
            else:
                st.error("❌ Por favor, insira uma descrição para o prêmio")

    st.subheader(
        f"📋 Prêmios Cadastrados ({st.session_state.premio_manager.total_premios()})")

    if st.session_state.premio_manager.total_premios() == 0:
        st.info("👆 Adicione prêmios usando o formulário acima")
        return

    premios = st.session_state.premio_manager.obter_premios()
    for idx, premio in enumerate(premios):
        col1, col2, col3 = st.columns([1, 4, 1])
        with col1:
            st.markdown(f"**#{premio.ordem}**")
        with col2:
            st.markdown(f"**{premio.tipo}:** {premio.descricao}")
        with col3:
            if st.button("🗑️", key=f"remover_{idx}"):
                st.session_state.premio_manager.remover_premio(idx)
                st.rerun()

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Limpar Todos", type="secondary"):
            st.session_state.premio_manager.limpar_premios()
            st.rerun()

    st.subheader("📄 Configurar e Gerar PDF")
    st.markdown("**Informações do Evento:**")

    col1, col2 = st.columns(2)
    with col1:
        titulo_evento = st.text_input("Título do Evento:", value="Bingo Entre Amigos",
                                      help="Nome do seu evento de bingo")
        data_evento = st.text_input("Data:", placeholder="Ex: 06 / 12",
                                    help="Data do evento")
        hora_evento = st.text_input("Hora:", placeholder="Ex: 17:30h",
                                    help="Horário do evento")
    with col2:
        local_evento = st.text_input("Local:", placeholder="Ex: Casa da Deuza",
                                     help="Local do evento")
        valor_cartela = st.text_input("Valor:", placeholder="Ex: R$ 20,00",
                                      help="Valor da cartela")
        copias = st.number_input("Cópias por página:", min_value=1, max_value=6, value=6,
                                 help="Quantas listas iguais por página (máximo 6)")

    st.info(f"""
    📊 **Resumo:**
    - Total de prêmios: {st.session_state.premio_manager.total_premios()}
    - Listas por página: {copias}
    - Layout: 2 colunas × 3 linhas (até 6 listas por página A4)
    """)

    if st.button("🎨 Gerar PDF com Prêmios", type="primary"):
        try:
            card_generator = PremioCardGenerator(FONT_PATH)
            premios_lista = st.session_state.premio_manager.obter_premios()
            evento = EventoInfo(
                titulo=titulo_evento, data=data_evento, hora=hora_evento,
                local=local_evento, valor=valor_cartela,
            )

            with st.spinner("Gerando PDF..."):
                pdf_buffer = card_generator.gerar_pdf_premios(premios_lista, evento, copias_por_lista=copias)
                imagens = card_generator.gerar_imagens_premios(premios_lista, evento, copias_por_lista=copias)

            st.success("✅ PDF gerado com sucesso!")

            st.subheader("👁️ Preview da Página")
            for i, img in enumerate(imagens):
                st.image(img, caption=f"Página {i+1}", use_container_width=True)
                st.divider()

            st.download_button(
                label="⬇️ Baixar PDF dos Prêmios",
                data=pdf_buffer.getvalue(),
                file_name="premios_bingo.pdf",
                mime="application/pdf",
                type="primary"
            )
        except FileNotFoundError as e:
            st.error(f"❌ Erro: {str(e)}")
        except Exception as e:
            st.error(f"❌ Erro ao gerar PDF: {str(e)}")
            st.exception(e)


# ---------------------------------------------------------------------------
# Aba 4: Sorteio
# ---------------------------------------------------------------------------

def render_sorteio():
    st.header("🎯 Sorteio de Números")

    numero_sorteado = st.text_input("Insira o número sorteado:")

    if st.button("Adicionar número sorteado"):
        try:
            num = int(numero_sorteado)
            if num < 1 or num > 75:
                st.error("Número inválido! Insira um número entre 1 e 75.")
            elif st.session_state.draw.numero_ja_sorteado(num):
                st.warning("Número já foi sorteado!")
            else:
                st.session_state.draw.adicionar_numero(num)
                st.success(f"✅ Número {num} adicionado com sucesso!")
        except ValueError:
            st.error("Por favor, insira um número válido.")

    if st.button("Reiniciar sorteio"):
        st.session_state.draw.reiniciar()
        st.info("🔄 Sorteio reiniciado!")

    if st.session_state.draw.sorteados:
        st.write("### Números já sorteados:")

        numeros_por_linha = 10
        sorteados = sorted(st.session_state.draw.sorteados)
        linhas = [sorteados[i:i + numeros_por_linha]
                  for i in range(0, len(sorteados), numeros_por_linha)]

        for linha in linhas:
            st.markdown(
                "<p style='font-size:24px; font-weight:bold; text-align:center;'>" +
                " ".join(map(str, linha)) + "</p>",
                unsafe_allow_html=True
            )


# ---------------------------------------------------------------------------
# Roteamento de abas
# ---------------------------------------------------------------------------

if aba == "Gerar Cartelas":
    render_gerar_cartelas()
elif aba == "Molde Personalizado":
    render_molde_personalizado()
elif aba == "Lista de Prêmios":
    render_lista_premios()
elif aba == "Sorteio":
    render_sorteio()
