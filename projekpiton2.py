import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Komposisi Generasi per Provinsi", layout="wide")

@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df

df = load_data("Data_kependudukan_2025_rapi.csv")

gen_map = {
    "Post_Generasi_Z_Jumlah": "Post Generasi Z",
    "Generasi_Z_Jumlah": "Generasi Z",
    "Milenial_Jumlah": "Milenial",
    "Generasi_X_Jumlah": "Generasi X",
    "Baby_Boomer_Jumlah": "Baby Boomer",
    "Pre_Boomer_Jumlah": "Pre Boomer",
}
gen_cols = list(gen_map.keys())
gen_labels = list(gen_map.values())

# Kecualikan baris agregat 'INDONESIA' saat merangking provinsi
df_prov = df[df["Provinsi"].str.strip().str.upper() != "INDONESIA"].copy()
df_prov[gen_cols] = df_prov[gen_cols].apply(pd.to_numeric, errors="coerce").fillna(0)
df_prov["Total_Penduduk"] = df_prov[gen_cols].sum(axis=1)

st.title("Visualisasi Komposisi Generasi per Provinsi (2025)")

# Sidebar kontrol interaktif (default tetap 10 provinsi terbesar & viridis)
top_n = st.sidebar.slider("Jumlah provinsi terbesar", min_value=5, max_value=20, value=10)
cmap_name = st.sidebar.selectbox("Colormap", ["viridis", "plasma", "cividis", "magma"], index=0)
tampilkan_tabel = st.sidebar.checkbox("Tampilkan tabel persentase & jumlah", value=False)

top_df = df_prov.sort_values("Total_Penduduk", ascending=False).head(top_n).copy()

pct_cols = []
for col in gen_cols:
    pcol = f"{col}_pct"
    top_df[pcol] = np.where(
        top_df["Total_Penduduk"] > 0,
        top_df[col] / top_df["Total_Penduduk"] * 100,
        0.0,
    )
    pct_cols.append(pcol)

# Balik urutan agar peringkat #1 berada di paling atas pada bar horizontal
plot_df = top_df.iloc[::-1].copy()

cmap = plt.get_cmap(cmap_name)
colors = [cmap(v) for v in np.linspace(0.0, 0.98, len(gen_labels))]

fig, ax = plt.subplots(figsize=(10, 6))
left = np.zeros(len(plot_df))

for pcol, label, color in zip(pct_cols, gen_labels, colors):
    vals = plot_df[pcol].values
    ax.barh(
        plot_df["Provinsi"],
        vals,
        left=left,
        height=0.55,
        label=label,
        color=color,
        edgecolor="none",
    )
    left += vals

ax.set_xlim(0, 103)
ax.set_xlabel("Persentase penduduk (%)")
ax.set_title(f"Komposisi Generasi di {top_n} Provinsi Terbesar, 2025")
ax.legend(
    title="Generasi",
    bbox_to_anchor=(1.02, 1),
    loc="upper left",
    frameon=True,
)
plt.tight_layout()

st.pyplot(fig)

if tampilkan_tabel:
    st.subheader("Rincian Persentase (%)")
    tabel_pct = top_df[["Provinsi", "Total_Penduduk"] + pct_cols].copy()
    tabel_pct.columns = ["Provinsi", "Total Penduduk"] + [f"{lbl} (%)" for lbl in gen_labels]
    st.dataframe(tabel_pct.round(2), use_container_width=True, hide_index=True)