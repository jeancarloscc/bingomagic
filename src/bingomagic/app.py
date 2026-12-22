import streamlit as st
import os
import io
import json
from dataclasses import asdict

from PIL import Image
from bingomagic.adapters.configurador_interativo import ConfiguradorInterativo
from bingomagic.core.bingo_generator import BingoGenerator, BingoCard
from bingomagic.core.bingo_draw import BingoDraw, faltantes_por_tipo, ler_numeros
from bingomagic.core.premio_manager import PremioManager, TipoPremio
from bingomagic.adapters.image_generator import ImageGenerator
from bingomagic.adapters.molde_personalizado import MoldePersonalizado
from bingomagic.adapters.premio_card_generator import PremioCardGenerator, EventoInfo

# --- Configuração inicial ---
st.set_page_config(page_title="Bingo App", layout="centered")
st.title("🎲 Bingo App — Clean Architecture")

# --- Inicialização de estados ---
if "premio_manager" not in st.session_state:
    st.session_state.premio_manager = PremioManager()

# --- Definição de abas ---
aba = st.sidebar.radio(
    "Escolha:", ["Gerar Cartelas", "Cartelas Vendidas", "Molde Personalizado",
                 "Lista de Prêmios", "Sorteio"])

# --- Caminhos ---
BASE_DIR = os.path.dirname(__file__)
FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "BebasNeue-Regular.ttf")
REGISTRO_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "cartelas.json"))
SORTEIO_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "sorteio.json"))

# Verifica se os arquivos essenciais existem
if not os.path.exists(FONT_PATH):
    st.error(f"❌ Fonte não encontrada: {FONT_PATH}")
    st.stop()


def _ler_json(caminho: str):
    """Lê um arquivo de dados do evento; None se ele ainda não existe."""
    if not os.path.exists(caminho):
        return None
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        # Stop instead of continuing, so a later save never overwrites the damaged file.
        st.error(f"❌ Não foi possível ler {caminho}: {e}")
        st.stop()


def carregar_registro() -> tuple[dict[int, BingoCard], set[int]]:
    """Lê o registro: ({número: cartela} de todas as geradas, números das vendidas)."""
    dados = _ler_json(REGISTRO_PATH)
    if dados is None:
        return {}, set()
    cartelas = {int(numero): BingoCard(**c) for numero, c in dados["cartelas"].items()}
    return cartelas, set(dados["vendidas"])


def salvar_registro(cartelas: dict[int, BingoCard], vendidas: set[int]) -> None:
    dados = {
        "cartelas": {numero: asdict(c) for numero, c in cartelas.items()},
        "vendidas": sorted(vendidas),
    }
    with open(REGISTRO_PATH, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=1)


def carregar_sorteados() -> list[int]:
    """Números já sorteados, na ordem, gravados para sobreviver a recarregar a página."""
    return _ler_json(SORTEIO_PATH) or []


def salvar_sorteados(sorteados: list[int]) -> None:
    with open(SORTEIO_PATH, "w", encoding="utf-8") as f:
        json.dump(sorteados, f)


# ---------------------------------------------------------------------------
# Aba 1: Gerar cartelas
# ---------------------------------------------------------------------------

def render_gerar_cartelas():
    st.header("🧾 Gerar Cartelas de Bingo")
    st.markdown("Gere cartelas de bingo simples, prontas para imprimir.")

    qtd = st.number_input("Quantidade de cartelas:", 1, 50, 5,
                          help="Escolha quantas cartelas deseja gerar")
    tamanho_fonte = st.slider("Tamanho da fonte:", 40, 120, 80,
                              help="Ajuste o tamanho dos números")

    registro, vendidas = carregar_registro()
    col_info, col_limpar = st.columns([3, 1])
    with col_info:
        info_registro = st.empty()  # filled at the end, after a possible generation
    with col_limpar:
        with st.popover("🗑️ Limpar registro", disabled=not registro):
            st.write("Apagar o registro de todas as cartelas (geradas e vendidas)? "
                     "Faça isso só ao começar um evento novo.")
            if st.button("Sim, apagar registro", type="primary"):
                os.remove(REGISTRO_PATH)
                st.rerun()

    if st.button("🎲 Gerar Cartelas"):
        generator = BingoGenerator()
        image_gen = ImageGenerator(FONT_PATH)
        proximo = max(registro, default=0) + 1
        novas = {proximo + i: generator.gerar_cartela() for i in range(qtd)}
        registro.update(novas)
        salvar_registro(registro, vendidas)
        st.success(f"✅ Cartelas Nº {proximo:04} a {proximo + qtd - 1:04} geradas e registradas.")

        imagens = [
            image_gen.gerar_imagem(card, numero_cartela=numero, tamanho_fonte=tamanho_fonte)
            for numero, card in novas.items()
        ]

        st.download_button(
            label=f"⬇️ Baixar todas as {qtd} cartelas (PDF, 4 por folha A4)",
            data=image_gen.gerar_pdf(imagens).getvalue(),
            file_name=f"cartelas_{proximo:04}_a_{proximo + qtd - 1:04}.pdf",
            mime="application/pdf",
            type="primary",
            on_click="ignore",
        )

        for i, (numero, img) in enumerate(zip(novas, imagens)):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.image(img, caption=f"Cartela Nº {numero:04}", width='stretch')
            with col2:
                st.download_button(
                    label="⬇️ Download PNG",
                    data=img.getvalue(),
                    file_name=f"cartela_{numero:04}.png",
                    mime="image/png",
                    key=f"download_padrao_{i}",
                    on_click="ignore"
                )

    info_registro.caption(f"📒 {len(registro)} cartela(s) gerada(s), {len(vendidas)} vendida(s). "
                          "Cada geração continua a numeração.")


# ---------------------------------------------------------------------------
# Aba: Cartelas vendidas
# ---------------------------------------------------------------------------

def render_cartelas_vendidas():
    st.header("🎟️ Cartelas Vendidas")
    st.markdown("Cadastre os números das cartelas que foram pagas. "
                "**Só elas são conferidas no sorteio.**")

    cartelas, vendidas = carregar_registro()
    if not cartelas:
        st.info("Nenhuma cartela gerada ainda. Gere as cartelas na aba 'Gerar Cartelas'.")
        return

    with st.form("cadastrar_vendidas", clear_on_submit=True):
        texto = st.text_input("Nº das cartelas:", placeholder="Ex.: 1-20, 25, 30",
                              help="Separe por vírgula. Use hífen para intervalos.")
        col1, col2 = st.columns(2)
        with col1:
            cadastrar = st.form_submit_button("✅ Cadastrar como vendidas", type="primary")
        with col2:
            remover = st.form_submit_button("↩️ Remover das vendidas")

    if cadastrar or remover:
        try:
            numeros = ler_numeros(texto)
        except ValueError:
            st.error("Formato inválido. Use números separados por vírgula, ex.: 1-20, 25, 30")
            numeros = set()
        inexistentes = numeros - cartelas.keys()
        if inexistentes:
            st.error("Estas cartelas não foram geradas: "
                     + ", ".join(f"{n:04}" for n in sorted(inexistentes)))
        elif numeros:
            if cadastrar:
                vendidas |= numeros
                st.success(f"✅ {len(numeros)} cartela(s) cadastrada(s) como vendida(s).")
            else:
                vendidas -= numeros
                st.success(f"↩️ {len(numeros)} cartela(s) removida(s) das vendidas.")
            salvar_registro(cartelas, vendidas)

    st.metric("Cartelas em jogo", f"{len(vendidas)} de {len(cartelas)}")
    if vendidas:
        st.write("**Vendidas:** " + ", ".join(f"{n:04}" for n in sorted(vendidas)))


# ---------------------------------------------------------------------------
# Aba 2: Molde personalizado — submodos de detecção de posição
# ---------------------------------------------------------------------------

def _render_modo_interativo(molde_bytes, total_quadrados):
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
            molde_bytes, st.session_state.pontos_clicados)
        st.image(preview,
                 caption=f"Pontos marcados: {len(st.session_state.pontos_clicados)}/{total_quadrados}",
                 width='stretch')
    else:
        st.image(molde_bytes, caption="Seu molde", width='stretch')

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
        config = configurador._criar_configuracao_dos_pontos(st.session_state.pontos_clicados)
        st.session_state.configuracao_molde = config
        st.session_state.pontos_clicados = []
        st.success("✅ Configuração salva! Agora você pode gerar as cartelas.")

    if 'configuracao_molde' not in st.session_state and not pontos_validos:
        st.warning(f"⚠️ Complete os {total_quadrados} pontos antes de gerar cartelas")
        st.stop()


def _render_modo_automatico(molde_bytes, total_quadrados, molde_gen):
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
                molde_bytes, min_area, max_area, esperado=total_quadrados)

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


def render_molde_personalizado():
    st.header("🎨 Gerar Cartelas com Molde Personalizado")
    st.markdown("""
    **Instruções:**
    1. Faça upload de um molde de cartela de bingo (PNG ou JPG)
    2. Ajuste as configurações da grade (tamanho da fonte, posições)
    3. Gere as cartelas preenchidas automaticamente
    """)

    uploaded_file = st.file_uploader(
        "Escolha uma imagem do molde", type=["png", "jpg", "jpeg"])

    if uploaded_file is None:
        return

    molde_bytes = uploaded_file.getvalue()
    file_id = uploaded_file.file_id
    if st.session_state.get("_molde_file_id") != file_id:
        st.session_state["_molde_file_id"] = file_id
        st.session_state.pop("pontos_clicados", None)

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

    modo_deteccao = st.radio(
        "Como deseja definir onde os números serão colocados?",
        ["👆 Clique Interativo (Recomendado)", "🤖 Detecção Automática", "📐 Grade Manual"],
        help=f"Escolha como definir as posições dos {total_quadrados} números"
    )

    # Coordinates belong to one mold/type/mode; any change invalidates them.
    chave_config = (file_id, total_quadrados, modo_deteccao)
    if st.session_state.get("_chave_config") != chave_config:
        st.session_state.pop("configuracao_molde", None)
        st.session_state["_chave_config"] = chave_config

    if modo_deteccao == "👆 Clique Interativo (Recomendado)":
        _render_modo_interativo(molde_bytes, total_quadrados)
    elif modo_deteccao == "🤖 Detecção Automática":
        _render_modo_automatico(molde_bytes, total_quadrados, molde_gen)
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
            img_temp = Image.open(io.BytesIO(molde_bytes))
            st.session_state.configuracao_molde = molde_gen.criar_configuracao_padrao(
                img_temp.width, img_temp.height)
        else:
            st.warning("⚠️ Configure as posições primeiro antes de gerar cartelas")
            st.stop()

    if st.button("👁️ Visualizar Grade"):
        try:
            preview = molde_gen.visualizar_grade(
                molde_bytes, st.session_state.configuracao_molde)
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
                    molde_bytes, card, st.session_state.configuracao_molde,
                    numero_cartela=i + 1, tamanho_fonte=tamanho_fonte)

                st.image(img_buffer, caption=f"Cartela {i+1}", width='stretch')

                col_a, col_b = st.columns(2)
                with col_a:
                    st.download_button(
                        label=f"⬇️ Baixar PNG {i+1}",
                        data=img_buffer.getvalue(),
                        file_name=f"cartela_{i+1}.png",
                        mime="image/png",
                        key=f"png_{i}",
                        on_click="ignore"
                    )
                with col_b:
                    st.download_button(
                        label=f"⬇️ Baixar JSON {i+1}",
                        data=json_data,
                        file_name=f"cartela_{i+1}_dados.json",
                        mime="application/json",
                        on_click="ignore",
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
                pdf_buffer, preview = card_generator.gerar_premios(
                    premios_lista, evento, copias_por_lista=copias)

            st.success("✅ PDF gerado com sucesso!")

            st.subheader("👁️ Preview da Página")
            st.image(preview, caption="Página 1", width='stretch')
            st.divider()

            st.download_button(
                label="⬇️ Baixar PDF dos Prêmios",
                data=pdf_buffer.getvalue(),
                file_name="premios_bingo.pdf",
                mime="application/pdf",
                type="primary",
                on_click="ignore",
            )
        except FileNotFoundError as e:
            st.error(f"❌ Erro: {str(e)}")
        except Exception as e:
            st.error(f"❌ Erro ao gerar PDF: {str(e)}")
            st.exception(e)


# ---------------------------------------------------------------------------
# Aba 4: Sorteio
# ---------------------------------------------------------------------------

CORES_LETRA = {"B": "#1565c0", "I": "#c62828", "N": "#2e7d32", "G": "#e65100", "O": "#6a1b9a"}


def _letra(num: int) -> str:
    return "BINGO"[(num - 1) // 15]


def _render_controles_sorteio(draw: BingoDraw):
    st.sidebar.divider()
    st.sidebar.subheader("🎱 Controle do sorteio")

    with st.sidebar.form("adicionar_numero", clear_on_submit=True):
        entrada = st.text_input("Número que saiu do globo:")
        adicionar = st.form_submit_button("➕ Adicionar", type="primary")

    if adicionar:
        try:
            num = int(entrada)
            if not 1 <= num <= 75:
                st.sidebar.error("Número inválido! Insira um número entre 1 e 75.")
            elif draw.numero_ja_sorteado(num):
                st.sidebar.warning(f"O número {num} já foi sorteado!")
            else:
                draw.adicionar_numero(num)
                salvar_sorteados(draw.sorteados)
        except ValueError:
            st.sidebar.error("Por favor, insira um número válido.")

    if st.sidebar.button("↩️ Desfazer último", disabled=not draw.sorteados):
        removido = draw.desfazer_ultimo()
        salvar_sorteados(draw.sorteados)
        st.sidebar.info(f"Número {removido} removido.")

    with st.sidebar.popover("🔄 Reiniciar sorteio", disabled=not draw.sorteados):
        st.write("Apagar todos os números sorteados?")
        if st.button("Sim, apagar tudo", type="primary"):
            draw.reiniciar()
            salvar_sorteados(draw.sorteados)
            st.rerun()


def _html_bola(sorteados: list[int]) -> str:
    if sorteados:
        atual = sorteados[-1]
        cor, letra, numero = CORES_LETRA[_letra(atual)], _letra(atual), atual
    else:
        cor, letra, numero = "#9e9e9e", "", "—"
    return f"""
    <div style="display:flex; flex-direction:column; align-items:center; gap:1vw;">
      <div style="width:min(24vw, 420px); aspect-ratio:1; border-radius:50%; background:{cor};
                  display:flex; flex-direction:column; align-items:center; justify-content:center;
                  color:white; box-shadow:0 0.6vw 1.5vw rgba(0,0,0,.35);">
        <div style="font-size:min(4vw, 70px); font-weight:700; line-height:1;">{letra}</div>
        <div style="font-size:min(11vw, 190px); font-weight:800; line-height:1;">{numero}</div>
      </div>
      <div style="font-size:min(2.2vw, 38px); font-weight:700;">{len(sorteados)} de 75</div>
    </div>
    """


def _html_painel(sorteados: list[int]) -> str:
    marcados = set(sorteados)
    celulas = []
    for i, letra in enumerate("BINGO"):
        cor = CORES_LETRA[letra]
        celulas.append(f'<div style="background:{cor}; color:white; font-weight:800; '
                       f'border-radius:0.4vw; display:flex; align-items:center; '
                       f'justify-content:center;">{letra}</div>')
        for num in range(i * 15 + 1, i * 15 + 16):
            if num in marcados:
                estilo = f"background:{cor}; color:white; font-weight:800;"
            else:
                estilo = "background:#f2f2f2; color:#9e9e9e;"
            celulas.append(f'<div style="{estilo} border-radius:0.4vw; display:flex; '
                           f'align-items:center; justify-content:center; '
                           f'aspect-ratio:1;">{num}</div>')
    return (
        '<div style="display:grid; grid-template-columns:repeat(16, 1fr); gap:0.35vw; '
        f'font-size:min(1.9vw, 34px);">{"".join(celulas)}</div>'
    )


def _html_ganhadores(ganhadores: dict[str, list[int]]) -> str:
    linhas = "".join(
        f'<div style="font-size:min(2.4vw, 40px); font-weight:700;">{tipo}: '
        f'{" · ".join(f"Nº {n:04}" for n in numeros)}</div>'
        for tipo, numeros in ganhadores.items() if numeros
    )
    return (
        '<div style="background:#ffd600; color:#000; border-radius:1vw; padding:1vw 2vw; '
        'margin-bottom:1.5vw; text-align:center;">'
        f'<div style="font-size:min(4.5vw, 72px); font-weight:900;">🎉 BINGO!</div>{linhas}</div>'
    )


def _conferir_cartelas(sorteados: list[int]) -> tuple[dict[str, list[int]], list[tuple[int, str, list[int]]], int]:
    """Confere só as vendidas: (ganhadores por tipo, próximos (nº, tipo, faltam), total em jogo)."""
    ganhadores: dict[str, list[int]] = {"Cartela cheia": [], "Quina": [], "Coluna/diagonal": []}
    proximos = []
    cartelas, vendidas = carregar_registro()
    for numero in sorted(vendidas):
        card = cartelas[numero]
        for tipo, faltam in faltantes_por_tipo(card, sorteados).items():
            if not faltam:
                ganhadores[tipo].append(numero)
            elif len(faltam) <= 2:
                proximos.append((numero, tipo, faltam))
    proximos.sort(key=lambda p: (len(p[2]), p[0]))
    return ganhadores, proximos, len(vendidas)


def _render_proximos(proximos: list[tuple[int, str, list[int]]], em_jogo: int) -> None:
    st.sidebar.divider()
    st.sidebar.subheader("🎯 Próximos de bater")
    if not em_jogo:
        st.sidebar.warning("Nenhuma cartela vendida cadastrada. "
                           "Cadastre na aba 'Cartelas Vendidas'.")
        return
    st.sidebar.caption(f"🎟️ {em_jogo} cartela(s) em jogo")
    if not proximos:
        st.sidebar.caption("Nenhuma cartela a 1 ou 2 números de ganhar.")
    for numero, tipo, faltam in proximos:
        rotulo = "falta" if len(faltam) == 1 else "faltam"
        st.sidebar.markdown(f"**Nº {numero:04}** · {tipo} · {rotulo} "
                            f"{', '.join(f'{_letra(n)} {n}' for n in faltam)}")


def _render_controle_conferencia() -> None:
    st.sidebar.divider()
    st.sidebar.subheader("🔎 Conferir cartela")
    with st.sidebar.form("conferir_cartela", clear_on_submit=True):
        entrada = st.text_input("Nº da cartela:", placeholder="Ex.: 12")
        conferir = st.form_submit_button("Mostrar no telão")

    if conferir:
        try:
            st.session_state.conferir_numero = int(entrada)
        except ValueError:
            st.sidebar.error("Digite só o número da cartela, ex.: 12")

    if "conferir_numero" in st.session_state and st.sidebar.button("✖️ Fechar conferência"):
        del st.session_state.conferir_numero


def _html_cartela_conferida(numero: int, card: BingoCard, sorteados: list[int],
                            vendida: bool) -> str:
    marcados = set(sorteados)
    celulas = [
        f'<div style="background:{CORES_LETRA[letra]}; color:white; font-weight:800; '
        f'border-radius:0.4vw; text-align:center;">{letra}</div>'
        for letra in "BINGO"
    ]
    for linha in card.grade():
        for coluna, n in enumerate(linha):
            if n is None or n in marcados:
                cor = CORES_LETRA["BINGO"[coluna]]
                estilo = f"background:{cor}; color:white; font-weight:800;"
            else:
                estilo = "background:#f2f2f2; color:#9e9e9e;"
            texto = "FREE" if n is None else n
            celulas.append(f'<div style="{estilo} border-radius:0.4vw; text-align:center; '
                           f'padding:0.6vw 0;">{texto}</div>')

    resultado = []
    for tipo, faltam in faltantes_por_tipo(card, sorteados).items():
        if not faltam:
            resultado.append(f"✅ <b>{tipo}</b>: completou")
        else:
            resultado.append(f"{tipo}: faltam {len(faltam)} "
                             f"({', '.join(f'{_letra(n)} {n}' for n in faltam[:5])}"
                             f"{'…' if len(faltam) > 5 else ''})")

    aviso = "" if vendida else (
        '<div style="background:#c62828; color:white; font-weight:800; border-radius:0.6vw; '
        'padding:0.6vw; margin-bottom:0.8vw;">⚠️ ESTA CARTELA NÃO FOI VENDIDA</div>')
    return (
        '<div style="border:0.3vw solid #333; border-radius:1vw; padding:1vw 2vw; '
        'margin-bottom:1.5vw; text-align:center;">'
        f'{aviso}<div style="font-size:min(3vw, 50px); font-weight:900;">Cartela Nº {numero:04}</div>'
        '<div style="display:flex; gap:2vw; align-items:center; justify-content:center;">'
        '<div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:0.35vw; '
        f'width:min(32vw, 520px); font-size:min(2.2vw, 38px);">{"".join(celulas)}</div>'
        '<div style="text-align:left; font-size:min(1.8vw, 30px); line-height:1.6;">'
        f'{"<br>".join(resultado)}</div></div></div>'
    )


def _render_cartela_conferida(sorteados: list[int]) -> None:
    numero = st.session_state.get("conferir_numero")
    if numero is None:
        return
    cartelas, vendidas = carregar_registro()
    if numero not in cartelas:
        st.sidebar.error(f"A cartela Nº {numero:04} não foi gerada.")
        del st.session_state.conferir_numero
        return
    st.markdown(_html_cartela_conferida(numero, cartelas[numero], sorteados, numero in vendidas),
                unsafe_allow_html=True)


def render_sorteio():
    st.set_page_config(layout="wide")
    draw = BingoDraw()
    draw.sorteados = carregar_sorteados()
    _render_controles_sorteio(draw)
    _render_controle_conferencia()

    sorteados = draw.sorteados
    ganhadores, proximos, em_jogo = _conferir_cartelas(sorteados)
    _render_proximos(proximos, em_jogo)
    if any(ganhadores.values()):
        st.markdown(_html_ganhadores(ganhadores), unsafe_allow_html=True)
    _render_cartela_conferida(sorteados)

    col_bola, col_painel = st.columns([1, 2.6], vertical_alignment="center")
    with col_bola:
        st.markdown(_html_bola(sorteados), unsafe_allow_html=True)
    with col_painel:
        st.markdown(_html_painel(sorteados), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Roteamento de abas
# ---------------------------------------------------------------------------

if aba == "Gerar Cartelas":
    render_gerar_cartelas()
elif aba == "Cartelas Vendidas":
    render_cartelas_vendidas()
elif aba == "Molde Personalizado":
    render_molde_personalizado()
elif aba == "Lista de Prêmios":
    render_lista_premios()
elif aba == "Sorteio":
    render_sorteio()
