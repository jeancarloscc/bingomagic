import streamlit as st
import os
import io
import json
from collections.abc import Callable
from dataclasses import asdict

from PIL import Image
from bingomagic.core.bingo_generator import BingoGenerator, BingoCard
from bingomagic.core.bingo_draw import BingoDraw, faltantes_por_tipo, ler_numeros
from bingomagic.core.premio_manager import PremioManager, TipoPremio
from bingomagic.adapters.image_generator import ImageGenerator
from bingomagic.adapters.molde_personalizado import MoldePersonalizado
from bingomagic.adapters.premio_card_generator import PremioCardGenerator, EventoInfo

# --- Configuração inicial ---
# Set once per run: switching from centered to wide midway makes the draw screen jump.
st.set_page_config(page_title="BingoMagic",
                   layout="wide" if st.session_state.get("aba") == "Sorteio" else "centered")
st.title("🎲 BingoMagic")

# --- Definição de abas ---
aba = st.sidebar.radio(
    "Escolha:", ["Gerar Cartelas", "Cartelas Vendidas", "Molde Personalizado",
                 "Lista de Prêmios", "Sorteio"], key="aba")

# --- Caminhos ---
BASE_DIR = os.path.dirname(__file__)
FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "BebasNeue-Regular.ttf")
REGISTRO_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "cartelas.json"))
SORTEIO_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "sorteio.json"))
ENCERRADOS_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "encerrados.json"))
CONFERENCIA_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "conferencia.json"))
PREMIOS_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "premios.json"))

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


def _salvar_json(caminho: str, dados) -> None:
    # Write to a temporary file and swap, so a crash or power loss never leaves a half-written file.
    temporario = f"{caminho}.tmp"
    with open(temporario, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temporario, caminho)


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
    _salvar_json(REGISTRO_PATH, dados)


def carregar_sorteados() -> list[int]:
    """Números já sorteados, na ordem, gravados para sobreviver a recarregar a página."""
    return _ler_json(SORTEIO_PATH) or []


def salvar_sorteados(sorteados: list[int]) -> None:
    _salvar_json(SORTEIO_PATH, sorteados)


def carregar_encerrados() -> set[str]:
    """Tipos de vitória cujo prêmio já foi entregue."""
    return set(_ler_json(ENCERRADOS_PATH) or [])


def salvar_encerrados(encerrados: set[str]) -> None:
    _salvar_json(ENCERRADOS_PATH, sorted(encerrados))


def carregar_conferencia() -> int | None:
    """Nº da cartela em conferência no telão."""
    return _ler_json(CONFERENCIA_PATH)


def salvar_conferencia(numero: int | None) -> None:
    _salvar_json(CONFERENCIA_PATH, numero)


def carregar_premios() -> PremioManager:
    manager = PremioManager()
    for premio in _ler_json(PREMIOS_PATH) or []:
        manager.adicionar_premio(premio["descricao"], premio["tipo"])
    return manager


def salvar_premios(manager: PremioManager) -> None:
    _salvar_json(PREMIOS_PATH, [asdict(p) for p in manager.obter_premios()])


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

    def desenhar(card: BingoCard, numero: int) -> io.BytesIO:
        return ImageGenerator(FONT_PATH).gerar_imagem(card, numero, tamanho_fonte)

    registro, vendidas = carregar_registro()
    col_info, col_limpar = st.columns([3, 1])
    with col_info:
        info_registro = st.empty()  # filled at the end, after a possible generation
    with col_limpar:
        with st.popover("🗑️ Limpar registro", disabled=not registro):
            st.write("Apagar o registro de todas as cartelas (geradas e vendidas) "
                     "e os números sorteados? Faça isso só ao começar um evento novo.")
            if st.button("Sim, apagar registro", type="primary"):
                salvar_conferencia(None)  # first: the big screen looks this number up in the registry
                os.remove(REGISTRO_PATH)
                salvar_sorteados([])
                salvar_encerrados(set())
                st.rerun()

    if st.button("🎲 Gerar Cartelas"):
        _gerar_e_registrar(qtd, True, desenhar)
        registro, vendidas = carregar_registro()

    info_registro.caption(f"📒 {len(registro)} cartela(s) gerada(s), {len(vendidas)} vendida(s). "
                          "Cada geração continua a numeração.")
    if registro:
        _render_reimpressao(registro, desenhar)


def _gerar_e_registrar(qtd: int, tem_free: bool,
                       desenhar: Callable[[BingoCard, int], io.BytesIO]) -> None:
    generator = BingoGenerator()
    registro, vendidas = carregar_registro()
    proximo = max(registro, default=0) + 1
    novas = {proximo + i: generator.gerar_cartela(tem_free) for i in range(qtd)}
    salvar_registro(registro | novas, vendidas)
    st.success(f"✅ Cartelas Nº {proximo:04} a {proximo + qtd - 1:04} geradas e registradas.")
    _render_pdf(novas, desenhar, f"cartelas_{proximo:04}_a_{proximo + qtd - 1:04}.pdf")


def _render_pdf(cartelas: dict[int, BingoCard], desenhar: Callable[[BingoCard, int], io.BytesIO],
                nome_arquivo: str) -> None:
    imagens = [desenhar(card, numero) for numero, card in cartelas.items()]
    st.download_button(
        label=f"⬇️ Baixar {len(cartelas)} cartela(s) (PDF, 4 por folha A4)",
        data=ImageGenerator(FONT_PATH).gerar_pdf(imagens).getvalue(),
        file_name=nome_arquivo,
        mime="application/pdf",
        type="primary",
        on_click="ignore",
    )
    st.image(imagens[0], caption=f"Prévia: cartela Nº {min(cartelas):04}", width='stretch')


def _render_reimpressao(registro: dict[int, BingoCard],
                        desenhar: Callable[[BingoCard, int], io.BytesIO]) -> None:
    st.divider()
    st.subheader("🖨️ Reimprimir cartelas")
    with st.form("reimprimir"):
        texto = st.text_input("Nº das cartelas:", placeholder="Ex.: 1-20, 25, 30",
                              help="Até 50 por PDF. Usa o tamanho da fonte escolhido acima. "
                                   "Cartelas de molde saem no desenho simples, com os mesmos números.")
        reimprimir = st.form_submit_button("Gerar PDF")
    if not reimprimir:
        return

    try:
        numeros = sorted(ler_numeros(texto))
    except ValueError:
        st.error("Formato inválido. Use números separados por vírgula, ex.: 1-20, 25, 30")
        return
    if not 1 <= len(numeros) <= 50:
        st.error("Informe de 1 a 50 cartelas por PDF.")
        return
    inexistentes = [n for n in numeros if n not in registro]
    if inexistentes:
        st.error("Estas cartelas não foram geradas: "
                 + ", ".join(f"{n:04}" for n in inexistentes))
        return

    _render_pdf({n: registro[n] for n in numeros}, desenhar, "cartelas_reimpressao.pdf")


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
# Aba 2: Molde personalizado
# ---------------------------------------------------------------------------

def _definir_centros(molde_gen: MoldePersonalizado, molde: Image.Image,
                     total_quadrados: int) -> list[tuple[int, int]] | None:
    modo = st.radio("Como definir onde os números serão colocados?",
                    ["🤖 Detecção Automática (Recomendado)", "📐 Grade Manual"])

    if modo == "📐 Grade Manual":
        st.info("Ajuste as bordas da grade até os números caírem no centro dos quadrados.")
        largura = st.slider("Bordas esquerda e direita da grade (% da largura):", 0, 100, (15, 85))
        altura = st.slider("Bordas de cima e de baixo da grade (% da altura):", 0, 100, (15, 85))
        return molde_gen.grade_uniforme(molde, largura, altura)

    with st.expander("🔧 Ajustar Sensibilidade (Avançado)"):
        col1, col2 = st.columns(2)
        with col1:
            min_area = st.number_input("Área mínima (px²):", 100, 20000, 3000,
                                       help="Tamanho mínimo dos quadrados a detectar")
        with col2:
            max_area = st.number_input("Área máxima (px²):", 5000, 100000, 20000,
                                       help="Tamanho máximo dos quadrados a detectar")
    centros = molde_gen.detectar_centros(molde, min_area, max_area, total_quadrados)
    if centros is None:
        st.error(f"❌ Não foi possível detectar {total_quadrados} quadrados.")
        st.info("Confira a quantidade de quadrados escolhida acima, ajuste a sensibilidade "
                "ou use a Grade Manual.")
    return centros


def render_molde_personalizado():
    st.header("🎨 Gerar Cartelas com Molde Personalizado")
    st.markdown("Envie a imagem do seu molde e gere as cartelas preenchidas. "
                "Elas entram no mesmo registro e na mesma numeração das cartelas simples.")

    arquivo = st.file_uploader("Escolha uma imagem do molde", type=["png", "jpg", "jpeg"])
    if arquivo is None:
        return

    molde_gen = MoldePersonalizado(FONT_PATH)
    try:
        molde = molde_gen.abrir(arquivo)
    except OSError:
        st.error("❌ Não foi possível abrir a imagem. Envie um arquivo PNG ou JPG válido.")
        return

    tipo_bingo = st.radio("Quantos quadrados tem o seu molde?",
                          ["24 quadrados (centro FREE)", "25 quadrados (todos preenchidos)"])
    tem_free = tipo_bingo.startswith("24")
    centros = _definir_centros(molde_gen, molde, 24 if tem_free else 25)
    if centros is None:
        st.image(molde, caption="Seu molde", width='stretch')
        return

    tamanho_fonte = st.slider("Tamanho da fonte:", 20, 200, 60)

    segundo_numero = None
    if st.checkbox("Imprimir o Nº também em outro lugar da cartela",
                   help="Use se a cartela tem canhoto: o jogador fica com o Nº depois de destacar."):
        x = st.slider("Posição horizontal do segundo Nº (%):", 0, 100, 86)
        y = st.slider("Posição vertical do segundo Nº (%):", 0, 100, 35)
        segundo_numero = (molde.width * x // 100, molde.height * y // 100)

    def desenhar(card: BingoCard, numero: int) -> io.BytesIO:
        return molde_gen.gerar_cartela(molde, card, centros, numero, tamanho_fonte,
                                       segundo_numero)

    exemplo = BingoCard({letra: list(range(i * 15 + 1, i * 15 + 6)) for i, letra in enumerate("BINGO")},
                        tem_free=False)
    if tem_free:
        exemplo = BingoCard({**exemplo.columns, "N": exemplo.columns["N"][:4]})
    st.image(desenhar(exemplo, 0), caption="Exemplo: confira a posição dos números antes de gerar",
             width='stretch')

    qtd = st.number_input("Quantidade de cartelas:", 1, 50, 1)
    if st.button("🎲 Gerar Cartelas"):
        _gerar_e_registrar(qtd, tem_free, desenhar)


# ---------------------------------------------------------------------------
# Aba 3: Lista de prêmios
# ---------------------------------------------------------------------------

def render_lista_premios():
    premio_manager = carregar_premios()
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
                premio_manager.adicionar_premio(descricao_premio, tipo_premio)
                salvar_premios(premio_manager)
                st.success(f"✅ Prêmio '{descricao_premio}' adicionado!")
                st.rerun()
            else:
                st.error("❌ Por favor, insira uma descrição para o prêmio")

    st.subheader(
        f"📋 Prêmios Cadastrados ({premio_manager.total_premios()})")

    if premio_manager.total_premios() == 0:
        st.info("👆 Adicione prêmios usando o formulário acima")
        return

    premios = premio_manager.obter_premios()
    for idx, premio in enumerate(premios):
        col1, col2, col3 = st.columns([1, 4, 1])
        with col1:
            st.markdown(f"**#{premio.ordem}**")
        with col2:
            st.markdown(f"**{premio.tipo}:** {premio.descricao}")
        with col3:
            if st.button("🗑️", key=f"remover_{idx}"):
                premio_manager.remover_premio(idx)
                salvar_premios(premio_manager)
                st.rerun()

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Limpar Todos", type="secondary"):
            premio_manager.limpar_premios()
            salvar_premios(premio_manager)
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
    - Total de prêmios: {premio_manager.total_premios()}
    - Listas por página: {copias}
    - Layout: 2 colunas × 3 linhas (até 6 listas por página A4)
    """)

    if st.button("🎨 Gerar PDF com Prêmios", type="primary"):
        try:
            card_generator = PremioCardGenerator(FONT_PATH)
            premios_lista = premio_manager.obter_premios()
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
        except ValueError as e:
            st.error(f"❌ {e}")
        except Exception as e:
            st.error(f"❌ Erro ao gerar PDF: {str(e)}")
            st.exception(e)


# ---------------------------------------------------------------------------
# Aba 4: Sorteio
# ---------------------------------------------------------------------------

CORES_LETRA = {"B": "#1565c0", "I": "#c62828", "N": "#2e7d32", "G": "#e65100", "O": "#6a1b9a"}
TIPOS_VITORIA = [t.value for t in TipoPremio if t is not TipoPremio.PERSONALIZADO]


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
        st.write("Apagar todos os números sorteados e reabrir os prêmios encerrados?")
        if st.button("Sim, apagar tudo", type="primary"):
            draw.reiniciar()
            salvar_sorteados(draw.sorteados)
            salvar_encerrados(set())
            st.rerun()


def _render_encerramento(encerrados: set[str]) -> None:
    st.sidebar.divider()
    st.sidebar.subheader("🏆 Prêmios")
    st.sidebar.caption("Encerre o prêmio depois de entregar: ele sai do aviso de BINGO.")
    for tipo in TIPOS_VITORIA:
        rotulo = f"↩️ Reabrir {tipo}" if tipo in encerrados else f"✅ Encerrar {tipo}"
        if st.sidebar.button(rotulo, key=f"encerrar_{tipo}"):
            salvar_encerrados(encerrados ^ {tipo})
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


def _conferir_cartelas(sorteados: list[int], encerrados: set[str]) -> tuple[dict[str, list[int]], list[tuple[int, str, list[int]]], int]:
    """Confere só as vendidas e os prêmios em aberto: (ganhadores por tipo, próximos (nº, tipo, faltam), total em jogo)."""
    ganhadores: dict[str, list[int]] = {t: [] for t in TIPOS_VITORIA if t not in encerrados}
    proximos = []
    cartelas, vendidas = carregar_registro()
    for numero in sorted(vendidas):
        card = cartelas[numero]
        for tipo, faltam in faltantes_por_tipo(card, sorteados).items():
            if tipo in encerrados:
                continue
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
            numero = int(entrada)
        except ValueError:
            st.sidebar.error("Digite só o número da cartela, ex.: 12")
        else:
            if numero in carregar_registro()[0]:
                salvar_conferencia(numero)
            else:
                st.sidebar.error(f"A cartela Nº {numero:04} não foi gerada.")

    if carregar_conferencia() is not None and st.sidebar.button("✖️ Fechar conferência"):
        salvar_conferencia(None)
        st.rerun()


def _html_cartela_conferida(numero: int, card: BingoCard, sorteados: list[int],
                            encerrados: set[str], vendida: bool) -> str:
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
        if tipo in encerrados:
            resultado.append(f"🔒 {tipo}: prêmio já entregue")
        elif not faltam:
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


def _render_cartela_conferida(sorteados: list[int], encerrados: set[str]) -> None:
    numero = carregar_conferencia()
    if numero is None:
        return
    cartelas, vendidas = carregar_registro()
    st.markdown(_html_cartela_conferida(numero, cartelas[numero], sorteados, encerrados,
                                        numero in vendidas),
                unsafe_allow_html=True)


# Reruns on its own so a second window (the big screen) follows the operator's window.
@st.fragment(run_every=2)
def _render_telao() -> None:
    sorteados = carregar_sorteados()
    encerrados = carregar_encerrados()
    ganhadores, _, _ = _conferir_cartelas(sorteados, encerrados)
    if any(ganhadores.values()):
        st.markdown(_html_ganhadores(ganhadores), unsafe_allow_html=True)
    _render_cartela_conferida(sorteados, encerrados)

    col_bola, col_painel = st.columns([1, 2.6], vertical_alignment="center")
    with col_bola:
        st.markdown(_html_bola(sorteados), unsafe_allow_html=True)
    with col_painel:
        st.markdown(_html_painel(sorteados), unsafe_allow_html=True)


def render_sorteio():
    draw = BingoDraw()
    draw.sorteados = carregar_sorteados()
    _render_controles_sorteio(draw)
    encerrados = carregar_encerrados()
    _render_encerramento(encerrados)
    _render_controle_conferencia()
    _, proximos, em_jogo = _conferir_cartelas(draw.sorteados, encerrados)
    _render_proximos(proximos, em_jogo)
    _render_telao()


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
