import os
import uuid
from datetime import datetime
import pandas as pd
import streamlit as st

# Tentativa de importação opcional para persistência na nuvem (Google Sheets)
try:
    import gspread
    from google.oauth2.service_account import Credentials
    GSPREAD_DISPONIVEL = True
except ImportError:
    GSPREAD_DISPONIVEL = False

# ---------------------------------------------------------------------------
# CONFIGURAÇÃO DE PÁGINA E IDENTIDADE VISUAL (UX/UI - ALTO CONTRASTE)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Diagnóstico Digital - STTR Propriá/SE",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .stApp {
            background-color: #121212;
            color: #FFFFFF;
        }
        .block-container {
            max-width: 1050px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }
        .card-info {
            background-color: #1E1E1E;
            border: 1px solid #334155;
            border-left: 4px solid #2DC653;
            border-radius: 8px;
            padding: 14px 18px;
            margin-bottom: 1rem;
            color: #F8FAFC;
            font-size: 1.05rem;
            line-height: 1.5;
        }
        h1, h2, h3, h4 {
            color: #FFFFFF !important;
        }
        label,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        .stTextInput label p,
        .stSelectbox label p,
        .stMultiSelect label p,
        .stRadio > label p,
        .stMarkdown p {
            color: #FFFFFF !important;
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            line-height: 1.45 !important;
        }
        .stRadio div[role="radiogroup"] label p,
        .stCheckbox label p {
            color: #F1F5F9 !important;
            font-size: 1.02rem !important;
            font-weight: 500 !important;
        }
        .stTabs [data-baseweb="tab"] p {
            color: #F8FAFC !important;
            font-size: 1.05rem !important;
            font-weight: 600 !important;
        }
        .stButton > button,
        [data-testid="stFormSubmitButton"] > button,
        [data-testid="stDownloadButton"] > button {
            border-radius: 8px;
            font-weight: 700;
            font-size: 1.05rem;
            min-height: 46px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# CONSTANTES, COLUNAS E OPÇÕES DOS 14 INDICADORES
# ---------------------------------------------------------------------------
META_ENTREVISTAS = 20
DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_CSV = os.path.join(DIRETORIO_BASE, "dados_entrevistas_sttr_v2.csv")

COLUNAS = [
    "id_registro",
    "data_hora",
    "entrevistado",
    "02_faixa_etaria",
    "03_escolaridade",
    "04_atividade",
    "05_dispositivos",
    "06_acesso_internet",
    "07_qualidade_sinal",
    "08_apps_utilizados",
    "09_uso_comercial",
    "10_principal_barreira",
    "11_seguranca_golpes",
    "12_gestao_senhas",
    "13_temas_capacitacao",
    "14_formato_oficina",
    "feedback_usabilidade",
    "feedback_comentario",
]

OPCOES_FAIXA = [
    "12 a 17 anos",
    "18 a 29 anos",
    "30 a 44 anos",
    "45 a 59 anos",
    "60 anos ou mais",
]

OPCOES_ESCOLARIDADE = [
    "Não alfabetizado / Apenas assina o nome",
    "Fundamental incompleto",
    "Fundamental completo",
    "Médio incompleto / completo",
    "Superior incompleto / completo",
]

OPCOES_ATIVIDADE = [
    "Rizicultura (cultivo de arroz)",
    "Agricultura familiar / Hortaliças / Fruticultura",
    "Pecuária / Criação de animais",
    "Pesca artesanal / Aquicultura",
    "Outra atividade",
]

OPCOES_DISPOSITIVOS = [
    "Smartphone (celular com internet)",
    "Celular simples (apenas ligações/SMS)",
    "Computador ou Notebook",
    "Tablet",
    "Nenhum equipamento próprio",
    "Outros",
]

OPCOES_INTERNET = [
    "Dados móveis (4G/5G no celular)",
    "Wi-Fi residencial ou na sede do STTR",
    "Ambos (Wi-Fi e dados móveis)",
    "Não possui acesso à internet",
    "Outros",
]

OPCOES_QUALIDADE = ["Sem sinal", "Muito instável", "Razoável", "Boa / Estável"]

OPCOES_APPS = [
    "WhatsApp",
    "Redes Sociais (Instagram / Facebook / YouTube)",
    "Aplicativos bancários / PIX",
    "Gov.br / Meu INSS / CAF (Cadastro Nacional da Agricultura Familiar)",
    "Planilhas ou controle financeiro digital",
    "Uso com ajuda de familiares ou do STTR",
    "Nenhum",
    "Outros",
]

OPCOES_COMERCIAL = [
    "Sim, com frequência",
    "Às vezes, de forma informal",
    "Não utilizo, mas tenho interesse em aprender",
    "Não utilizo e não tenho interesse",
]

OPCOES_BARREIRA = [
    "Falta de orientação prática (não tive quem ensinasse)",
    "Receio de mexer e errar, apagar algo ou perder dinheiro",
    "Dificuldade de leitura ou telas complexas",
    "Custo de internet ou aparelho adequado",
    "Falta de sinal na zona rural",
    "Não sinto dificuldade",
]

OPCOES_SEGURANCA = [
    "Sim, já sofremos tentativa de golpe ou perda de acesso a conta",
    "Recebemos mensagens suspeitas, mas ficamos na dúvida do que fazer",
    "Não, sabemos identificar e nos proteger",
    "Não utilizo serviços digitais ou bancários",
]

OPCOES_SENHAS = [
    "Anotados em papel / caderno",
    "Memorizados ou iguais para tudo",
    "Não utilizo senhas / peço ajuda a familiares",
    "Uso recursos de segurança do celular (digital/gerenciador)",
]

OPCOES_TEMAS = [
    "Uso seguro do WhatsApp, PIX e prevenção contra golpes digitais",
    "Acesso a serviços públicos rurais (Gov.br, Meu INSS, CAF, crédito rural)",
    "Divulgação e vendas da produção rural pelas redes sociais",
    "Controle simples de custos e produção no celular",
    "Informática básica (uso de celular e computador do zero)",
]

OPCOES_FORMATO = [
    "Oficinas presenciais práticas na sede do STTR (em dias de reunião)",
    "Encontros presenciais em grupo no contraturno com apostila impressa",
    "Vídeos curtos explicativos enviados no grupo de WhatsApp do STTR",
]

OPCOES_FEEDBACK = ["Sim, muito claro e fácil", "Razoável, precisei de ajuda", "Difícil"]

# ---------------------------------------------------------------------------
# CAMADA DE PERSISTÊNCIA (GOOGLE SHEETS NA NUVEM + FALLBACK CSV LOCAL)
# ---------------------------------------------------------------------------
def usar_google_sheets() -> bool:
    return (
        GSPREAD_DISPONIVEL
        and "gcp_service_account" in st.secrets
        and "sheet_id" in st.secrets
    )


def conectar_aba_sheets():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds_info = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(creds_info, scopes=scopes)
    client = gspread.authorize(creds)
    planilha = client.open_by_key(st.secrets["sheet_id"])
    return planilha.sheet1


def carregar_dados() -> pd.DataFrame:
    if usar_google_sheets():
        try:
            aba = conectar_aba_sheets()
            valores = aba.get_all_values()
            if not valores or len(valores) <= 1:
                return pd.DataFrame(columns=COLUNAS)
            cabecalho = valores[0]
            linhas = valores[1:]
            df = pd.DataFrame(linhas, columns=cabecalho)
            for col in COLUNAS:
                if col not in df.columns:
                    df[col] = ""
            return df[COLUNAS]
        except Exception as e:
            st.error(f"Erro ao ler Google Sheets (usando backup local): {e}")

    if os.path.exists(ARQUIVO_CSV):
        df = pd.read_csv(ARQUIVO_CSV, encoding="utf-8-sig", dtype=str).fillna("")
        if "id_registro" not in df.columns:
            df.insert(0, "id_registro", [f"ANT-{i+1:03d}" for i in range(len(df))])
            salvar_dataframe_completo(df)
        for col in COLUNAS:
            if col not in df.columns:
                df[col] = ""
        return df[COLUNAS]

    return pd.DataFrame(columns=COLUNAS)


def salvar_dataframe_completo(df: pd.DataFrame) -> None:
    df = df[COLUNAS].fillna("")
    # Sempre mantém cópia local sincronizada
    df.to_csv(ARQUIVO_CSV, index=False, encoding="utf-8-sig")

    if usar_google_sheets():
        aba = conectar_aba_sheets()
        aba.clear()
        dados_lista = [COLUNAS] + df.astype(str).values.tolist()
        aba.update("A1", dados_lista)


def inserir_registro(registro: dict) -> None:
    df = carregar_dados()
    df_novo = pd.DataFrame([registro], columns=COLUNAS)
    df_atualizado = pd.concat([df, df_novo], ignore_index=True)
    salvar_dataframe_completo(df_atualizado)


def atualizar_registro(id_alvo: str, registro_atualizado: dict) -> None:
    df = carregar_dados()
    idx_lista = df.index[df["id_registro"] == id_alvo].tolist()
    if idx_lista:
        idx = idx_lista[0]
        for col in COLUNAS:
            df.at[idx, col] = registro_atualizado[col]
        salvar_dataframe_completo(df)


def excluir_registro(id_alvo: str) -> None:
    df = carregar_dados()
    df_filtrado = df[df["id_registro"] != id_alvo].reset_index(drop=True)
    salvar_dataframe_completo(df_filtrado)


# ---------------------------------------------------------------------------
# FUNÇÕES AUXILIARES PARA PARSEAR CAMPOS COMPOSTOS NA EDIÇÃO
# ---------------------------------------------------------------------------
def extrair_simples_outro(valor_salvo: str, prefixo: str = "Outros ("):
    if valor_salvo.startswith(prefixo) and valor_salvo.endswith(")"):
        return "Outros", valor_salvo[len(prefixo) : -1]
    return valor_salvo, ""


def extrair_atividade(valor_salvo: str):
    prefixo = "Outra atividade: "
    if valor_salvo.startswith(prefixo):
        return "Outra atividade", valor_salvo[len(prefixo) :]
    return valor_salvo, ""


def extrair_multiselect_outros(valor_salvo: str, opcoes_validas: list):
    if not valor_salvo:
        return [], ""
    itens = [x.strip() for x in valor_salvo.split(";") if x.strip()]
    selecionados = []
    texto_outros = ""
    for item in itens:
        if item.startswith("Outros (") and item.endswith(")"):
            selecionados.append("Outros")
            texto_outros = item[len("Outros (") : -1]
        elif item in opcoes_validas:
            selecionados.append(item)
    return selecionados, texto_outros


# ---------------------------------------------------------------------------
# CONTROLE DE ESTADO DO FORMULÁRIO DE NOVA ENTREVISTA
# ---------------------------------------------------------------------------
ESTADOS_PADRAO = {
    "p1_nome": "",
    "p2_faixa_etaria": None,
    "p3_escolaridade": None,
    "p4_atividade": None,
    "p4_outra": "",
    "p5_dispositivos": [],
    "p5_outros": "",
    "p6_internet": None,
    "p6_outros": "",
    "p7_qualidade": None,
    "p8_ferramentas": [],
    "p8_outros": "",
    "p9_comercializacao": None,
    "p10_dificuldade": None,
    "p11_seguranca": None,
    "p12_boas_praticas": None,
    "p13_curso_interesse": [],
    "p14_formato": None,
    "fb_facilidade": None,
    "fb_comentario": "",
}

if st.session_state.get("limpar_formulario", False):
    for k, v in ESTADOS_PADRAO.items():
        st.session_state[k] = list(v) if isinstance(v, list) else v
    st.session_state["limpar_formulario"] = False

for k, v in ESTADOS_PADRAO.items():
    if k not in st.session_state:
        st.session_state[k] = list(v) if isinstance(v, list) else v

# ---------------------------------------------------------------------------
# CABEÇALHO E STATUS DA COLETA
# ---------------------------------------------------------------------------
df_geral = carregar_dados()
qtd_atual = len(df_geral)
modo_storage = (
    "☁️ Nuvem (Google Sheets conectado)"
    if usar_google_sheets()
    else "💾 Local (CSV — configure st.secrets para nuvem)"
)

st.title("🌱 Inclusão Digital — STTR (Propriá/SE)")
st.caption(
    f"Atividade Extensionista II (UNINTER) • Coleta em Campo na Sede do Sindicato • Armazenamento: {modo_storage}"
)

progresso = min(qtd_atual / META_ENTREVISTAS, 1.0)
st.progress(
    progresso,
    text=f"Progresso da coleta: {qtd_atual} de {META_ENTREVISTAS} entrevistas realizadas",
)

if "mensagem_sucesso" in st.session_state:
    st.success(st.session_state.pop("mensagem_sucesso"))

aba_coleta, aba_editar, aba_painel = st.tabs(
    [
        "📋 Nova Entrevista (14 Indicadores)",
        f"✏️ Editar ({qtd_atual})",
        "📊 Painel & Gráficos",
    ]
)

# ===========================================================================
# ABA 1: NOVA ENTREVISTA
# ===========================================================================
with aba_coleta:
    st.markdown(
        '<div class="card-info">Preencha os 14 indicadores junto ao(à) associado(a) do STTR. '
        "Todos os campos são obrigatórios para garantir consistência estatística no painel.</div>",
        unsafe_allow_html=True,
    )

    st.subheader("1. Perfil Socioeconômico e Produtivo")
    c1, c2 = st.columns([1.4, 1])
    with c1:
        p1_nome = st.text_input(
            "01. Nome ou Iniciais do(a) Associado(a):",
            placeholder="Ex.: Maria S. ou José A.",
            key="p1_nome",
        )
    with c2:
        p2_faixa_etaria = st.selectbox(
            "02. Faixa etária:",
            OPCOES_FAIXA,
            index=None,
            placeholder="Selecione...",
            key="p2_faixa_etaria",
        )

    p3_escolaridade = st.selectbox(
        "03. Grau de escolaridade:",
        OPCOES_ESCOLARIDADE,
        index=None,
        placeholder="Selecione a escolaridade...",
        key="p3_escolaridade",
    )

    col_atv1, col_atv2 = st.columns([1.3, 1])
    with col_atv1:
        p4_atividade = st.selectbox(
            "04. Principal atividade desenvolvida:",
            OPCOES_ATIVIDADE,
            index=None,
            placeholder="Selecione a atividade...",
            key="p4_atividade",
        )
    with col_atv2:
        p4_outra_especificar = (
            st.text_input("Qual atividade?", placeholder="Ex.: Artesanato", key="p4_outra")
            if p4_atividade == "Outra atividade"
            else ""
        )

    st.subheader("2. Acesso Tecnológico e Conectividade")
    col_eq1, col_eq2 = st.columns([1.3, 1])
    with col_eq1:
        p5_dispositivos = st.multiselect(
            "05. Quais equipamentos possui ou utiliza no dia a dia?",
            OPCOES_DISPOSITIVOS,
            placeholder="Selecione uma ou mais opções...",
            key="p5_dispositivos",
        )
    with col_eq2:
        p5_outros_especificar = (
            st.text_input("Qual(is) equipamento(s)?", placeholder="Ex.: Smart TV", key="p5_outros")
            if "Outros" in p5_dispositivos
            else ""
        )

    col_net1, col_net2 = st.columns([1.3, 1])
    with col_net1:
        p6_internet = st.selectbox(
            "06. Como acessa a internet com maior frequência?",
            OPCOES_INTERNET,
            index=None,
            placeholder="Selecione o meio de acesso...",
            key="p6_internet",
        )
    with col_net2:
        p6_outros_especificar = (
            st.text_input("Qual tipo de acesso?", placeholder="Ex.: Via rádio", key="p6_outros")
            if p6_internet == "Outros"
            else ""
        )

    st.markdown("**07. Como avalia a qualidade da conexão na sua propriedade/região?**")
    p7_qualidade = st.radio(
        "07. Qualidade da conexão:",
        OPCOES_QUALIDADE,
        index=None,
        horizontal=True,
        label_visibility="collapsed",
        key="p7_qualidade",
    )

    cores_sinal = {
        "Sem sinal": ("#e63946", 25),
        "Muito instável": ("#f77f00", 50),
        "Razoável": ("#8ac926", 75),
        "Boa / Estável": ("#2dc653", 100),
    }
    cor_atual, largura_atual = cores_sinal.get(p7_qualidade, ("#444444", 0))
    st.markdown(
        f"""
        <div style="background-color:#2b2b2b; border-radius:8px; height:10px; width:100%; margin-top:-6px; margin-bottom:14px;">
            <div style="background-color:{cor_atual}; width:{largura_atual}%; height:10px; border-radius:8px; transition: all 0.3s ease;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("3. Comportamento Digital e Uso Profissional")
    col_app1, col_app2 = st.columns([1.3, 1])
    with col_app1:
        p8_ferramentas = st.multiselect(
            "08. Quais aplicativos ou serviços digitais já utiliza?",
            OPCOES_APPS,
            placeholder="Selecione uma ou mais opções...",
            key="p8_ferramentas",
        )
    with col_app2:
        p8_outros_especificar = (
            st.text_input("Qual(is) aplicativo(s)?", placeholder="Ex.: E-mail", key="p8_outros")
            if "Outros" in p8_ferramentas
            else ""
        )

    p9_comercializacao = st.radio(
        "09. Utiliza redes sociais ou WhatsApp para divulgar ou vender sua produção?",
        OPCOES_COMERCIAL,
        index=None,
        key="p9_comercializacao",
    )
    p10_dificuldade = st.selectbox(
        "10. Qual a principal barreira para usar mais a tecnologia no dia a dia?",
        OPCOES_BARREIRA,
        index=None,
        placeholder="Selecione a principal barreira...",
        key="p10_dificuldade",
    )

    st.subheader("4. Segurança Digital e Demandas de Capacitação")
    p11_seguranca = st.radio(
        "11. Você ou alguém da sua família já recebeu mensagens falsas de banco, PIX ou benefício?",
        OPCOES_SEGURANCA,
        index=None,
        key="p11_seguranca",
    )
    p12_boas_praticas = st.selectbox(
        "12. Como costuma guardar suas senhas e dados importantes?",
        OPCOES_SENHAS,
        index=None,
        placeholder="Selecione como guarda as senhas...",
        key="p12_boas_praticas",
    )
    p13_curso_interesse = st.multiselect(
        "13. Quais temas de capacitação prática seriam mais úteis para você no STTR?",
        OPCOES_TEMAS,
        placeholder="Selecione os temas de interesse...",
        key="p13_curso_interesse",
    )
    p14_formato = st.radio(
        "14. Qual o melhor formato e momento para participar das oficinas no Sindicato?",
        OPCOES_FORMATO,
        index=None,
        key="p14_formato",
    )

    st.divider()
    st.subheader("5. Validação e Feedback do Aplicativo")
    fb_facilidade = st.radio(
        "Feedback 1 — A tela e as perguntas deste aplicativo foram fáceis de entender?",
        OPCOES_FEEDBACK,
        index=None,
        horizontal=True,
        key="fb_facilidade",
    )
    fb_comentario = st.text_input(
        "Feedback 2 — Comentário ou sugestão sobre a ferramenta (opcional):",
        placeholder="Ex.: Fácil de responder e bem organizado...",
        key="fb_comentario",
    )

    if st.button("💾 Salvar Entrevista no Banco de Dados", width="stretch", type="primary"):
        campos_obrigatorios = [
            (p1_nome.strip(), "01. Nome ou Iniciais"),
            (p2_faixa_etaria, "02. Faixa etária"),
            (p3_escolaridade, "03. Grau de escolaridade"),
            (p4_atividade, "04. Principal atividade"),
            (p5_dispositivos, "05. Equipamentos utilizados"),
            (p6_internet, "06. Acesso à internet"),
            (p7_qualidade, "07. Qualidade da conexão"),
            (p8_ferramentas, "08. Aplicativos utilizados"),
            (p9_comercializacao, "09. Uso para divulgação/vendas"),
            (p10_dificuldade, "10. Principal barreira"),
            (p11_seguranca, "11. Segurança e golpes"),
            (p12_boas_praticas, "12. Gestão de senhas"),
            (p13_curso_interesse, "13. Temas de capacitação"),
            (p14_formato, "14. Formato das oficinas"),
            (fb_facilidade, "Feedback 1 (Facilidade de uso)"),
        ]
        faltantes = [nome for valor, nome in campos_obrigatorios if not valor]

        if faltantes:
            st.error(f"Responda todos os itens obrigatórios antes de salvar: {', '.join(faltantes)}.")
        elif p4_atividade == "Outra atividade" and not p4_outra_especificar.strip():
            st.error("Especifique qual é a outra atividade no item 04.")
        elif "Outros" in p5_dispositivos and not p5_outros_especificar.strip():
            st.error("Especifique qual(is) equipamento(s) no item 05.")
        elif p6_internet == "Outros" and not p6_outros_especificar.strip():
            st.error("Especifique qual tipo de acesso no item 06.")
        elif "Outros" in p8_ferramentas and not p8_outros_especificar.strip():
            st.error("Especifique qual(is) aplicativo(s) no item 08.")
        else:
            agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            id_novo = f"STTR-{uuid.uuid4().hex[:6].upper()}"
            nome_salvo = p1_nome.strip()

            atividade_final = (
                f"Outra atividade: {p4_outra_especificar.strip()}"
                if p4_atividade == "Outra atividade"
                else p4_atividade
            )
            dispositivos_final = "; ".join(
                [
                    f"Outros ({p5_outros_especificar.strip()})" if x == "Outros" else x
                    for x in p5_dispositivos
                ]
            )
            internet_final = (
                f"Outros ({p6_outros_especificar.strip()})"
                if p6_internet == "Outros"
                else p6_internet
            )
            ferramentas_final = "; ".join(
                [
                    f"Outros ({p8_outros_especificar.strip()})" if x == "Outros" else x
                    for x in p8_ferramentas
                ]
            )

            novo_registro = {
                "id_registro": id_novo,
                "data_hora": agora,
                "entrevistado": nome_salvo,
                "02_faixa_etaria": p2_faixa_etaria,
                "03_escolaridade": p3_escolaridade,
                "04_atividade": atividade_final,
                "05_dispositivos": dispositivos_final,
                "06_acesso_internet": internet_final,
                "07_qualidade_sinal": p7_qualidade,
                "08_apps_utilizados": ferramentas_final,
                "09_uso_comercial": p9_comercializacao,
                "10_principal_barreira": p10_dificuldade,
                "11_seguranca_golpes": p11_seguranca,
                "12_gestao_senhas": p12_boas_praticas,
                "13_temas_capacitacao": "; ".join(p13_curso_interesse),
                "14_formato_oficina": p14_formato,
                "feedback_usabilidade": fb_facilidade,
                "feedback_comentario": (
                    fb_comentario.strip()
                    if fb_comentario.strip()
                    else "Sem observações adicionais"
                ),
            }

            inserir_registro(novo_registro)
            st.session_state["mensagem_sucesso"] = (
                f"✅ Entrevista [{id_novo}] de **{nome_salvo}** salva em {agora}!"
            )
            st.session_state["limpar_formulario"] = True
            st.rerun()

# ===========================================================================
# ABA 2: EDITAR (COM OPÇÃO DE SALVAR ALTERAÇÕES OU EXCLUIR REGISTRO)
# ===========================================================================
with aba_editar:
    st.subheader("Editar Entrevistas Armazenadas")
    if df_geral.empty:
        st.info("Nenhuma entrevista cadastrada ainda para editar.")
    else:
        mapa_opcoes = {
            f"{row['id_registro']} — {row['entrevistado']} ({row['data_hora']})": row["id_registro"]
            for _, row in df_geral.iterrows()
        }
        escolha = st.selectbox(
            "Selecione o registro que deseja editar:",
            options=list(mapa_opcoes.keys()),
            index=None,
            placeholder="Escolha uma entrevista salva...",
        )

        if escolha:
            id_sel = mapa_opcoes[escolha]
            reg = df_geral[df_geral["id_registro"] == id_sel].iloc[0]

            atv_base, atv_extra = extrair_atividade(reg["04_atividade"])
            disp_lista, disp_extra = extrair_multiselect_outros(
                reg["05_dispositivos"], OPCOES_DISPOSITIVOS
            )
            net_base, net_extra = extrair_simples_outro(reg["06_acesso_internet"])
            apps_lista, apps_extra = extrair_multiselect_outros(
                reg["08_apps_utilizados"], OPCOES_APPS
            )
            temas_lista = [
                x.strip() for x in reg["13_temas_capacitacao"].split(";") if x.strip() in OPCOES_TEMAS
            ]

            st.markdown(f"**Editando registro `{id_sel}`** *(coletado em {reg['data_hora']})*")

            e_nome = st.text_input(
                "01. Nome ou Iniciais:", value=reg["entrevistado"], key=f"ed_nome_{id_sel}"
            )
            e_faixa = st.selectbox(
                "02. Faixa etária:",
                OPCOES_FAIXA,
                index=OPCOES_FAIXA.index(reg["02_faixa_etaria"])
                if reg["02_faixa_etaria"] in OPCOES_FAIXA
                else 0,
                key=f"ed_faixa_{id_sel}",
            )
            e_escol = st.selectbox(
                "03. Escolaridade:",
                OPCOES_ESCOLARIDADE,
                index=OPCOES_ESCOLARIDADE.index(reg["03_escolaridade"])
                if reg["03_escolaridade"] in OPCOES_ESCOLARIDADE
                else 0,
                key=f"ed_escol_{id_sel}",
            )
            e_atv = st.selectbox(
                "04. Principal atividade:",
                OPCOES_ATIVIDADE,
                index=OPCOES_ATIVIDADE.index(atv_base) if atv_base in OPCOES_ATIVIDADE else 0,
                key=f"ed_atv_{id_sel}",
            )
            e_atv_outra = st.text_input(
                "04b. Se 'Outra atividade', qual?", value=atv_extra, key=f"ed_atv_outra_{id_sel}"
            )

            e_disp = st.multiselect(
                "05. Equipamentos:",
                OPCOES_DISPOSITIVOS,
                default=disp_lista,
                key=f"ed_disp_{id_sel}",
            )
            e_disp_outros = st.text_input(
                "05b. Se 'Outros' equipamentos:", value=disp_extra, key=f"ed_disp_outros_{id_sel}"
            )

            e_net = st.selectbox(
                "06. Acesso à internet:",
                OPCOES_INTERNET,
                index=OPCOES_INTERNET.index(net_base) if net_base in OPCOES_INTERNET else 0,
                key=f"ed_net_{id_sel}",
            )
            e_net_outros = st.text_input(
                "06b. Se 'Outros' acessos:", value=net_extra, key=f"ed_net_outros_{id_sel}"
            )

            e_qual = st.selectbox(
                "07. Qualidade do sinal:",
                OPCOES_QUALIDADE,
                index=OPCOES_QUALIDADE.index(reg["07_qualidade_sinal"])
                if reg["07_qualidade_sinal"] in OPCOES_QUALIDADE
                else 0,
                key=f"ed_qual_{id_sel}",
            )
            e_apps = st.multiselect(
                "08. Aplicativos utilizados:",
                OPCOES_APPS,
                default=apps_lista,
                key=f"ed_apps_{id_sel}",
            )
            e_apps_outros = st.text_input(
                "08b. Se 'Outros' aplicativos:", value=apps_extra, key=f"ed_apps_outros_{id_sel}"
            )

            e_com = st.selectbox(
                "09. Uso para divulgação/vendas:",
                OPCOES_COMERCIAL,
                index=OPCOES_COMERCIAL.index(reg["09_uso_comercial"])
                if reg["09_uso_comercial"] in OPCOES_COMERCIAL
                else 0,
                key=f"ed_com_{id_sel}",
            )
            e_bar = st.selectbox(
                "10. Principal barreira:",
                OPCOES_BARREIRA,
                index=OPCOES_BARREIRA.index(reg["10_principal_barreira"])
                if reg["10_principal_barreira"] in OPCOES_BARREIRA
                else 0,
                key=f"ed_bar_{id_sel}",
            )
            e_seg = st.selectbox(
                "11. Segurança e golpes:",
                OPCOES_SEGURANCA,
                index=OPCOES_SEGURANCA.index(reg["11_seguranca_golpes"])
                if reg["11_seguranca_golpes"] in OPCOES_SEGURANCA
                else 0,
                key=f"ed_seg_{id_sel}",
            )
            e_sen = st.selectbox(
                "12. Gestão de senhas:",
                OPCOES_SENHAS,
                index=OPCOES_SENHAS.index(reg["12_gestao_senhas"])
                if reg["12_gestao_senhas"] in OPCOES_SENHAS
                else 0,
                key=f"ed_sen_{id_sel}",
            )
            e_temas = st.multiselect(
                "13. Temas de capacitação:",
                OPCOES_TEMAS,
                default=temas_lista,
                key=f"ed_temas_{id_sel}",
            )
            e_fmt = st.selectbox(
                "14. Formato das oficinas:",
                OPCOES_FORMATO,
                index=OPCOES_FORMATO.index(reg["14_formato_oficina"])
                if reg["14_formato_oficina"] in OPCOES_FORMATO
                else 0,
                key=f"ed_fmt_{id_sel}",
            )
            e_fb = st.selectbox(
                "Feedback 1 — Facilidade:",
                OPCOES_FEEDBACK,
                index=OPCOES_FEEDBACK.index(reg["feedback_usabilidade"])
                if reg["feedback_usabilidade"] in OPCOES_FEEDBACK
                else 0,
                key=f"ed_fb_{id_sel}",
            )
            e_fb_com = st.text_input(
                "Feedback 2 — Comentário:",
                value=reg["feedback_comentario"],
                key=f"ed_fb_com_{id_sel}",
            )

            if st.button(
                "💾 Salvar Alterações",
                type="primary",
                width="stretch",
                key=f"btn_salvar_edicao_{id_sel}",
            ):
                if not e_nome.strip() or not e_disp or not e_apps or not e_temas:
                    st.error("Nome, equipamentos, aplicativos e temas não podem ficar vazios.")
                else:
                    reg_editado = {
                        "id_registro": id_sel,
                        "data_hora": reg["data_hora"],
                        "entrevistado": e_nome.strip(),
                        "02_faixa_etaria": e_faixa,
                        "03_escolaridade": e_escol,
                        "04_atividade": (
                            f"Outra atividade: {e_atv_outra.strip()}"
                            if e_atv == "Outra atividade"
                            else e_atv
                        ),
                        "05_dispositivos": "; ".join(
                            [
                                f"Outros ({e_disp_outros.strip()})" if x == "Outros" else x
                                for x in e_disp
                            ]
                        ),
                        "06_acesso_internet": (
                            f"Outros ({e_net_outros.strip()})" if e_net == "Outros" else e_net
                        ),
                        "07_qualidade_sinal": e_qual,
                        "08_apps_utilizados": "; ".join(
                            [
                                f"Outros ({e_apps_outros.strip()})" if x == "Outros" else x
                                for x in e_apps
                            ]
                        ),
                        "09_uso_comercial": e_com,
                        "10_principal_barreira": e_bar,
                        "11_seguranca_golpes": e_seg,
                        "12_gestao_senhas": e_sen,
                        "13_temas_capacitacao": "; ".join(e_temas),
                        "14_formato_oficina": e_fmt,
                        "feedback_usabilidade": e_fb,
                        "feedback_comentario": e_fb_com.strip()
                        if e_fb_com.strip()
                        else "Sem observações adicionais",
                    }
                    atualizar_registro(id_sel, reg_editado)
                    st.session_state["mensagem_sucesso"] = (
                        f"✅ Registro **{id_sel}** atualizado com sucesso!"
                    )
                    st.rerun()

            st.divider()
            st.markdown("#### 🗑️ Excluir este Registro")
            confirmar_del = st.checkbox(
                f"Confirmo que desejo excluir permanentemente o registro {id_sel} ({reg['entrevistado']}).",
                key=f"chk_del_{id_sel}",
            )
            if st.button(
                "❌ Excluir Entrevista Selecionada",
                disabled=not confirmar_del,
                width="stretch",
                key=f"btn_del_{id_sel}",
            ):
                excluir_registro(id_sel)
                st.session_state["mensagem_sucesso"] = f"🗑️ Registro **{id_sel}** excluído."
                st.rerun()

# ===========================================================================
# ABA 3: PAINEL ANALÍTICO, FLUXO DE DADOS E GRÁFICOS
# ===========================================================================
with aba_painel:
    st.subheader("Indicadores Consolidados e Comprovação de Fluxo de Dados")

    if df_geral.empty:
        st.warning("Nenhuma entrevista registrada ainda. Preencha a primeira aba para gerar os gráficos.")
    else:
        total = len(df_geral)
        faceis = (df_geral["feedback_usabilidade"] == "Sim, muito claro e fácil").sum()
        pct_facil = round((faceis / total) * 100)

        m1, m2, m3 = st.columns(3)
        m1.metric("Associados Entrevistados", f"{total} / {META_ENTREVISTAS}")
        m2.metric("Usabilidade Clara/Fácil", f"{pct_facil}%")
        m3.metric("Última Coleta", df_geral.iloc[-1]["data_hora"])

        st.markdown("#### 📋 Registro de Fluxo de Dados e Feedbacks (Evidência Extensionista)")
        st.dataframe(
            df_geral[
                [
                    "id_registro",
                    "data_hora",
                    "entrevistado",
                    "02_faixa_etaria",
                    "04_atividade",
                    "07_qualidade_sinal",
                    "feedback_usabilidade",
                    "feedback_comentario",
                ]
            ],
            width="stretch",
            hide_index=True,
        )

        st.divider()
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("#### 1. Principais Barreiras Tecnológicas")
            st.bar_chart(df_geral["10_principal_barreira"].value_counts())
        with g2:
            st.markdown("#### 2. Segurança Digital e Exposição a Golpes")
            st.bar_chart(df_geral["11_seguranca_golpes"].value_counts())

        g3, g4 = st.columns(2)
        with g3:
            st.markdown("#### 3. Aplicativos Mais Utilizados")
            apps_exp = df_geral["08_apps_utilizados"].str.split("; ").explode()
            st.bar_chart(apps_exp[apps_exp != ""].value_counts())
        with g4:
            st.markdown("#### 4. Temas de Capacitação Demandados")
            temas_exp = df_geral["13_temas_capacitacao"].str.split("; ").explode()
            st.bar_chart(temas_exp[temas_exp != ""].value_counts())

        g5, g6 = st.columns(2)
        with g5:
            st.markdown("#### 5. Perfil Produtivo dos Associados")
            st.bar_chart(df_geral["04_atividade"].value_counts())
        with g6:
            st.markdown("#### 6. Qualidade da Conexão Rural")
            st.bar_chart(df_geral["07_qualidade_sinal"].value_counts())

        st.divider()
        csv_bytes = df_geral.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="⬇️ Exportar Base Consolidada em CSV (Excel / LibreOffice)",
            data=csv_bytes,
            file_name="diagnostico_sttr_propria_consolidado.csv",
            mime="text/csv",
            width="stretch",
        )