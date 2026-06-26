import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.express as px

st.set_page_config(page_title="Clustering", page_icon="🎨", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv('data/gempa_sumatera_clean.csv')
    df['time'] = pd.to_datetime(df['time'], format='mixed', utc=True)
    return df

df = load_data()

st.title("🎨 Analisis Clustering K-Means")
st.markdown("Pengelompokan zona seismik aktif menggunakan algoritma **K-Means (K=3)**")

# Nama dan warna cluster
cluster_info = {
    0: {'nama': 'Zona Dalam', 'warna': 'blue', 'desc': 'Gempa kedalaman >100km'},
    1: {'nama': 'Zona Dangkal Utara', 'warna': 'red', 'desc': 'Megathrust Aceh-Sumut'},
    2: {'nama': 'Zona Dangkal Selatan', 'warna': 'green', 'desc': 'Megathrust Mentawai'}
}

# Metrik per cluster
st.markdown("### 📊 Statistik Per Cluster")
cols = st.columns(3)
for i, col in enumerate(cols):
    cluster_data = df[df['cluster'] == i]
    with col:
        st.markdown(f"**{cluster_info[i]['nama']}**")
        st.metric("Jumlah Gempa", f"{len(cluster_data):,}")
        st.metric("Avg Magnitudo", f"M{cluster_data['mag'].mean():.2f}")
        st.metric("Avg Kedalaman", f"{cluster_data['depth'].mean():.1f} km")

st.divider()

# Peta clustering
st.markdown("### 🗺️ Peta Zona Seismik")

# Filter tahun
year_filter = st.slider(
    "Filter Tahun",
    min_value=int(df['year'].min()),
    max_value=int(df['year'].max()),
    value=(2010, 2024)
)

df_filtered = df[
    (df['year'] >= year_filter[0]) &
    (df['year'] <= year_filter[1])
]

m = folium.Map(location=[0, 101], zoom_start=5)

for _, row in df_filtered.iterrows():
    info = cluster_info[row['cluster']]
    folium.CircleMarker(
        location=[row['latitude'], row['longitude']],
        radius=4,
        color=info['warna'],
        fill=True,
        fill_color=info['warna'],
        fill_opacity=0.6,
        popup=folium.Popup(
            f"""
            <b>Cluster: {info['nama']}</b><br>
            <b>Tanggal:</b> {row['date']}<br>
            <b>Magnitudo:</b> M{row['mag']}<br>
            <b>Kedalaman:</b> {row['depth']} km<br>
            <b>Lokasi:</b> {row['place']}
            """,
            max_width=250
        )
    ).add_to(m)

# Legend
legend_html = """
<div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
     background-color: white; padding: 10px; border-radius: 8px;
     border: 2px solid grey; font-size: 12px; color: black;">
    <b>Cluster Zona Seismik</b><br>
    <i style="background:blue;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Zona Dalam<br>
    <i style="background:red;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Zona Dangkal Utara<br>
    <i style="background:green;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Zona Dangkal Selatan
</div>
"""


m.get_root().html.add_child(folium.Element(legend_html))

st_folium(m, width=None, height=1000, returned_objects=[], key="peta_cluster")

st.divider()

# Karakteristik cluster
st.markdown("### 📋 Karakteristik Tiap Cluster")
cluster_summary = df.groupby('cluster').agg(
    Jumlah=('mag', 'count'),
    Avg_Magnitudo=('mag', 'mean'),
    Avg_Kedalaman=('depth', 'mean'),
    Avg_Latitude=('latitude', 'mean'),
    Avg_Longitude=('longitude', 'mean')
).round(2).reset_index()
cluster_summary['Cluster'] = cluster_summary['cluster'].map(
    {0: 'Zona Dalam', 1: 'Zona Dangkal Utara', 2: 'Zona Dangkal Selatan'}
)
st.dataframe(cluster_summary.drop('cluster', axis=1), use_container_width=True)