import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Peta Gempa", page_icon="🗺️", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv('data/gempa_sumatera_clean.csv')
    df['time'] = pd.to_datetime(df['time'], format='mixed', utc=True)
    return df

df = load_data()

st.title("🗺️ Peta Sebaran Gempa Bumi")

# Sidebar filter
st.sidebar.header("🔍 Filter Data")

year_range = st.sidebar.slider(
    "Rentang Tahun",
    min_value=int(df['year'].min()),
    max_value=int(df['year'].max()),
    value=(2010, 2024)
)

mag_range = st.sidebar.slider(
    "Rentang Magnitudo",
    min_value=float(df['mag'].min()),
    max_value=float(df['mag'].max()),
    value=(4.0, 7.8)
)

depth_options = st.sidebar.multiselect(
    "Kategori Kedalaman",
    options=df['depth_kategori'].unique().tolist(),
    default=df['depth_kategori'].unique().tolist()
)

# Filter data
df_filtered = df[
    (df['year'] >= year_range[0]) &
    (df['year'] <= year_range[1]) &
    (df['mag'] >= mag_range[0]) &
    (df['mag'] <= mag_range[1]) &
    (df['depth_kategori'].isin(depth_options))
]

st.markdown(f"**Menampilkan {len(df_filtered):,} gempa** dari {year_range[0]} hingga {year_range[1]}")

# Warna berdasarkan kategori magnitudo
def get_color(mag_kategori):
    colors = {
        'Minor (4.0-4.9)': 'green',
        'Moderate (5.0-5.9)': 'orange',
        'Strong (6.0-6.9)': 'red',
        'Major (7.0+)': 'darkred'
    }
    return colors.get(mag_kategori, 'blue')

# Buat peta
m = folium.Map(location=[0, 101], zoom_start=5)

# Sample maksimal 1000 titik agar tidak berat
sample_df = df_filtered.sample(min(1000, len(df_filtered)), random_state=42)

for _, row in sample_df.iterrows():
    folium.CircleMarker(
        location=[row['latitude'], row['longitude']],
        radius=5 + (row['mag'] - 4) * 1.5,
        color=get_color(row['mag_kategori']),
        fill=True,
        fill_color=get_color(row['mag_kategori']),
        fill_opacity=0.7,
        popup=folium.Popup(
            f"""
            <b>📍 {row['place']}</b><br>
            <b>Tanggal:</b> {row['date']}<br>
            <b>Magnitudo:</b> M{row['mag']}<br>
            <b>Kedalaman:</b> {row['depth']} km<br>
            <b>Kategori:</b> {row['mag_kategori']}
            """,
            max_width=250
        )
    ).add_to(m)

# Legend
legend_html = """
<div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
     background-color: white; padding: 10px; border-radius: 8px;
     border: 2px solid grey; font-size: 12px; color: black;">
    <b>Kategori Magnitudo</b><br>
    <i style="background:green;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Minor (4.0-4.9)<br>
    <i style="background:orange;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Moderate (5.0-5.9)<br>
    <i style="background:red;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Strong (6.0-6.9)<br>
    <i style="background:darkred;width:12px;height:12px;display:inline-block;border-radius:50%;"></i> Major (7.0+)
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))

st_folium(
    m,
    width=None,
    height=1000,
    returned_objects=[],
    key="peta_gempa"
)