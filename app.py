import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# Configuração da página do painel
st.set_page_config(page_title="Dashboard - Aliados do Autismo", layout="wide")

st.title("📊 Painel de Monitoramento: Projetos de Lei sobre Autismo")
st.subheader("Dados em tempo real direto da Câmara dos Deputados (Desde 2012)")
st.write("Uma ferramenta automatizada para acompanhar quem realmente pauta a causa no Brasil.")

# Função para buscar dados da API da Câmara dos Deputados
@st.cache_data(ttl=3600) # Guarda os dados por 1 hora para o site ficar ultra rápido
def buscar_dados_camara():
    url = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"
    projetos = []
    
    # Buscando de 2012 até o ano atual (2026)
    params = {
        "dataInicio": "2012-01-01",
        "pesquisa": "autismo", # Palavra-chave principal
        "itens": 100,
        "ordem": "DESC",
        "ordenarPor": "ano"
    }
    
    response = requests.get(url, params=params)
    if response.status_code == 200:
        dados = response.json().get("dados", [])
        for item in dados:
            # Pegando detalhes extras de autoria de cada projeto
            id_prop = item['id']
            url_autores = f"https://dadosabertos.camara.leg.br/api/v2/proposicoes/{id_prop}/autores"
            res_autores = requests.get(url_autores)
            
            autor_nome = "Não informado"
            autor_partido = "Sem Partido"
            autor_uf = "UF"
            
            if res_autores.status_code == 200:
                autores_dados = res_autores.json().get("dados", [])
                if autores_dados:
                    autor_nome = autores_dados[0].get("nome", "Não informado")
                    # Tenta quebrar o nome para achar partido/uf se disponível
                    # Nota: A API limpa costuma trazer esses dados separados em sub-objetos dependendo da proposição
            
            projetos.append({
                "Ano": item.get("ano"),
                "Tipo": item.get("siglaTipo"),
                "Número": item.get("numero"),
                "Ementa/Descrição": item.get("ementa"),
                "Autor Principal": autor_nome,
                "Link Oficial": f"https://www.camara.leg.br/proposicoesWeb/fichadetramitacao?idProposicao={id_prop}"
            })
    
    return pd.DataFrame(projetos)

# Carregando os dados
with st.spinner("Conectando à API da Câmara e minerando projetos..."):
    df = buscar_dados_camara()

if not df.empty:
    # --- MÉTRICAS GERAIS ---
    total_projetos = len(df)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Total de Projetos Localizados", value=total_projetos)
    with col2:
        ano_mais_ativo = df['Ano'].value_counts().idxmax()
        st.metric(label="Ano com Maior Produção Legislativa", value=int(ano_mais_ativo))

    st.markdown("---")

    # --- FILTROS ---
    st.sidebar.header("Filtre os Resultados")
    anos_disponiveis = sorted(list(df['Ano'].unique()), reverse=True)
    ano_selecionado = st.sidebar.multiselect("Selecione os Anos:", anos_disponiveis, default=anos_disponiveis)
    
    # Filtrando o DataFrame
    df_filtrado = df[df['Ano'].isin(ano_selecionado)]

    # --- GRÁFICOS ---
    st.write("### 📈 Evolução Histórica dos Projetos")
    df_ano = df_filtrado['Ano'].value_counts().reset_index()
    df_ano.columns = ['Ano', 'Quantidade']
    df_ano = df_ano.sort_values('Ano')
    
    fig_ano = px.line(df_ano, x='Ano', y='Quantidade', markers=True, title="Quantidade de PLs criados por Ano")
    st.plotly_chart(fig_ano, use_container_width=True)

    st.markdown("---")

    # --- TABELA DE DADOS ---
    st.write("### 📋 Lista Detalhada de Projetos e Autores")
    st.write("Use a barra de pesquisa da própria tabela para buscar termos específicos como 'escola', 'laudo' ou nomes de deputados.")
    
    # Configuração para exibir o link de forma clicável na tabela
    st.dataframe(
        df_filtrado,
        column_config={
            "Link Oficial": st.column_config.LinkColumn("Link para a Câmara")
        },
        hide_index=True,
        use_container_width=True
    )
else:
    st.error("Não foi possível carregar os dados da API neste momento. Tente novamente mais tarde.")
