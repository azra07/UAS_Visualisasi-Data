from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN & GAYA VISUAL
# ==============================================================================
st.set_page_config(
    page_title="Dashboard Okupansi & Pendapatan Properti Kost",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .main-header {
            background: linear-gradient(135deg, #1E3A5F 0%, #0F766E 100%);
            padding: 1.5rem 2rem;
            border-radius: 14px;
            color: #FFFFFF;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.14);
        }
        .main-header h1 {
            margin: 0;
            font-size: 1.85rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.3px;
        }
        .main-header p {
            margin: 0.45rem 0 0 0;
            font-size: 0.95rem;
            color: #E2E8F0;
        }
        .badge-row {
            margin-top: 0.75rem;
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        .badge {
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.25);
            color: #FFFFFF;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 500;
        }
        div[data-testid="stMetric"] {
            background-color: rgba(148, 163, 184, 0.08);
            border: 1px solid rgba(148, 163, 184, 0.22);
            padding: 0.85rem 1rem;
            border-radius: 12px;
        }
        .ins-box {
            background-color: rgba(15, 118, 110, 0.07);
            border-left: 4px solid #0F766E;
            padding: 0.85rem 1.05rem;
            border-radius: 10px;
            margin: 0.5rem 0 0.9rem 0;
            font-size: 0.91rem;
            line-height: 1.5;
        }
        .ins-box.navy {
            background-color: rgba(30, 58, 95, 0.08);
            border-left-color: #1E3A5F;
        }
        .ins-box.amber {
            background-color: rgba(217, 119, 6, 0.08);
            border-left-color: #D97706;
        }
        .ins-box.coral {
            background-color: rgba(220, 38, 38, 0.07);
            border-left-color: #DC2626;
        }
        .ins-badge {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.4px;
            padding: 0.14rem 0.5rem;
            border-radius: 999px;
            margin-right: 0.45rem;
            background: rgba(15, 118, 110, 0.16);
            color: #0F766E;
        }
        .ins-box.navy .ins-badge { background: rgba(30, 58, 95, 0.16); color: #1E3A5F; }
        .ins-box.amber .ins-badge { background: rgba(217, 119, 6, 0.18); color: #B45309; }
        .ins-box.coral .ins-badge { background: rgba(220, 38, 38, 0.16); color: #B91C1C; }
        .ins-head {
            font-weight: 700;
            font-size: 0.95rem;
            margin-bottom: 0.3rem;
        }
        .ins-action {
            margin-top: 0.35rem;
            font-size: 0.87rem;
            opacity: 0.92;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

PALETTE = {
    "navy": "#1E3A5F",
    "teal": "#0F766E",
    "sky": "#0284C7",
    "amber": "#D97706",
    "coral": "#DC2626",
    "emerald": "#059669",
    "slate": "#64748B",
    "purple": "#7C3AED",
}

BULAN_ORDER = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]

BULAN_SHORT = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
    7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
}

COST_LABELS = {
    "Listrik_Pln": "Listrik PLN",
    "Air_Pdam": "Air PDAM",
    "Wifi": "Wi-Fi",
    "Sampah": "Sampah",
    "Jaga_Malam": "Jaga Malam",
    "Gas": "Gas",
    "Tv_Kabel": "TV Kabel",
    "Servis_Ac": "Servis AC",
    "Gaji_Petugas_Kebersihan": "Gaji Kebersihan",
    "Bahan_Alat_Kebersihan": "Bahan Kebersihan",
    "Perawatan_Dan_Perbaikan": "Perawatan & Perbaikan",
    "Galon_Air_Minum": "Galon Air Minum",
}


# ==============================================================================
# FUNGSI FORMAT RUPIAH & ANGKA
# ==============================================================================
def fmt_rp(val: float, short: bool = False) -> str:
    if pd.isna(val):
        return "Rp 0"
    neg = val < 0
    v = abs(val)
    prefix = "-Rp " if neg else "Rp "
    if short:
        if v >= 1_000_000_000:
            return f"{prefix}{v / 1_000_000_000:,.2f} M".replace(",", "X").replace(".", ",").replace("X", ".")
        if v >= 1_000_000:
            return f"{prefix}{v / 1_000_000:,.1f} jt".replace(",", "X").replace(".", ",").replace("X", ".")
        if v >= 1_000:
            return f"{prefix}{v / 1_000:,.0f} rb".replace(",", ".")
    return f"{prefix}{v:,.0f}".replace(",", ".")


def fmt_int(val: float) -> str:
    if pd.isna(val):
        return "0"
    return f"{int(round(val)):,}".replace(",", ".")


def style_fig(fig: go.Figure, height: int = 390, legend_top: bool = True) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=50, b=25),
        hovermode="x unified" if fig.layout.xaxis.type != "category" else "closest",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Segoe UI, sans-serif", size=12),
    )
    if legend_top:
        fig.update_layout(
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                title_text="",
            )
        )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(148, 163, 184, 0.18)")
    return fig


def render_insight(badge: str, title: str, body: str, action: str, variant: str = "teal") -> None:
    cls = f"ins-box {variant}" if variant != "teal" else "ins-box"
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="ins-head"><span class="ins-badge">{badge}</span>{title}</div>
            <div>{body}</div>
            <div class="ins-action"><b>Rekomendasi (Now What):</b> {action}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# LOAD & PREPROCESS DATA
# ==============================================================================
@st.cache_data
def load_data():
    base_dir = Path(__file__).resolve().parent
    tx_path = base_dir / "Dataset_Kost_Clean_Transform.csv"
    ops_path = base_dir / "Dataset" / "Biaya operasional kost.xlsx"

    if not tx_path.exists():
        # Fallback jika file CSV dipindahkan ke dalam folder Dataset
        alt_tx = base_dir / "Dataset" / "Dataset_Kost_Clean_Transform.csv"
        tx_path = alt_tx if alt_tx.exists() else tx_path

    df = pd.read_csv(tx_path, sep=";")

    # Parsing tanggal
    df["Tanggal_Masuk_DT"] = pd.to_datetime(df["Tanggal Masuk"], dayfirst=True, errors="coerce")
    df["Tanggal_Keluar_DT"] = pd.to_datetime(df["Tanggal Keluar"], dayfirst=True, errors="coerce")

    # Feature tambahan untuk analitik dashboard
    df["Status_AC_Label"] = df["Status_ac"].map({"Ya": "AC", "Tidak": "Non-AC"}).fillna(df["Status_ac"])
    df["Revenue_per_m2"] = np.where(df["Luas_kamar_m2"] > 0, df["Tagihan"] / df["Luas_kamar_m2"], 0)
    df["Revenue_per_Hari"] = np.where(df["Durasi_Hari"] > 0, df["Tagihan"] / df["Durasi_Hari"], 0)
    df["Status_Kapasitas"] = np.select(
        [
            df["Jumlah Penghuni"] > df["Kapasitas"],
            df["Jumlah Penghuni"] == df["Kapasitas"],
        ],
        ["Overcapacity", "Optimal"],
        default="Under-capacity",
    )

    # Estimasi tarif standar & selisih
    df["Estimasi_Tarif_Standar"] = np.where(
        df["Tipe_Sewa"] == "Bulanan",
        df["Tarif_bulanan"] + np.maximum(df["Jumlah Penghuni"] - 1, 0) * df["Biaya tambah penghuni"],
        df["Tarif_harian"] * df["Durasi_Hari"],
    )

    # Load biaya operasional
    ops_df = None
    if ops_path.exists():
        ops_df = pd.read_excel(ops_path)
        cost_cols = [c for c in ops_df.columns if c in COST_LABELS]
        ops_df["Total_Biaya"] = ops_df[cost_cols].sum(axis=1)
        ops_df["Tahun_Bulan"] = (
            ops_df["Tahun"].astype(int).astype(str)
            + "-"
            + ops_df["Bulan"].astype(int).astype(str).str.zfill(2)
        )
        ops_df["Nama_Bulan"] = ops_df["Bulan"].map(BULAN_SHORT)

    return df, ops_df


try:
    df_raw, ops_raw = load_data()
except Exception as exc:
    st.error(f"Gagal memuat dataset: {exc}")
    st.stop()


# ==============================================================================
# SIDEBAR FILTER INTERAKTIF
# ==============================================================================
with st.sidebar:
    st.markdown("## 🎛️ Filter Dashboard")
    st.caption("Sesuaikan filter di bawah untuk mengeksplorasi kinerja properti kost.")

    all_years = sorted(df_raw["Tahun_Masuk"].dropna().unique().tolist())
    sel_years = st.multiselect(
        "📅 Tahun Masuk",
        options=all_years,
        default=all_years,
        help="Catatan: Data tahun 2026 mencakup Januari–Juni (6 bulan).",
    )

    all_blocks = sorted(df_raw["Blok"].dropna().unique().tolist())
    sel_blocks = st.multiselect("🏢 Blok Kamar", options=all_blocks, default=all_blocks)

    all_ac = ["AC", "Non-AC"]
    sel_ac = st.multiselect("❄️ Fasilitas AC", options=all_ac, default=all_ac)

    all_sewa = ["Bulanan", "Harian", "Mingguan"]
    sel_sewa = st.multiselect("⏱️ Tipe Sewa", options=all_sewa, default=all_sewa)

    all_seg = sorted(df_raw["Segmentasi_Wilayah"].dropna().unique().tolist())
    sel_seg = st.multiselect("🗺️ Segmentasi Wilayah", options=all_seg, default=all_seg)

    st.divider()
    st.markdown("### 🛡️ Audit Kualitas Data")
    exclude_dup = st.checkbox(
        "Sembunyikan Duplikat Kandidat (20 baris)",
        value=False,
        help="Menyaring 20 baris yang ditandai Duplikat_Kandidat = True pada proses cleaning.",
    )

    st.divider()
    st.markdown(
        """
        **Profil Proyek VISDAT**
        - **Objek:** Properti Kost (26 Kamar)
        - **Periode:** Jan 2019 – Jun 2026
        - **Penulis:** Putri Fatima Az'hara
        - **NIM:** `2410817120001`
        """
    )

# Terapkan filter
df = df_raw[
    df_raw["Tahun_Masuk"].isin(sel_years)
    & df_raw["Blok"].isin(sel_blocks)
    & df_raw["Status_AC_Label"].isin(sel_ac)
    & df_raw["Tipe_Sewa"].isin(sel_sewa)
    & df_raw["Segmentasi_Wilayah"].isin(sel_seg)
].copy()

if exclude_dup and "Duplikat_Kandidat" in df.columns:
    df = df[~df["Duplikat_Kandidat"]].copy()

if df.empty:
    st.warning("⚠️ Tidak ada data yang cocok dengan kombinasi filter Anda. Silakan pilih minimal satu opsi pada setiap filter.")
    st.stop()

# Filter biaya operasional berdasarkan tahun yang dipilih
ops = ops_raw[ops_raw["Tahun"].isin(sel_years)].copy() if ops_raw is not None else None
is_full_property_scope = (
    set(sel_blocks) == set(all_blocks)
    and set(sel_ac) == set(all_ac)
    and set(sel_sewa) == set(all_sewa)
    and set(sel_seg) == set(all_seg)
)


# ==============================================================================
# HEADER BANNER
# ==============================================================================
periode_min = df["Tahun_Bulan"].min()
periode_max = df["Tahun_Bulan"].max()
jml_kamar_aktif = df["Nomor kamar"].nunique()

st.markdown(
    f"""
    <div class="main-header">
        <h1>🏠 Dashboard Okupansi & Pendapatan Properti Kost</h1>
        <p>Evaluasi Tingkat Hunian, Produktivitas Ruang, Demografi Penghuni, dan Profitabilitas Operasional (2019–2026)</p>
        <div class="badge-row">
            <span class="badge">📅 Periode: {periode_min} s/d {periode_max}</span>
            <span class="badge">📊 {fmt_int(len(df))} Transaksi Aktif</span>
            <span class="badge">🛏️ {jml_kamar_aktif} dari 26 Kamar</span>
            <span class="badge">🎓 UAS Visualisasi Data — Putri Fatima Az'hara</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# HITUNG KPI UTAMA
# ==============================================================================
total_revenue = df["Tagihan"].sum()
total_tx = len(df)
total_penghuni = df["Jumlah Penghuni"].sum()
avg_durasi = df["Durasi_Hari"].mean()
avg_rev_m2 = df["Revenue_per_m2"].mean()

# Estimasi tingkat okupansi kamar-hari
# Hitung total hari tersedia berdasarkan jumlah kamar dalam ruang lingkup blok/AC terpilih * jumlah bulan aktif * 30.4 hari
scope_rooms = df_raw[
    df_raw["Blok"].isin(sel_blocks) & df_raw["Status_AC_Label"].isin(sel_ac)
]["Nomor kamar"].nunique()
active_months = df["Tahun_Bulan"].nunique()
total_room_days_occupied = df["Durasi_Hari"].sum()
total_room_days_available = max(scope_rooms * active_months * 30.4, 1)
est_occupancy_pct = min((total_room_days_occupied / total_room_days_available) * 100, 100.0)

total_ops = ops["Total_Biaya"].sum() if ops is not None and not ops.empty else np.nan
net_profit = total_revenue - total_ops if pd.notna(total_ops) else np.nan
profit_margin = (net_profit / total_revenue * 100) if pd.notna(net_profit) and total_revenue > 0 else np.nan

# Baris KPI
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric(
    "💰 Pendapatan Kotor",
    fmt_rp(total_revenue, short=True),
    f"Avg {fmt_rp(total_revenue / total_tx, short=True)} / transaksi",
)
k2.metric(
    "🧾 Total Transaksi",
    fmt_int(total_tx),
    f"{fmt_int(total_penghuni)} total penghuni",
)
k3.metric(
    "🛏️ Estimasi Okupansi",
    f"{est_occupancy_pct:.1f}%",
    f"Rata-rata huni {avg_durasi:.1f} hari",
)
if ops is not None and not ops.empty and is_full_property_scope:
    k4.metric(
        "🧾 Biaya Operasional",
        fmt_rp(total_ops, short=True),
        f"Avg {fmt_rp(total_ops / len(ops), short=True)} / bulan",
    )
    k5.metric(
        "📈 Laba Bersih (Net Profit)",
        fmt_rp(net_profit, short=True),
        f"Margin {profit_margin:.1f}%",
    )
else:
    k4.metric(
        "📐 Produktivitas Ruang",
        f"{fmt_rp(avg_rev_m2)}/m²",
        "Rata-rata per transaksi",
    )
    overcap_pct = (df["Melebihi_Kapasitas"].sum() / total_tx) * 100
    k5.metric(
        "⚠️ Rasio Overcapacity",
        f"{overcap_pct:.1f}%",
        f"{fmt_int(df['Melebihi_Kapasitas'].sum())} transaksi",
    )

if not is_full_property_scope:
    st.info(
        "ℹ️ Filter segmen (Blok/AC/Tipe Sewa/Wilayah) sedang aktif — KPI & grafik transaksi menyesuaikan segmen terpilih, "
        "sedangkan data Biaya Operasional pada Tab Keuangan tetap dihitung di tingkat seluruh properti per tahun terpilih."
    )


# ==============================================================================
# NAVIGASI TAB UTAMA (6 TAB FOKUS + INSIGHT INLINE DI SETIAP TAB)
# ==============================================================================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "📈 Tren & Musiman",
        "🛏️ Kamar & Fasilitas",
        "🗺️ Demografi & Sewa",
        "🧩 Kapasitas Kamar",
        "💰 Keuangan & Biaya",
        "🛡️ Audit & Explorer",
    ]
)


# ==============================================================================
# TAB 1: RINGKASAN & TREN
# ==============================================================================
with tab1:
    st.subheader("Tren Pendapatan & Tingkat Hunian (2019–2026)")

    # 1. Tren Bulanan (Dual Axis)
    monthly = (
        df.groupby("Tahun_Bulan", as_index=False)
        .agg(
            Pendapatan=("Tagihan", "sum"),
            Transaksi=("No", "count"),
            Rata_Durasi=("Durasi_Hari", "mean"),
        )
        .sort_values("Tahun_Bulan")
    )

    fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
    fig_trend.add_trace(
        go.Bar(
            x=monthly["Tahun_Bulan"],
            y=monthly["Pendapatan"],
            name="Pendapatan (Rp)",
            marker_color=PALETTE["teal"],
            opacity=0.78,
            hovertemplate="<b>%{x}</b><br>Pendapatan: Rp %{y:,.0f}<extra></extra>",
        ),
        secondary_y=False,
    )
    fig_trend.add_trace(
        go.Scatter(
            x=monthly["Tahun_Bulan"],
            y=monthly["Transaksi"],
            name="Jumlah Transaksi",
            mode="lines+markers",
            line=dict(color=PALETTE["amber"], width=2.4),
            marker=dict(size=5),
            hovertemplate="<b>%{x}</b><br>Transaksi: %{y} sewa<extra></extra>",
        ),
        secondary_y=True,
    )
    fig_trend.update_layout(title="1. Tren Bulanan Pendapatan Kotor & Jumlah Transaksi")
    fig_trend.update_yaxes(title_text="Pendapatan (Rp)", secondary_y=False)
    fig_trend.update_yaxes(title_text="Jumlah Transaksi", secondary_y=True, showgrid=False)
    st.plotly_chart(style_fig(fig_trend, height=400), width="stretch")

    c1, c2 = st.columns([1.05, 1.15])

    # 2. Perbandingan Tahunan
    with c1:
        yearly = (
            df.groupby("Tahun_Masuk", as_index=False)
            .agg(
                Pendapatan=("Tagihan", "sum"),
                Transaksi=("No", "count"),
                Bulan_Aktif=("Bulan_Masuk", "nunique"),
            )
            .sort_values("Tahun_Masuk")
        )
        yearly["Tahun_Label"] = yearly.apply(
            lambda r: f"{int(r['Tahun_Masuk'])}*" if r["Bulan_Aktif"] < 12 else str(int(r["Tahun_Masuk"])),
            axis=1,
        )
        yearly["Pendapatan_Juta"] = yearly["Pendapatan"] / 1_000_000

        fig_yr = go.Figure()
        colors_yr = [
            PALETTE["amber"] if p == yearly["Pendapatan"].max() else PALETTE["navy"]
            for p in yearly["Pendapatan"]
        ]
        fig_yr.add_trace(
            go.Bar(
                x=yearly["Tahun_Label"],
                y=yearly["Pendapatan_Juta"],
                marker_color=colors_yr,
                text=yearly["Pendapatan_Juta"].map(lambda x: f"Rp {x:.1f} jt"),
                textposition="outside",
                customdata=np.stack([yearly["Transaksi"], yearly["Bulan_Aktif"]], axis=-1),
                hovertemplate=(
                    "<b>Tahun %{x}</b><br>"
                    "Pendapatan: Rp %{y:.2f} juta<br>"
                    "Transaksi: %{customdata[0]}<br>"
                    "Cakupan: %{customdata[1]} bulan<extra></extra>"
                ),
            )
        )
        fig_yr.update_layout(
            title="2. Total Pendapatan per Tahun (*2026 = Jan–Jun)",
            yaxis_title="Pendapatan (Juta Rp)",
            xaxis_title="Tahun",
            showlegend=False,
        )
        fig_yr.update_yaxes(range=[0, yearly["Pendapatan_Juta"].max() * 1.18])
        st.plotly_chart(style_fig(fig_yr, height=380, legend_top=False), width="stretch")

    # 3. Heatmap Musiman (Bulan x Tahun)
    with c2:
        heat_metric = st.radio(
            "Metrik Heatmap Musiman:",
            options=["Pendapatan (Juta Rp)", "Jumlah Transaksi"],
            horizontal=True,
            key="heat_metric",
        )
        if heat_metric == "Pendapatan (Juta Rp)":
            piv = df.pivot_table(
                index="Tahun_Masuk",
                columns="Bulan_Masuk",
                values="Tagihan",
                aggfunc="sum",
                fill_value=0,
            ) / 1_000_000
            text_tpl = "%{z:.1f}"
            cb_title = "Juta Rp"
        else:
            piv = df.pivot_table(
                index="Tahun_Masuk",
                columns="Bulan_Masuk",
                values="No",
                aggfunc="count",
                fill_value=0,
            )
            text_tpl = "%{z:.0f}"
            cb_title = "Transaksi"

        piv = piv.reindex(columns=range(1, 13), fill_value=0)
        piv.columns = [BULAN_SHORT[m] for m in piv.columns]

        fig_heat = go.Figure(
            data=go.Heatmap(
                z=piv.values,
                x=piv.columns,
                y=piv.index.astype(str),
                colorscale="Tealgrn",
                texttemplate=text_tpl,
                textfont={"size": 10},
                colorbar=dict(title=cb_title),
                hovertemplate="Tahun %{y} — %{x}<br>Nilai: %{z:.1f}<extra></extra>",
            )
        )
        fig_heat.update_layout(
            title=f"3. Pola Musiman: {heat_metric} (Bulan × Tahun)",
            xaxis_title="Bulan",
            yaxis_title="Tahun",
            yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(style_fig(fig_heat, height=340, legend_top=False), width="stretch")

    # Inline Insights Tab 1 (2 Insight dinamis)
    best_yr_row = yearly.loc[yearly["Pendapatan"].idxmax()]
    first_yr_row = yearly.iloc[0]
    growth_to_peak = (
        (best_yr_row["Pendapatan"] - first_yr_row["Pendapatan"]) / first_yr_row["Pendapatan"] * 100
        if first_yr_row["Pendapatan"] > 0 else 0
    )
    best_m_row = monthly.loc[monthly["Pendapatan"].idxmax()]
    worst_m_row = monthly.loc[monthly["Pendapatan"].idxmin()]

    m_avg_rev = df.groupby("Bulan_Masuk")["Tagihan"].sum() / df.groupby("Bulan_Masuk")["Tahun_Masuk"].nunique()
    peak_m_idx = int(m_avg_rev.idxmax())
    low_m_idx = int(m_avg_rev.idxmin())
    seasonal_gap = (
        (m_avg_rev.max() - m_avg_rev.min()) / m_avg_rev.min() * 100
        if m_avg_rev.min() > 0 else 0
    )

    ins1_col1, ins1_col2 = st.columns(2)
    with ins1_col1:
        render_insight(
            "Insight 1 • Tren Pertumbuhan",
            f"Puncak Pendapatan di {int(best_yr_row['Tahun_Masuk'])} ({fmt_rp(best_yr_row['Pendapatan'], short=True)})",
            f"Pendapatan mencapai rekor tertinggi pada <b>{int(best_yr_row['Tahun_Masuk'])}</b> "
            f"(<b>{fmt_int(best_yr_row['Transaksi'])} transaksi</b>, naik <b>+{growth_to_peak:.1f}%</b> dibanding tahun awal "
            f"{int(first_yr_row['Tahun_Masuk'])}), dengan puncak bulanan pada <b>{best_m_row['Tahun_Bulan']}</b> "
            f"(<b>{fmt_rp(best_m_row['Pendapatan'], short=True)}</b>). Permintaan hunian terbukti kuat dan bertumbuh.",
            "Pertahankan kesiapan kamar sebelum periode puncak dan lakukan evaluasi tarif berkala agar pertumbuhan permintaan sejalan dengan laba.",
            variant="navy",
        )
    with ins1_col2:
        render_insight(
            "Insight 2 • Pola Musiman",
            f"Gap Musiman {seasonal_gap:.1f}% antara {BULAN_ORDER[peak_m_idx - 1]} vs {BULAN_ORDER[low_m_idx - 1]}",
            f"Rata-rata pendapatan tertinggi terjadi di <b>{BULAN_ORDER[peak_m_idx - 1]}</b> "
            f"(<b>{fmt_rp(m_avg_rev.max(), short=True)}/bln</b>), sedangkan terendah di <b>{BULAN_ORDER[low_m_idx - 1]}</b> "
            f"(<b>{fmt_rp(m_avg_rev.min(), short=True)}/bln</b>; titik terendah historis <b>{worst_m_row['Tahun_Bulan']}</b>: "
            f"{fmt_rp(worst_m_row['Pendapatan'], short=True)}).",
            f"Jadwalkan promo diskon masuk dan perawatan besar menjelang periode sepi ({BULAN_ORDER[low_m_idx - 1]}) untuk menjaga okupansi tetap stabil.",
            variant="amber",
        )


# ==============================================================================
# TAB 2: PERFORMA KAMAR, BLOK & FASILITAS
# ==============================================================================
with tab2:
    st.subheader("Analisis Performa Blok, Fasilitas AC & Produktivitas Ruang")

    col_a, col_b = st.columns(2)

    # 4. Pendapatan & Transaksi per Blok dan Status AC
    with col_a:
        blok_ac = (
            df.groupby(["Blok", "Status_AC_Label"], as_index=False)
            .agg(Pendapatan=("Tagihan", "sum"), Transaksi=("No", "count"))
        )
        blok_ac["Pendapatan_Juta"] = blok_ac["Pendapatan"] / 1_000_000

        fig_blok = px.bar(
            blok_ac,
            x="Blok",
            y="Pendapatan_Juta",
            color="Status_AC_Label",
            barmode="group",
            text=blok_ac["Pendapatan_Juta"].map(lambda x: f"Rp {x:.0f} jt"),
            color_discrete_map={"AC": PALETTE["navy"], "Non-AC": PALETTE["teal"]},
            title="4. Pendapatan per Blok berdasarkan Fasilitas AC",
            labels={"Pendapatan_Juta": "Pendapatan (Juta Rp)", "Status_AC_Label": "Fasilitas"},
            hover_data={"Transaksi": True, "Pendapatan_Juta": ":.2f"},
        )
        fig_blok.update_traces(textposition="outside")
        fig_blok.update_yaxes(range=[0, blok_ac["Pendapatan_Juta"].max() * 1.18])
        st.plotly_chart(style_fig(fig_blok, height=390), width="stretch")

    # 5. Perbandingan AC vs Non-AC (Volume Transaksi vs Pendapatan)
    with col_b:
        ac_comp = (
            df.groupby("Status_AC_Label", as_index=False)
            .agg(
                Pendapatan=("Tagihan", "sum"),
                Transaksi=("No", "count"),
                Avg_Tagihan=("Tagihan", "mean"),
                Avg_Rev_m2=("Revenue_per_m2", "mean"),
            )
        )
        ac_comp["Share_Transaksi"] = ac_comp["Transaksi"] / ac_comp["Transaksi"].sum() * 100
        ac_comp["Share_Pendapatan"] = ac_comp["Pendapatan"] / ac_comp["Pendapatan"].sum() * 100

        fig_ac_share = go.Figure()
        fig_ac_share.add_trace(
            go.Bar(
                name="Porsi Transaksi (%)",
                x=ac_comp["Status_AC_Label"],
                y=ac_comp["Share_Transaksi"],
                marker_color=PALETTE["sky"],
                text=ac_comp["Share_Transaksi"].map(lambda x: f"{x:.1f}%"),
                textposition="outside",
            )
        )
        fig_ac_share.add_trace(
            go.Bar(
                name="Porsi Pendapatan (%)",
                x=ac_comp["Status_AC_Label"],
                y=ac_comp["Share_Pendapatan"],
                marker_color=PALETTE["amber"],
                text=ac_comp["Share_Pendapatan"].map(lambda x: f"{x:.1f}%"),
                textposition="outside",
            )
        )
        fig_ac_share.update_layout(
            barmode="group",
            title="5. Kontras Porsi Transaksi vs Kontribusi Pendapatan (AC vs Non-AC)",
            yaxis_title="Persentase (%)",
            yaxis=dict(range=[0, 80]),
        )
        st.plotly_chart(style_fig(fig_ac_share, height=390), width="stretch")

    # 6. Produktivitas Ruang (Revenue per m2) & Peta Performa 26 Kamar
    room_perf = (
        df.groupby(["Nomor kamar", "Nama_kamar", "Blok", "Status_AC_Label", "Luas_kamar_m2", "Kapasitas"], as_index=False)
        .agg(
            Total_Pendapatan=("Tagihan", "sum"),
            Transaksi=("No", "count"),
            Total_Hari=("Durasi_Hari", "sum"),
            Avg_Rev_m2=("Revenue_per_m2", "mean"),
            Overcap_Count=("Melebihi_Kapasitas", "sum"),
        )
        .sort_values("Total_Pendapatan", ascending=True)
    )
    room_perf["Total_Rev_per_m2_Juta"] = (room_perf["Total_Pendapatan"] / room_perf["Luas_kamar_m2"]) / 1_000_000
    room_perf["Pendapatan_Juta"] = room_perf["Total_Pendapatan"] / 1_000_000

    c_r1, c_r2 = st.columns([1.15, 1.0])

    with c_r1:
        room_sorted = room_perf.sort_values("Total_Rev_per_m2_Juta", ascending=True)
        avg_total_m2 = room_sorted["Total_Rev_per_m2_Juta"].mean()
        fig_m2 = px.bar(
            room_sorted,
            x="Total_Rev_per_m2_Juta",
            y="Nomor kamar",
            color="Status_AC_Label",
            orientation="h",
            color_discrete_map={"AC": PALETTE["navy"], "Non-AC": PALETTE["teal"]},
            title="6. Produktivitas Ruang: Akumulasi Pendapatan per m² (26 Kamar)",
            labels={
                "Total_Rev_per_m2_Juta": "Pendapatan Akumulasi / m² (Juta Rp)",
                "Nomor kamar": "Kode Kamar",
                "Status_AC_Label": "Fasilitas",
            },
            hover_data=["Blok", "Luas_kamar_m2", "Transaksi", "Pendapatan_Juta"],
        )
        fig_m2.add_vline(
            x=avg_total_m2,
            line_dash="dash",
            line_color=PALETTE["amber"],
            annotation_text=f"Rata-rata: Rp {avg_total_m2:.1f} jt/m²",
            annotation_position="top right",
        )
        st.plotly_chart(style_fig(fig_m2, height=560), width="stretch")

    with c_r2:
        fig_scatter = px.scatter(
            room_perf,
            x="Transaksi",
            y="Pendapatan_Juta",
            size="Luas_kamar_m2",
            color="Blok",
            symbol="Status_AC_Label",
            text="Nomor kamar",
            color_discrete_map={
                "Lantai 2": PALETTE["navy"],
                "Bawah": PALETTE["amber"],
                "Rumah sebelah": PALETTE["teal"],
            },
            title="7. Pemetaan Kamar: Frekuensi Sewa vs Total Pendapatan",
            labels={
                "Transaksi": "Jumlah Transaksi Sewa",
                "Pendapatan_Juta": "Total Pendapatan (Juta Rp)",
                "Luas_kamar_m2": "Luas (m²)",
            },
        )
        fig_scatter.update_traces(textposition="top center", textfont=dict(size=9))
        st.plotly_chart(style_fig(fig_scatter, height=560), width="stretch")

    # Inline Insights Tab 2 (2 Insight dinamis)
    ac_units = df_raw[df_raw["Status_AC_Label"] == "AC"]["Nomor kamar"].nunique()
    tot_units = max(df_raw["Nomor kamar"].nunique(), 1)
    ac_df = df[df["Status_AC_Label"] == "AC"]
    ac_tx_share = (len(ac_df) / total_tx * 100) if total_tx > 0 else 0
    ac_rev_share = (ac_df["Tagihan"].sum() / total_revenue * 100) if total_revenue > 0 else 0

    top_rm = room_perf.loc[room_perf["Total_Rev_per_m2_Juta"].idxmax()]
    bot_rm = room_perf.loc[room_perf["Total_Rev_per_m2_Juta"].idxmin()]
    rm_ratio = (
        top_rm["Total_Rev_per_m2_Juta"] / bot_rm["Total_Rev_per_m2_Juta"]
        if bot_rm["Total_Rev_per_m2_Juta"] > 0 else 1.0
    )

    ins2_col1, ins2_col2 = st.columns(2)
    with ins2_col1:
        render_insight(
            "Insight 3 • Dominasi Kamar AC",
            f"Hanya {ac_units/tot_units*100:.1f}% Unit (AC) Menyumbang {ac_rev_share:.1f}% Pendapatan",
            f"Meski kamar AC hanya berjumlah <b>{ac_units} dari {tot_units} kamar</b> dengan <b>{ac_tx_share:.1f}%</b> volume transaksi, "
            f"kontribusi pendapatannya mencapai <b>{ac_rev_share:.1f}%</b> (<b>{fmt_rp(ac_df['Tagihan'].sum(), short=True)}</b>) "
            f"karena tarif AC hampir 2× lipat Non-AC.",
            "Prioritaskan preventive maintenance unit AC agar bebas downtime dan konversi bertahap kamar Non-AC terlaris di Lantai 2 & Rumah Sebelah menjadi AC.",
            variant="navy",
        )
    with ins2_col2:
        render_insight(
            "Insight 4 • Kesenjangan Ruang",
            f"Produktivitas Kamar {top_rm['Nomor kamar']} ({top_rm['Total_Rev_per_m2_Juta']:.2f} jt/m²) = {rm_ratio:.1f}× Kamar {bot_rm['Nomor kamar']}",
            f"Kamar paling produktif adalah <b>{top_rm['Nomor kamar']} ({top_rm['Status_AC_Label']})</b> sebesar "
            f"<b>Rp {top_rm['Total_Rev_per_m2_Juta']:.2f} jt/m²</b>, berbanding jauh dengan kamar terendah "
            f"<b>{bot_rm['Nomor kamar']} ({bot_rm['Status_AC_Label']})</b> sebesar <b>Rp {bot_rm['Total_Rev_per_m2_Juta']:.2f} jt/m²</b>.",
            f"Audit kondisi fisik dan daya tarik kamar kuadran bawah (seperti {bot_rm['Nomor kamar']}) untuk renovasi ringan atau upgrade fasilitas.",
            variant="teal",
        )

    with st.expander("📋 Lihat Tabel Ringkas Performa Semua Kamar"):
        t_room = room_perf.sort_values("Total_Pendapatan", ascending=False)[
            [
                "Nomor kamar", "Nama_kamar", "Blok", "Status_AC_Label",
                "Luas_kamar_m2", "Kapasitas", "Transaksi", "Total_Hari",
                "Total_Pendapatan", "Avg_Rev_m2", "Overcap_Count",
            ]
        ].copy()
        t_room["Total_Pendapatan"] = t_room["Total_Pendapatan"].map(fmt_rp)
        t_room["Avg_Rev_m2"] = t_room["Avg_Rev_m2"].map(lambda x: f"{fmt_rp(x)}/m²")
        st.dataframe(t_room, width="stretch", hide_index=True)


# ==============================================================================
# TAB 3: DEMOGRAFI & TIPE SEWA
# ==============================================================================
with tab3:
    st.subheader("Sebaran Geografis Penghuni & Preferensi Tipe Sewa")

    g1, g2 = st.columns([1.2, 1.0])

    # 8. Top 12 Provinsi Asal
    with g1:
        top_prov = (
            df.groupby("Provinsi_Asal", as_index=False)
            .agg(Transaksi=("No", "count"), Pendapatan=("Tagihan", "sum"))
            .sort_values("Transaksi", ascending=False)
            .head(12)
            .sort_values("Transaksi", ascending=True)
        )
        top_prov["Pct"] = top_prov["Transaksi"] / len(df) * 100
        fig_prov = px.bar(
            top_prov,
            x="Transaksi",
            y="Provinsi_Asal",
            orientation="h",
            text=top_prov.apply(lambda r: f"{int(r['Transaksi'])} ({r['Pct']:.1f}%)", axis=1),
            color="Transaksi",
            color_continuous_scale="Teal",
            title="8. Top 12 Provinsi Asal Penghuni",
            labels={"Transaksi": "Jumlah Transaksi", "Provinsi_Asal": "Provinsi"},
        )
        fig_prov.update_traces(textposition="outside")
        fig_prov.update_layout(coloraxis_showscale=False)
        fig_prov.update_xaxes(range=[0, top_prov["Transaksi"].max() * 1.24])
        st.plotly_chart(style_fig(fig_prov, height=430, legend_top=False), width="stretch")

    # 9. Sunburst Segmentasi Wilayah -> Pulau Asal
    with g2:
        geo_tree = (
            df.groupby(["Segmentasi_Wilayah", "Pulau_Asal"], as_index=False)
            .agg(Transaksi=("No", "count"), Pendapatan=("Tagihan", "sum"))
        )
        fig_sun = px.sunburst(
            geo_tree,
            path=["Segmentasi_Wilayah", "Pulau_Asal"],
            values="Transaksi",
            color="Segmentasi_Wilayah",
            color_discrete_map={
                "Luar Kalsel": PALETTE["navy"],
                "Lokal Kalsel": PALETTE["amber"],
                "Tidak Teridentifikasi": PALETTE["slate"],
            },
            title="9. Hirarki Segmentasi Wilayah & Pulau Asal",
        )
        fig_sun.update_traces(textinfo="label+percent parent")
        st.plotly_chart(style_fig(fig_sun, height=430, legend_top=False), width="stretch")

    # 10. Tipe Sewa: Transaksi vs Pendapatan + Insight cards samping-sampingan
    s_col1, s_col2 = st.columns([1.25, 1.0])
    with s_col1:
        sewa_df = (
            df.groupby("Tipe_Sewa", as_index=False)
            .agg(Transaksi=("No", "count"), Pendapatan=("Tagihan", "sum"), Avg_Durasi=("Durasi_Hari", "mean"))
        )
        sewa_df["Porsi_Transaksi"] = sewa_df["Transaksi"] / sewa_df["Transaksi"].sum() * 100
        sewa_df["Porsi_Pendapatan"] = sewa_df["Pendapatan"] / sewa_df["Pendapatan"].sum() * 100

        fig_sewa = go.Figure()
        fig_sewa.add_trace(
            go.Bar(
                name="Porsi Transaksi (%)",
                x=sewa_df["Tipe_Sewa"],
                y=sewa_df["Porsi_Transaksi"],
                marker_color=PALETTE["teal"],
                text=sewa_df["Porsi_Transaksi"].map(lambda x: f"{x:.1f}%"),
                textposition="outside",
            )
        )
        fig_sewa.add_trace(
            go.Bar(
                name="Porsi Pendapatan (%)",
                x=sewa_df["Tipe_Sewa"],
                y=sewa_df["Porsi_Pendapatan"],
                marker_color=PALETTE["navy"],
                text=sewa_df["Porsi_Pendapatan"].map(lambda x: f"{x:.1f}%"),
                textposition="outside",
            )
        )
        fig_sewa.update_layout(
            barmode="group",
            title="10. Tipe Sewa: Porsi Transaksi vs Kontribusi Pendapatan",
            yaxis_title="Persentase (%)",
            yaxis=dict(range=[0, 114]),
        )
        st.plotly_chart(style_fig(fig_sewa, height=380), width="stretch")

    with s_col2:
        luar_pct = (df["Segmentasi_Wilayah"].eq("Luar Kalsel").sum() / total_tx * 100) if total_tx > 0 else 0
        jawa_pct = (df["Pulau_Asal"].eq("Jawa").sum() / total_tx * 100) if total_tx > 0 else 0
        top_p_name = df["Provinsi_Asal"].value_counts().idxmax()
        top_p_cnt = int(df["Provinsi_Asal"].value_counts().max())

        bul_df = df[df["Tipe_Sewa"] == "Bulanan"]
        bul_tx_pct = (len(bul_df) / total_tx * 100) if total_tx > 0 else 0
        bul_rev_pct = (bul_df["Tagihan"].sum() / total_revenue * 100) if total_revenue > 0 else 0
        uniq_p = max(df["Penghuni_ID"].nunique(), 1)
        rep_p = int((df["Penghuni_ID"].value_counts() > 1).sum())
        rep_pct = rep_p / uniq_p * 100

        render_insight(
            "Insight 5 • Pasar Perantau",
            f"{luar_pct:.1f}% Penghuni Perantau Luar Kalsel ({jawa_pct:.1f}% Pulau Jawa)",
            f"Mayoritas penghuni berasal dari luar daerah dengan provinsi tertinggi <b>{top_p_name}</b> "
            f"(<b>{fmt_int(top_p_cnt)} transaksi</b>), menunjukkan profil utama pekerja proyek dan mahasiswa rantau.",
            "Fokuskan iklan & listing di platform pencari kost online (Mamikos, Google Maps, media sosial) yang mudah ditemukan pendatang luar daerah.",
            variant="teal",
        )
        render_insight(
            "Insight 6 • Stabilitas Sewa & Retensi",
            f"Sewa Bulanan = {bul_rev_pct:.1f}% Pendapatan & {rep_pct:.1f}% Repeat Tenants",
            f"Skema <b>Bulanan</b> mencakup <b>{bul_tx_pct:.1f}%</b> transaksi tetapi menyumbang <b>{bul_rev_pct:.1f}%</b> pendapatan "
            f"(<b>{fmt_rp(bul_df['Tagihan'].sum(), short=True)}</b>), didukung <b>{fmt_int(rep_p)} dari {fmt_int(uniq_p)}</b> penyewa unik yang memperpanjang/kembali menyewa.",
            "Tawarkan diskon paket sewa 3–6 bulan untuk mengunci loyalitas repeat tenants dan menjaga arus kas bulanan tetap stabil.",
            variant="navy",
        )


# ==============================================================================
# TAB 4: UTILISASI & KAPASITAS KAMAR
# ==============================================================================
with tab4:
    st.subheader("Evaluasi Kepatuhan & Utilisasi Kapasitas Kamar per Blok")

    cap_c1, cap_c2 = st.columns(2)

    # 11. Status Kapasitas Kamar per Blok (Jumlah Transaksi)
    with cap_c1:
        cap_df = (
            df.groupby(["Blok", "Status_Kapasitas"], as_index=False)
            .agg(Transaksi=("No", "count"))
        )
        fig_cap = px.bar(
            cap_df,
            x="Blok",
            y="Transaksi",
            color="Status_Kapasitas",
            barmode="stack",
            text="Transaksi",
            color_discrete_map={
                "Optimal": PALETTE["emerald"],
                "Under-capacity": PALETTE["sky"],
                "Overcapacity": PALETTE["coral"],
            },
            title="11. Volume Transaksi per Status Kapasitas di Tiap Blok",
            labels={"Transaksi": "Jumlah Transaksi", "Status_Kapasitas": "Status Kapasitas"},
        )
        fig_cap.update_traces(textposition="inside")
        st.plotly_chart(style_fig(fig_cap, height=390), width="stretch")

    # 12. Proporsi 100% Status Kapasitas per Blok
    with cap_c2:
        cap_pct_df = cap_df.copy()
        cap_pct_df["Persen"] = cap_pct_df.groupby("Blok")["Transaksi"].transform(lambda s: s / s.sum() * 100)
        fig_cap_pct = px.bar(
            cap_pct_df,
            y="Blok",
            x="Persen",
            color="Status_Kapasitas",
            orientation="h",
            barmode="stack",
            text=cap_pct_df["Persen"].map(lambda x: f"{x:.1f}%" if x >= 5 else ""),
            color_discrete_map={
                "Optimal": PALETTE["emerald"],
                "Under-capacity": PALETTE["sky"],
                "Overcapacity": PALETTE["coral"],
            },
            title="12. Proporsi (%) Status Kapasitas Kamar per Blok",
            labels={"Persen": "Persentase (%)", "Status_Kapasitas": "Status Kapasitas"},
        )
        fig_cap_pct.update_traces(textposition="inside")
        fig_cap_pct.update_xaxes(range=[0, 100])
        st.plotly_chart(style_fig(fig_cap_pct, height=390), width="stretch")

    # Inline Insight Tab 4
    overcap_cnt = int(df["Melebihi_Kapasitas"].sum())
    overcap_pct = (overcap_cnt / total_tx * 100) if total_tx > 0 else 0
    undercap_cnt = int((df["Status_Kapasitas"] == "Under-capacity").sum())
    undercap_pct = (undercap_cnt / total_tx * 100) if total_tx > 0 else 0

    bawah_df = df[df["Blok"] == "Bawah"]
    bawah_under_pct = (
        (bawah_df["Status_Kapasitas"] == "Under-capacity").mean() * 100
        if not bawah_df.empty else 0
    )
    over_lt2_rs_pct = (
        df[df["Melebihi_Kapasitas"] & df["Blok"].isin(["Lantai 2", "Rumah sebelah"])].shape[0] / overcap_cnt * 100
        if overcap_cnt > 0 else 0
    )

    render_insight(
        "Insight 7 • Ketimpangan Kapasitas",
        f"{bawah_under_pct:.1f}% Blok Bawah Under-capacity vs {over_lt2_rs_pct:.1f}% Overcapacity di Lt. 2 & Rumah Sebelah",
        f"Secara total terdapat <b>{fmt_int(undercap_cnt)} transaksi ({undercap_pct:.1f}%) Under-capacity</b> dan "
        f"<b>{fmt_int(overcap_cnt)} transaksi ({overcap_pct:.1f}%) Overcapacity</b>. Kamar besar Blok Bawah (kapasitas 3 orang) "
        f"hampir seluruhnya dihuni di bawah kapasitas, sedangkan kepadatan berlebih menumpuk di kamar kecil Lantai 2 & Rumah Sebelah "
        f"yang mempercepat keausan fasilitas serta konsumsi listrik/air.",
        "Buka paket sharing room resmi untuk Blok Bawah agar aset ruang besar termonetisasi optimal, dan tegakkan penagihan Biaya Tambah Penghuni pada setiap kasus overcapacity.",
        variant="amber",
    )


# ==============================================================================
# TAB 5: KEUANGAN & BIAYA OPERASIONAL
# ==============================================================================
with tab5:
    st.subheader("Analisis Profitabilitas: Pendapatan Kotor vs Biaya Operasional")

    if ops is None or ops.empty:
        st.warning("File `Dataset/Biaya operasional kost.xlsx` tidak ditemukan atau tidak memiliki data pada tahun terpilih.")
    else:
        # Hitung pendapatan seluruh properti per tahun & bulan untuk perbandingan apple-to-apple
        rev_all_yr = (
            df_raw[df_raw["Tahun_Masuk"].isin(sel_years)]
            .groupby("Tahun_Masuk", as_index=False)
            .agg(Pendapatan=("Tagihan", "sum"))
            .rename(columns={"Tahun_Masuk": "Tahun"})
        )
        ops_yr = (
            ops.groupby("Tahun", as_index=False)
            .agg(Biaya_Operasional=("Total_Biaya", "sum"), Jumlah_Bulan=("Bulan", "count"))
        )
        fin_yr = pd.merge(rev_all_yr, ops_yr, on="Tahun", how="inner").sort_values("Tahun")
        fin_yr["Laba_Bersih"] = fin_yr["Pendapatan"] - fin_yr["Biaya_Operasional"]
        fin_yr["Margin_Pct"] = np.where(
            fin_yr["Pendapatan"] > 0, fin_yr["Laba_Bersih"] / fin_yr["Pendapatan"] * 100, 0
        )
        fin_yr["Avg_Biaya_Bulanan"] = fin_yr["Biaya_Operasional"] / fin_yr["Jumlah_Bulan"]
        fin_yr["Tahun_Str"] = fin_yr.apply(
            lambda r: f"{int(r['Tahun'])}*" if r["Jumlah_Bulan"] < 12 else str(int(r["Tahun"])),
            axis=1,
        )

        # 12. Pendapatan vs Biaya vs Laba Bersih + Margin
        fig_fin = make_subplots(specs=[[{"secondary_y": True}]])
        fig_fin.add_trace(
            go.Bar(
                name="Pendapatan Kotor",
                x=fin_yr["Tahun_Str"],
                y=fin_yr["Pendapatan"] / 1_000_000,
                marker_color=PALETTE["navy"],
                hovertemplate="<b>%{x}</b><br>Pendapatan: Rp %{y:.1f} jt<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_fin.add_trace(
            go.Bar(
                name="Biaya Operasional",
                x=fin_yr["Tahun_Str"],
                y=fin_yr["Biaya_Operasional"] / 1_000_000,
                marker_color=PALETTE["coral"],
                hovertemplate="<b>%{x}</b><br>Biaya Ops: Rp %{y:.1f} jt<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_fin.add_trace(
            go.Bar(
                name="Laba Bersih",
                x=fin_yr["Tahun_Str"],
                y=fin_yr["Laba_Bersih"] / 1_000_000,
                marker_color=PALETTE["emerald"],
                hovertemplate="<b>%{x}</b><br>Laba Bersih: Rp %{y:.1f} jt<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_fin.add_trace(
            go.Scatter(
                name="Margin Laba (%)",
                x=fin_yr["Tahun_Str"],
                y=fin_yr["Margin_Pct"],
                mode="lines+markers+text",
                text=fin_yr["Margin_Pct"].map(lambda x: f"{x:.1f}%"),
                textposition="top center",
                line=dict(color=PALETTE["amber"], width=3),
                marker=dict(size=8),
                hovertemplate="<b>%{x}</b><br>Margin: %{y:.1f}%<extra></extra>",
            ),
            secondary_y=True,
        )
        fig_fin.update_layout(
            barmode="group",
            title="13. Kinerja Keuangan Tahunan: Pendapatan, Biaya Operasional, Laba Bersih & Margin (*2026 = 6 bln)",
        )
        fig_fin.update_yaxes(title_text="Nilai (Juta Rp)", secondary_y=False)
        fig_fin.update_yaxes(title_text="Margin Laba (%)", secondary_y=True, range=[0, 100], showgrid=False)
        st.plotly_chart(style_fig(fig_fin, height=420), width="stretch")

        f1, f2 = st.columns([1.1, 1.0])

        # 13. Komposisi Komponen Biaya Operasional
        with f1:
            cost_cols = [c for c in ops.columns if c in COST_LABELS]
            cost_sum = (
                ops[cost_cols]
                .sum()
                .reset_index()
                .rename(columns={"index": "Komponen_Raw", 0: "Total"})
            )
            cost_sum["Komponen"] = cost_sum["Komponen_Raw"].map(COST_LABELS)
            cost_sum["Total_Juta"] = cost_sum["Total"] / 1_000_000
            cost_sum["Pct"] = cost_sum["Total"] / cost_sum["Total"].sum() * 100
            cost_sum = cost_sum.sort_values("Total", ascending=True)

            fig_cost = px.bar(
                cost_sum,
                x="Total_Juta",
                y="Komponen",
                orientation="h",
                text=cost_sum.apply(lambda r: f"Rp {r['Total_Juta']:.1f} jt ({r['Pct']:.1f}%)", axis=1),
                color="Total_Juta",
                color_continuous_scale="OrRd",
                title="14. Struktur 12 Komponen Biaya Operasional",
                labels={"Total_Juta": "Total Biaya (Juta Rp)", "Komponen": "Komponen Biaya"},
            )
            fig_cost.update_traces(textposition="outside")
            fig_cost.update_layout(coloraxis_showscale=False)
            fig_cost.update_xaxes(range=[0, cost_sum["Total_Juta"].max() * 1.32])
            st.plotly_chart(style_fig(fig_cost, height=430, legend_top=False), width="stretch")

        # 14. Tren Rata-rata Biaya Bulanan & Arus Kas Bulanan
        with f2:
            rev_all_m = (
                df_raw[df_raw["Tahun_Masuk"].isin(sel_years)]
                .groupby("Tahun_Bulan", as_index=False)
                .agg(Pendapatan=("Tagihan", "sum"))
            )
            fin_m = pd.merge(
                rev_all_m,
                ops[["Tahun_Bulan", "Total_Biaya"]],
                on="Tahun_Bulan",
                how="inner",
            ).sort_values("Tahun_Bulan")
            fin_m["Laba_Bersih"] = fin_m["Pendapatan"] - fin_m["Total_Biaya"]

            fig_cf = go.Figure()
            fig_cf.add_trace(
                go.Scatter(
                    x=fin_m["Tahun_Bulan"],
                    y=fin_m["Pendapatan"] / 1_000_000,
                    name="Pendapatan",
                    mode="lines",
                    line=dict(color=PALETTE["teal"], width=2),
                    fill="tozeroy",
                    fillcolor="rgba(15, 118, 110, 0.12)",
                )
            )
            fig_cf.add_trace(
                go.Scatter(
                    x=fin_m["Tahun_Bulan"],
                    y=fin_m["Total_Biaya"] / 1_000_000,
                    name="Biaya Operasional",
                    mode="lines",
                    line=dict(color=PALETTE["coral"], width=2.2),
                )
            )
            fig_cf.add_trace(
                go.Scatter(
                    x=fin_m["Tahun_Bulan"],
                    y=fin_m["Laba_Bersih"] / 1_000_000,
                    name="Laba Bersih",
                    mode="lines",
                    line=dict(color=PALETTE["navy"], width=2, dash="dot"),
                )
            )
            fig_cf.update_layout(
                title="15. Tren Arus Kas Bulanan (Pendapatan vs Biaya vs Laba)",
                yaxis_title="Nilai (Juta Rp)",
                xaxis_title="Bulan",
            )
            st.plotly_chart(style_fig(fig_cf, height=430), width="stretch")

        # Inline Insights Tab 5 (2 Insight keuangan dinamis)
        ops_by_yr_avg = ops.groupby("Tahun")["Total_Biaya"].mean()
        f_yr, l_yr = int(ops_by_yr_avg.index.min()), int(ops_by_yr_avg.index.max())
        f_avg, l_avg = ops_by_yr_avg.iloc[0], ops_by_yr_avg.iloc[-1]
        c_growth = ((l_avg - f_avg) / f_avg * 100) if f_avg > 0 else 0
        max_m_row = fin_yr.loc[fin_yr["Margin_Pct"].idxmax()]
        last_m_row = fin_yr.iloc[-1]

        pln_sum = ops["Listrik_Pln"].sum()
        pdam_sum = ops["Air_Pdam"].sum()
        tot_ops_sel = max(ops["Total_Biaya"].sum(), 1)
        pln_pct = pln_sum / tot_ops_sel * 100
        pdam_pct = pdam_sum / tot_ops_sel * 100

        ins5_col1, ins5_col2 = st.columns(2)
        with ins5_col1:
            render_insight(
                "Insight 8 • Erosi Margin Laba",
                f"Biaya Ops Naik +{c_growth:.1f}% ({f_yr}→{l_yr}), Margin Turun {max_m_row['Margin_Pct']:.1f}% → {last_m_row['Margin_Pct']:.1f}%",
                f"Rata-rata biaya operasional bulanan melonjak dari <b>{fmt_rp(f_avg, short=True)}/bln</b> ({f_yr}) menjadi "
                f"<b>{fmt_rp(l_avg, short=True)}/bln</b> ({l_yr}). Tanpa penyesuaian tarif sewa, margin laba tergerus tajam dan "
                f"berisiko turun di bawah 40% meski kamar tetap ramai.",
                "Lakukan penyesuaian tarif sewa bertahap 5–10% untuk penyewa baru dan kendalikan komponen biaya variabel.",
                variant="coral",
            )
        with ins5_col2:
            render_insight(
                "Insight 9 • Dominasi Utilitas",
                f"Listrik PLN ({pln_pct:.1f}%) & Air PDAM ({pdam_pct:.1f}%) = {pln_pct + pdam_pct:.1f}% Total Beban",
                f"Dua pos utilitas menyedot <b>{fmt_rp(pln_sum + pdam_sum, short=True)}</b> (<b>{pln_pct + pdam_pct:.1f}%</b>) "
                f"dari seluruh 12 komponen biaya operasional karena skema tarif all-in tanpa batas pemakaian listrik AC.",
                "Terapkan token listrik prabayar terpisah pada kamar AC dan jadwalkan servis AC rutin setiap 3 bulan agar konsumsi daya lebih hemat.",
                variant="coral",
            )


# ==============================================================================
# TAB 6: AUDIT KUALITAS DATA & DATA EXPLORER
# ==============================================================================
with tab6:
    # Audit Kualitas Data
    st.subheader("🛡️ Ringkasan Kualitas & Privasi Dataset")
    no_id_cnt = int(df["Jenis_Identitas"].astype(str).str.contains("Tidak", case=False, na=False).sum()) if "Jenis_Identitas" in df.columns else 0
    no_id_pct = (no_id_cnt / total_tx * 100) if total_tx > 0 else 0

    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Missing Values (Clean)", "0", "100% Lengkap")
    q2.metric("Privasi PII", "Aman", "Nama → Penghuni_ID")
    q3.metric("Duplikat Kandidat", fmt_int(int(df["Duplikat_Kandidat"].sum())), "Dapat difilter di sidebar")
    q4.metric("Tanpa Identitas (Mentah)", f"{no_id_pct:.1f}%", f"{fmt_int(no_id_cnt)} transaksi tanpa NIK/SIM")

    render_insight(
        "Insight 10 • Tata Kelola & Blind Spot Data",
        f"Privasi 100% Teranonimisasi, Namun {no_id_pct:.1f}% Transaksi Mentah Tanpa Identitas (NIK/SIM)",
        f"Seluruh data analisis telah bersih (<b>0 missing values</b>, <b>99,7%</b> wilayah terpetakan) dan aman secara privasi. "
        f"Namun, temuan <b>{fmt_int(no_id_cnt)} transaksi tanpa NIK/SIM</b> serta <b>{fmt_int(int(df['Duplikat_Kandidat'].sum()))} kandidat duplikat</b> "
        f"menunjukkan pencatatan manual masih menciptakan blind spot pengelolaan pelanggan berulang.",
        "Digitalisasi formulir check-in dengan kewajiban unggah identitas (terenkripsi untuk privasi) dan validasi kode kamar baku.",
        variant="teal",
    )

    st.divider()

    # Interactive Data Explorer
    st.subheader("🔍 Eksplorasi & Unduh Data Terfilter")
    default_cols = [
        "No", "Penghuni_ID", "Tanggal Masuk", "Tanggal Keluar", "Durasi_Hari",
        "Nomor kamar", "Blok", "Status_AC_Label", "Tipe_Sewa", "Jumlah Penghuni",
        "Kapasitas", "Status_Kapasitas", "Provinsi_Asal", "Tagihan", "Revenue_per_m2",
    ]
    available_cols = [c for c in default_cols if c in df.columns]
    chosen_cols = st.multiselect(
        "Pilih kolom yang ingin ditampilkan:",
        options=df.columns.tolist(),
        default=available_cols,
    )

    if chosen_cols:
        st.dataframe(df[chosen_cols], width="stretch", height=360, hide_index=True)

    csv_export = df.to_csv(index=False, sep=";").encode("utf-8-sig")
    st.download_button(
        label="⬇️ Unduh Data Terfilter (CSV)",
        data=csv_export,
        file_name="Data_Kost_Filtered.csv",
        mime="text/csv",
    )
