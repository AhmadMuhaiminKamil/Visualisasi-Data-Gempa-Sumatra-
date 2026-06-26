import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.express as px

st.set_page_config(page_title="Anomali", page_icon="⚠️", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv('data/gempa_sumatera_clean.csv')
    df['time'] = pd.to_datetime(df['time'], format='mixed', utc=True)
    return df

df = load_data()

st.title("⚠️ Deteksi Anomali Seismik")
st.markdown("Deteksi gempa anomali menggunakan **Isolation Forest** (contamination=5%)")

# Metrik
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Gempa Normal", f"{(df['is_anomaly']==False).sum():,}")
with col2:
    st.metric("Total Anomali", f"{df['is_anomaly'].sum():,}")
with col3:
    st.metric("Persentase Anomali", f"{df['is_anomaly'].mean()*100:.2f}%")

st.divider()

# Peta anomali
st.markdown("### 🗺️ Peta Deteksi Anomali")

m = folium.Map(location=[0, 101], zoom_start=5)

# Gempa normal (abu-abu kecil)
for _, row in df[df['is_anomaly'] == False].iterrows():
    folium.CircleMarker(
        location=[row['latitude'], row['longitude']],
        radius=3,
        color='gray',
        fill=True,
        fill_color='gray',
        fill_opacity=0.3
    ).add_to(m)

# Gempa anomali (merah besar)
for _, row in df[df['is_anomaly'] == True].iterrows():
    folium.CircleMarker(
        location=[row['latitude'], row['longitude']],
        radius=8,
        color='red',
        fill=True,
        fill_color='red',
        fill_opacity=0.8,
        popup=folium.Popup(
            f"""
            <b>⚠️ ANOMALI</b><br>
            <b>Tanggal:</b> {row['date']}<br>
            <b>Magnitudo:</b> M{row['mag']}<br>
            <b>Kedalaman:</b> {row['depth']} km<br>
            <b>Anomaly Score:</b> {row['anomaly_score']:.4f}<br>
            <b>Lokasi:</b> {row['place']}
            """,
            max_width=250
        )
    ).add_to(m)

legend_html = """
<div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
     background-color: white; padding: 10px; border-radius: 8px;
     border: 2px solid grey; font-size: 12px; color: black;">
    <b>Deteksi Anomali Seismik</b><br>
    <i style="background:gray;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Normal<br>
    <i style="background:red;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> ⚠️ Anomali
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))

st_folium(m, width=None, height=1000, returned_objects=[], key="peta_cluster")

st.divider()

# Tabel anomali teratas
st.markdown("### 📋 Daftar Gempa Anomali (Diurutkan Magnitudo)")
anomali_df = df[df['is_anomaly'] == True][
    ['date', 'mag', 'depth', 'mag_kategori', 'depth_kategori', 'anomaly_score', 'place']
].sort_values('mag', ascending=False).reset_index(drop=True)
anomali_df.index += 1
st.dataframe(anomali_df, use_container_width=True)

st.divider()

# Chart anomali per tahun
st.markdown("### 📊 Tren Anomali per Tahun")
anomali_yearly = df[df['is_anomaly'] == True].groupby('year').size().reset_index(name='jumlah')
fig = px.bar(
    anomali_yearly, x='year', y='jumlah',
    color='jumlah',
    color_continuous_scale='Reds',
    labels={'year': 'Tahun', 'jumlah': 'Jumlah Anomali'},
    title='Jumlah Gempa Anomali per Tahun'
)
st.plotly_chart(fig, use_container_width=True)