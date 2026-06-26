import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="Forecasting", page_icon="📈", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv('data/gempa_sumatera_clean.csv')
    df['time'] = pd.to_datetime(df['time'], format='mixed', utc=True)
    return df

@st.cache_data
def load_forecast():
    return pd.read_csv('data/forecast_gempa.csv')

df = load_data()
forecast_df = load_forecast()

st.title("📈 Forecasting Aktivitas Seismik")
st.markdown("Prediksi frekuensi gempa menggunakan model **ARIMA(2,1,2)**")

# Metrik evaluasi
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Model", "ARIMA(2,1,2)")
with col2:
    st.metric("MAE", "6.42")
with col3:
    st.metric("RMSE", "7.47")

st.divider()

# Agregasi data aktual per bulan
df['year_month'] = pd.to_datetime(df['time']).dt.to_period('M').dt.to_timestamp()
monthly_actual = df.groupby('year_month').size().reset_index(name='count')

# Plot gabungan aktual + forecast
st.markdown("### 📊 Data Aktual vs Forecast 2025")

fig = go.Figure()

# Data aktual
fig.add_trace(go.Scatter(
    x=monthly_actual['year_month'],
    y=monthly_actual['count'],
    mode='lines',
    name='Data Aktual',
    line=dict(color='steelblue', width=1.5)
))

# Forecast 2025
forecast_df['Bulan'] = pd.to_datetime(forecast_df['Bulan'])
fig.add_trace(go.Scatter(
    x=forecast_df['Bulan'],
    y=forecast_df['Prediksi Jumlah Gempa'],
    mode='lines+markers',
    name='Forecast 2025',
    line=dict(color='red', width=2, dash='dash'),
    marker=dict(size=8)
))

fig.update_layout(
    title='Frekuensi Gempa per Bulan & Prediksi 2025',
    xaxis_title='Tahun',
    yaxis_title='Jumlah Gempa per Bulan',
    legend=dict(x=0, y=1),
    hovermode='x unified',
    height=500
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

col1, col2 = st.columns(2)

with col1:
    # Tabel forecast
    st.markdown("### 📋 Tabel Prediksi 2025")
    forecast_display = forecast_df.copy()
    forecast_display['Bulan'] = forecast_display['Bulan'].dt.strftime('%B %Y')
    forecast_display.index = range(1, len(forecast_display) + 1)
    st.dataframe(forecast_display, use_container_width=True)

with col2:
    # Bar chart forecast
    st.markdown("### 📊 Prediksi per Bulan 2025")
    fig2 = px.bar(
        forecast_df,
        x=forecast_df['Bulan'].dt.strftime('%b'),
        y='Prediksi Jumlah Gempa',
        color='Prediksi Jumlah Gempa',
        color_continuous_scale='Reds',
        labels={'x': 'Bulan', 'Prediksi Jumlah Gempa': 'Prediksi Gempa'},
        title='Prediksi Frekuensi Gempa Tiap Bulan 2025'
    )
    st.plotly_chart(fig2, use_container_width=True)