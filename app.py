import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import os
from io import BytesIO

# Configuração geral da página
st.set_page_config(
    page_title="Lithology Classifier",
    page_icon="✏️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para a identidade visual
st.markdown("""
<style>
    .stApp {
        background-color: #f8fafc;
    }
    
    h1, h2, h3 {
        color: #1e293b;
        font-family: 'Inter', sans-serif;
    }
    
    .main-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
    }
    
    .sub-title {
        font-size: 1.2rem;
        color: #64748b;
        margin-bottom: 30px;
    }

    .card {
        background-color: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
        margin-bottom: 2rem;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #6366f1, #a855f7);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(99, 102, 241, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Carrega o modelo treinado e, quando existir, a lista de colunas esperadas
@st.cache_resource
def load_model_data():
    model_path = "modelo_arvore_decisao.pkl"
    if os.path.exists(model_path):
        try:
            dados = joblib.load(model_path)
            # Suporta dois formatos: dict com modelo+colunas ou modelo direto
            if isinstance(dados, dict) and 'modelo' in dados and 'colunas' in dados:
                return dados['modelo'], dados['colunas']
            else:
                return dados, None
        except Exception as e:
            st.error(f"Erro ao carregar o modelo: {e}")
            return None, None
    else:
        st.error(f"Arquivo do modelo não encontrado: {model_path}")
        return None, None

# Cabeçalho da aplicação
st.markdown('<p class="main-title">Classificador de Litologias 🪨</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Análise automatizada de perfis utilizando Machine Learning</p>', unsafe_allow_html=True)

# Carrega modelo e metadados
model, model_columns = load_model_data()

if model is None:
    st.stop()

# Define as variáveis esperadas (usando metadados do modelo, quando disponíveis)
if model_columns is not None:
    EXPECTED_FEATURE_NAMES = list(model_columns)
    REQUIRED_FEATURES = len(EXPECTED_FEATURE_NAMES)
else:
    EXPECTED_FEATURE_NAMES = ['GR', 'RHOB', 'NPHI', 'DT', 'SP', 'CALI']
    REQUIRED_FEATURES = 6

# Sidebar com informações do modelo
st.sidebar.markdown("### Configurações ⚙️")
st.sidebar.info(f"O modelo carregado necessita de **{REQUIRED_FEATURES}** variáveis indicadoras de perfil (features).")
if model_columns:
    st.sidebar.success("Nomes originais das colunas detectados no arquivo do modelo!")

# Upload do arquivo com as curvas
st.markdown("### 1. Upload das Curvas")
uploaded_file = st.file_uploader("Selecione o arquivo Excel (.xlsx) contendo as curvas", type=["xlsx", "xls"])

if uploaded_file is not None:
    try:
        # Leitura do Excel enviado pelo usuário
        df = pd.read_excel(uploaded_file)
        
        st.success("Arquivo carregado com sucesso!")
        with st.expander("Visualizar Dados Originais"):
            st.dataframe(df.head(20), use_container_width=True)
            
        st.markdown("### 2. Seleção de Variáveis (Features)")
        
        # Lista apenas colunas numéricas para seleção de curvas
        cols = df.select_dtypes(include=['number']).columns.tolist()
        
        import difflib
        
        st.markdown("#### 2.1 Coluna de Profundidade")
        # Tenta sugerir automaticamente a coluna de profundidade
        cols_lower = [c.lower() for c in cols]
        depth_matches = difflib.get_close_matches('depth', cols_lower, n=1, cutoff=0.4)
        if not depth_matches:
            depth_matches = difflib.get_close_matches('prof', cols_lower, n=1, cutoff=0.4)
        
        default_depth_idx = 0
        if depth_matches:
            default_depth_idx = cols_lower.index(depth_matches[0])
            
        depth_col = st.selectbox("Selecione a coluna de Profundidade:", options=cols, index=default_depth_idx)
        
        st.markdown("---")
        st.markdown("#### 2.2 Variáveis do Modelo")

        
        if len(cols) < REQUIRED_FEATURES:
            st.error(f"O arquivo contém apenas {len(cols)} colunas numéricas, mas o modelo exige {REQUIRED_FEATURES}.")
        else:
            selected_features = []
            
            st.markdown("Vincule as colunas do seu arquivo às variáveis esperadas pelo modelo:")
            
            # Organiza os seletores em duas colunas para caber melhor na tela
            col_a, col_b = st.columns(2)
            
            for i in range(REQUIRED_FEATURES):
                expected_name = EXPECTED_FEATURE_NAMES[i] if i < len(EXPECTED_FEATURE_NAMES) else f"Feature {i+1}"
                
                # Sugere a coluna mais próxima do nome esperado
                cols_lower = [c.lower() for c in cols]
                matches = difflib.get_close_matches(expected_name.lower(), cols_lower, n=1, cutoff=0.4)
                
                # Se não achou, tenta por substring
                if not matches:
                    for c_lower in cols_lower:
                        if expected_name.lower() == c_lower or expected_name.lower() in c_lower or c_lower in expected_name.lower():
                            matches = [c_lower]
                            break
                            
                default_idx = 0
                if matches:
                    # Encontra o índice original da correspondência
                    match_idx = cols_lower.index(matches[0])
                    default_idx = match_idx
                
                # Renderiza o seletor na coluna apropriada
                with col_a if i % 2 == 0 else col_b:
                    sel = st.selectbox(
                        f"{expected_name}", 
                        options=cols,
                        index=default_idx,
                        key=f"feature_{i}"
                    )
                    selected_features.append(sel)
            
            # Alerta se houver seleção duplicada
            has_duplicates = len(set(selected_features)) < len(selected_features)
            if has_duplicates:
                st.warning("Atenção: você selecionou a mesma coluna para mais de uma variável de entrada. Certifique-se de que é isso mesmo que deseja.")
                
            if len(selected_features) == REQUIRED_FEATURES:
                st.markdown("### 3. Classificação")
                
                if st.button("Executar Predição de Litologia ✨"):
                    with st.spinner("Classificando litologias..."):
                        # Separa as features e remove linhas com valores faltantes
                        X = df[selected_features].copy()
                        valid_mask = ~X.isna().any(axis=1)
                        X = X[valid_mask]
                        
                        # Prediz a litologia apenas nas linhas válidas
                        predictions = model.predict(X)
                        
                        # Adiciona as previsões no dataframe (linhas inválidas ficam sem rótulo)
                        df['Litologia_Predita'] = None
                        df.loc[valid_mask, 'Litologia_Predita'] = predictions
                        
                        # Visualização dos resultados
                        st.markdown("---")
                        st.subheader("Resultados da Classificação")
                        
                        col1, col2 = st.columns([1, 1])
                        
                        with col1:
                            st.write("Amostra dos Dados Previstos")
                            st.dataframe(df[selected_features + ['Litologia_Predita']].head(15), use_container_width=True)
                        
                        with col2:
                            st.write("Perfil Composto")
                            import plotly.graph_objects as go
                            from plotly.subplots import make_subplots
                            
                            # Mantém todas as linhas para não gerar buracos no perfil
                            df_plot = df.sort_values(by=depth_col).copy()
                            
                            num_tracks = len(selected_features) + 1
                            # Deixa o track de litologia um pouco mais estreito
                            column_widths = [1] * len(selected_features) + [0.7]
                            fig = make_subplots(
                                rows=1,
                                cols=num_tracks,
                                shared_yaxes=True,
                                horizontal_spacing=0.02,
                                column_widths=column_widths
                            )
                            
                            lito_types = df_plot['Litologia_Predita'].unique()
                            # Paleta de cores
                            geo_palette = {
                                "Sandstone": "#E3B778",
                                "Shale": "#5B6D5B",
                                "Limestone": "#A9C2D9",
                                "Dolomite": "#C7C7C7",
                                "Marl": "#8FA39B",
                                "Sandstone/Shale": "#B58B5A",
                                "Tuff": "#C65F3D",
                                "Chalk": "#F2F0E6",
                                "Coal": "#2C2C2C",
                                "Anhydrite": "#D9D2C3"
                            }
                            fallback_colors = ["#C9A66B", "#7A8B6F", "#9EB3C7", "#BFA58A", "#8C7B6A", "#A3B18A"]
                            color_map = {}
                            for i, l in enumerate(lito_types):
                                color_map[l] = geo_palette.get(l, fallback_colors[i % len(fallback_colors)])

                            # Estima o passo de profundidade para a espessura dos blocos
                            depth_step = df_plot[depth_col].diff().abs().median()
                            if pd.isna(depth_step) or depth_step == 0:
                                depth_step = 0.1524

                            # Curvas numéricas (logs)
                            for i, feature in enumerate(selected_features):
                                fig.add_trace(
                                    go.Scatter(
                                        x=df_plot[feature], 
                                        y=df_plot[depth_col], 
                                        name=feature,
                                        mode='lines',
                                        showlegend=False,
                                        connectgaps=True,
                                        line=dict(width=1)
                                    ), 
                                    row=1, col=i+1
                                )
                                fig.update_xaxes(title_text=feature, row=1, col=i+1, side="top")
                                
                            # Coluna de litologia em blocos horizontais
                            fig.add_trace(
                                go.Bar(
                                    y=df_plot[depth_col],
                                    x=[1] * len(df_plot),
                                    orientation='h',
                                    width=depth_step * 1.05,
                                    marker=dict(
                                        color=[color_map[l] for l in df_plot['Litologia_Predita']],
                                        line=dict(width=0)
                                    ),
                                    hovertext=df_plot['Litologia_Predita'],
                                    hoverinfo='y+text',
                                    name='Litologia',
                                    showlegend=False
                                ),
                                row=1, col=num_tracks
                            )
                            
                            # Traços fictícios apenas para montar a legenda de cores
                            for lito in lito_types:
                                fig.add_trace(
                                    go.Scatter(
                                        x=[None], y=[None], mode='markers',
                                        marker=dict(color=color_map[lito], symbol='square', size=15),
                                        name=lito
                                    ),
                                    row=1, col=num_tracks
                                )

                            # Oculta a escala numérica da coluna de litologia
                            fig.update_xaxes(
                                title_text="",
                                showticklabels=False,
                                range=[0, 1],
                                row=1,
                                col=num_tracks,
                                side="top"
                            )
                            
                            fig.update_yaxes(title_text=f"Profundidade ({depth_col})", autorange="reversed", row=1, col=1)
                            fig.update_layout(
                                height=700,
                                showlegend=True,
                                legend=dict(
                                    title="Tipos de Rocha",
                                    orientation="v",
                                    yanchor="top",
                                    y=1,
                                    xanchor="left",
                                    x=1.02,
                                    tracegroupgap=4
                                ),
                                margin=dict(t=60, b=20, l=50, r=140),
                                plot_bgcolor="white",
                                bargap=0
                            )
                            fig.update_xaxes(showline=True, linewidth=1, linecolor='lightgrey', gridcolor='whitesmoke')
                            fig.update_yaxes(showline=True, linewidth=1, linecolor='lightgrey', gridcolor='whitesmoke')
                            
                            st.plotly_chart(fig, use_container_width=True)
                            
                        # Exportação dos resultados
                        st.markdown("### 4. Exportação")
                        
                        output = BytesIO()
                        with pd.ExcelWriter(output, engine='openpyxl') as writer:
                            df.to_excel(writer, index=False, sheet_name='Resultados')
                        processed_data = output.getvalue()
                        
                        st.download_button(
                            label="📥 Baixar Resultados (.xlsx)",
                            data=processed_data,
                            file_name="litologias_classificadas.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                
    except Exception as e:
        st.error(f"Erro ao processar o arquivo: {e}")
else:
    st.info("Aguardando upload do arquivo Excel...")
    
    # Cartão de placeholder quando não há arquivo enviado
    st.markdown("""
        <div class="card" style="text-align: center; color: #94a3b8; padding: 4rem 2rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📊</div>
            <h3 style="color: #64748b;">Nenhum dado para analisar</h3>
            <p>Faça o upload de um arquivo para começar a classificação litológica com Machine Learning.</p>
        </div>
    """, unsafe_allow_html=True)
