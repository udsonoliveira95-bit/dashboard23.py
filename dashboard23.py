import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pytrends.request import TrendReq
from datetime import datetime

# Configuração da página
st.set_page_config(
    page_title="Tendências em Tempo Real - Brasil",
    page_icon="📈",
    layout="wide"
)

st.title("📊 Monitor de Tendências do Google (Brasil)")
st.caption("Atualiza automaticamente a cada 40 minutos — dados do Google Trends")

# Função para coletar as tendências (cache com tempo de vida de 40 minutos)
@st.cache_data(ttl=2400)  # 2400 segundos = 40 minutos
def coletar_tendencias(qtd=100):
    pytrends = TrendReq(hl='pt-BR', tz=180)
    tendencias = pytrends.trending_searches(pn='brazil')
    termos = tendencias.head(qtd).iloc[:, 0].tolist()
    pytrends.build_payload(termos, timeframe='now 3-d')
    dados = pytrends.interest_over_time()
    return termos, dados

try:
    termos, dados = coletar_tendencias()

    # Exibir lista de tendências
    st.subheader("🔝 Principais tendências do momento")
    st.write(pd.DataFrame({"Tópicos": termos}))

    st.divider()

    # Exibir gráfico
    st.subheader("📊 Interesse ao longo do tempo")

    if not dados.empty:
        dados.drop(columns='isPartial', inplace=True, errors='ignore')
        fig, ax = plt.subplots(figsize=(10, 5))
        dados.plot(ax=ax)
        plt.title("Interesse dos termos nas últimas 72h")
        plt.xlabel("Data")
        plt.ylabel("Nível de interesse")
        st.pyplot(fig)
    else:
        st.warning("Sem dados suficientes para exibir o gráfico agora.")

except Exception as e:
    st.error(f"Erro ao coletar dados: {e}")

st.caption(f"📅 Última atualização: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
