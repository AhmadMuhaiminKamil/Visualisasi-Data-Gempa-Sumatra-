import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Beranda", page_icon="🏠", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv('data/gempa_sumatera_clean.csv')
    df['time'] = pd.to_datetime(df['time'], format='mixed', utc=True)
    df['date'] = pd.to_datetime(df['date'])
    return df

df = load_data()

st.title("🏠 Beranda")
st.markdown("### Ringkasan Data Gempa Bumi Sumatera 2010–2024")

# Statistik ringkas
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Gempa", f"{len(df):,}")
with col2:
    st.metric("Magnitudo Tertinggi", f"M{df['mag'].max()}")
with col3:
    st.metric("Kedalaman Maks", f"{df['depth'].max():.0f} km")
with col4:
    st.metric("Total Anomali", f"{df['is_anomaly'].sum()}")

st.divider()

# Frekuensi per tahun
st.markdown("### 📊 Frekuensi Gempa per Tahun")
yearly = df.groupby('year').size().reset_index(name='jumlah')
fig1 = px.bar(
    yearly, x='year', y='jumlah',
    color='jumlah',
    color_continuous_scale='Reds',
    labels={'year': 'Tahun', 'jumlah': 'Jumlah Gempa'},
    title='Jumlah Kejadian Gempa per Tahun'
)
fig1.update_layout(showlegend=False)
st.plotly_chart(fig1, use_container_width=True)

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📊 Proporsi Kategori Magnitudo")
    mag_dist = df['mag_kategori'].value_counts().reset_index()
    mag_dist.columns = ['Kategori', 'Jumlah']
    fig2 = px.pie(
        mag_dist,
        names='Kategori',
        values='Jumlah',
        color_discrete_sequence=px.colors.sequential.RdBu,
    )
    fig2.update_traces(
    pull=[0.02, 0.05, 0.08, 0.08],
    textposition='auto',
    textinfo='percent',
    hovertemplate='<b>%{label}</b><br>Jumlah: %{value:,}<br>Persentase: %{percent}<extra></extra>',
)
    fig2.update_layout(
    showlegend=True,
    legend=dict(orientation='h', yanchor='bottom', y=-0.3, xanchor='center', x=0.5),
    height=420,
    margin=dict(t=40, b=80, l=80, r=80)
)
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    st.markdown("### 📊 Distribusi Kategori Kedalaman")
    depth_dist = df['depth_kategori'].value_counts().reset_index()
    depth_dist.columns = ['Kategori', 'Jumlah']
    fig3 = px.pie(
        depth_dist,
        names='Kategori',
        values='Jumlah',
        color_discrete_sequence=px.colors.sequential.Greens,
    )
    fig3.update_traces(
        pull=[0.02, 0.05, 0.08],
        textposition='outside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Jumlah: %{value:,}<br>Persentase: %{percent}<extra></extra>',
    )
    fig3.update_layout(
        showlegend=False,
        height=380,
        margin=dict(t=20, b=20, l=40, r=40)
    )
    st.plotly_chart(fig3, use_container_width=True)

st.divider()

# Tabel statistik
st.markdown("### 📋 Statistik Deskriptif")
st.dataframe(
    df[['mag', 'depth', 'latitude', 'longitude']].describe().round(2),
    use_container_width=True
)