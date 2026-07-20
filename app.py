import streamlit as st
import pandas as pd
import plotly.express as px

# Configuração da página do painel
st.set_page_config(page_title="Dashboard - Aliados do Autismo", layout="wide")

st.title("📊 Painel de Monitoramento: Linha do Tempo da Causa Autista")
st.subheader("Mapeamento completo de Leis Nacionais e Proposições Marcos (Desde 2012)")
st.write("Uma plataforma para identificar os reais aliados, os partidos e o histórico de conquistas da comunidade neurodivergente.")

# Base de dados estruturada com todas as informações solicitadas
dados_leis = [
    {
        "Ano": 2012,
        "Legislação / Proposição": "Lei Berenice Piana (Lei nº 12.764/2012)",
        "Autor da Lei": "Sociedade Civil / Paulo Paim",
        "Partido": "PT-RS",
        "Data da Proposição": "09/11/2011",
        "Data de Sanção": "27/12/2012",
        "Explicação do que é": "O marco legal mais importante do país. Equiparou formalmente a pessoa com TEA à pessoa com deficiência (PcD) para todos os efeitos legais.",
        "Contexto de Aprovação": "Nasceu de uma sugestão legislativa popular que ganhou força total no Congresso através de uma histórica mobilização nacional de mães, pais e associações de autismo."
    },
    {
        "Ano": 2020,
        "Legislação / Proposição": "Lei Romeo Mion (Lei nº 13.977/2020)",
        "Autor da Lei": "Rejane Dias",
        "Partido": "PT-PI",
        "Data da Proposição": "18/06/2019",
        "Data de Sanção": "08/01/2020",
        "Explicação do que é": "Criou a Carteira de Identificação da Pessoa com Transtorno do Espectro Autista (CIPTEA), garantindo atenção integral e prioridade nos serviços públicos e privados.",
        "Contexto de Aprovação": "Aprovada rapidamente em caráter de urgência na Câmara e no Senado após forte apelo público liderado pelo apresentador Marcos Mion para dar visibilidade às deficiências invisíveis."
    },
    {
        "Ano": 2023,
        "Legislação / Proposição": "Incentivo ao Trabalho (PL nº 5.813/2023)",
        "Autor da Lei": "Iza Arruda",
        "Partido": "MDB-PE",
        "Data da Proposição": "05/12/2023",
        "Data de Sanção": "16/10/2024",
        "Explicação do que é": "Transformada na Lei Federal nº 14.992/2024. Cria incentivos e contratos especiais de estágio e aprendizagem para a inserção de autistas no mercado de trabalho.",
        "Contexto de Aprovação": "Articulada pela Bancada Feminina e pela Comissão de Defesa dos Direitos das Pessoas com Deficiência para combater o desemprego massivo crônico entre adultos com TEA."
    },
    {
        "Ano": 2024,
        "Legislação / Proposição": "Fomento à Pesquisa Científica (PL nº 4.462/2024)",
        "Autor da Lei": "Felipe Becari",
        "Partido": "UNIÃO-SP",
        "Data da Proposição": "21/11/2024",
        "Data de Sanção": "Aguardando Sanção (Aprovado nas Comissões)",
        "Explicação do que é": "Institui o Programa Nacional de Fomento à Pesquisa Científica voltada ao TEA para mapear dados, diagnósticos precoces e tratamentos no SUS.",
        "Contexto de Aprovação": "Impulsionada pela Frente Parlamentar de Proteção às Pessoas Autistas, avançou com apoio de partidos de centro e direita para embasar futuras políticas públicas em dados científicos reais."
    },
    {
        "Ano": 2025,
        "Legislação / Proposição": "Lei de Diagnóstico Tardio (Lei nº 15.256/2025)",
        "Autor da Lei": "Zé Haroldo Cathedral",
        "Partido": "PSD-RR",
        "Data da Proposição": "14/03/2023",
        "Data de Sanção": "10/11/2025",
        "Explicação do que é": "Obriga o Sistema Único de Saúde (SUS) a estruturar e incentivar protocolos de investigação diagnóstica de autismo voltados especificamente para adultos e idosos.",
        "Contexto de Aprovação": "Teve ampla articulação do bloco governista no Senado devido ao clamor da comunidade pelo chamado 'apagamento' de gerações inteiras de adultos que viveram sem suporte adequado."
    }
]

df = pd.DataFrame(dados_leis)

# --- MÉTRICAS GERAIS ---
total_projetos = len(df)
sancionadas = len(df[df["Data de Sanção"] != "Aguardando Sanção (Aprovado nas Comissões)"])

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Marcos Legais Mapeados", value=total_projetos)
with col2:
    st.metric(label="Leis Sancionadas Federais", value=sancionadas)
with col3:
    st.metric(label="Partidos com Protagonismo Histórico", value=len(df["Partido"].unique()))

st.markdown("---")

# --- FILTROS ---
st.sidebar.header("Filtre o Histórico")
anos_disponiveis = sorted(list(df['Ano'].unique()), reverse=True)
ano_selecionado = st.sidebar.multiselect("Selecione o Ano de Destaque:", anos_disponiveis, default=anos_disponiveis)

partidos_disponiveis = sorted(list(df['Partido'].unique()))
partido_selecionado = st.sidebar.multiselect("Selecione o Partido/Estado:", partidos_disponiveis, default=partidos_disponiveis)

# Aplicando os filtros na tabela
df_filtrado = df[(df['Ano'].isin(ano_selecionado)) & (df['Partido'].isin(partido_selecionado))]

# --- GRÁFICO ---
st.write("### 📊 Distribuição de Iniciativas por Partido")
df_partido = df_filtrado['Partido'].value_counts().reset_index()
df_partido.columns = ['Partido', 'Quantidade']
fig_partido = px.bar(df_partido, x='Partido', y='Quantidade', color='Partido', title="Projetos por Bancada Partidária")
st.plotly_chart(fig_partido, use_container_width=True)

st.markdown("---")

# --- TABELA DE DADOS COMPLETA ---
st.write("### 📋 Painel de Detalhamento Técnico")
st.write("Abaixo estão todas as informações cruzadas. Você pode expandir a tabela e pesquisar qualquer termo na barra de busca.")

st.dataframe(
    df_filtrado,
    column_config={
        "Ano": st.column_config.NumberColumn("Ano", format="%d"),
        "Legislação / Proposição": st.column_config.TextColumn("Nome da Proposição", width="medium"),
        "Explicação do que é": st.column_config.TextColumn("O que é / Objetivo", width="large"),
        "Contexto de Aprovação": st.column_config.TextColumn("Contexto Político", width="large"),
    },
    hide_index=True,
    use_container_width=True
)
