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
    page_title="Dashboard Okupansi & Kinerja Properti Kost",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .main-header {
            background: linear-gradient(135deg, #1E3A5F 0%, #0F766E 100%);
            padding: 1.4rem 1.85rem;
            border-radius: 14px;
            color: #FFFFFF;
            margin-bottom: 1.2rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.14);
        }
        .main-header h1 {
            margin: 0;
            font-size: 1.8rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.3px;
        }
        .main-header p {
            margin: 0.4rem 0 0 0;
            font-size: 0.94rem;
            color: #E2E8F0;
        }
        .badge-row {
            margin-top: 0.7rem;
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
# FUNGSI FORMAT ANGKA, STYLING GRAFIK (BEBAS TUMPUK) & KARTU INSIGHT
# ==============================================================================
def fmt_int(val: float) -> str:
    if pd.isna(val):
        return "0"
    return f"{int(round(val)):,}".replace(",", ".")


def style_fig(fig: go.Figure, height: int = 420, show_legend: bool = True) -> go.Figure:
    """Atur tata letak grafik agar judul dan legenda tidak pernah menumpuk."""
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=92 if show_legend else 62, b=35),
        title=dict(
            x=0.0,
            xanchor="left",
            y=0.97,
            yanchor="top",
            font=dict(size=14),
        ),
        hovermode="x unified" if fig.layout.xaxis.type != "category" else "closest",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Segoe UI, sans-serif", size=12),
    )
    if show_legend:
        fig.update_layout(
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0.0,
                title_text="",
                font=dict(size=11.5),
            )
        )
    else:
        fig.update_layout(showlegend=False)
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
        alt_tx = base_dir / "Dataset" / "Dataset_Kost_Clean_Transform.csv"
        tx_path = alt_tx if alt_tx.exists() else tx_path

    df = pd.read_csv(tx_path, sep=";")

    df["Tanggal_Masuk_DT"] = pd.to_datetime(df["Tanggal Masuk"], dayfirst=True, errors="coerce")
    df["Tanggal_Keluar_DT"] = pd.to_datetime(df["Tanggal Keluar"], dayfirst=True, errors="coerce")

    df["Status_AC_Label"] = df["Status_ac"].map({"Ya": "AC", "Tidak": "Non-AC"}).fillna(df["Status_ac"])
    df["Revenue_per_m2"] = np.where(df["Luas_kamar_m2"] > 0, df["Tagihan"] / df["Luas_kamar_m2"], 0)
    df["Status_Kapasitas"] = np.select(
        [
            df["Jumlah Penghuni"] > df["Kapasitas"],
            df["Jumlah Penghuni"] == df["Kapasitas"],
        ],
        ["Overcapacity", "Optimal"],
        default="Under-capacity",
    )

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
        <h1>🏠 Dashboard Okupansi & Kinerja Properti Kost</h1>
        <p>Evaluasi Tingkat Hunian, Produktivitas Ruang, Demografi Penghuni, dan Rasio Profitabilitas (2019–2026)</p>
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
# HITUNG KPI UTAMA (100% BERBASIS PERSENTASE & RASIO — TANPA NOMINAL UANG)
# ==============================================================================
total_revenue = df["Tagihan"].sum()
raw_total_revenue_yrs = df_raw[df_raw["Tahun_Masuk"].isin(sel_years)]["Tagihan"].sum()
seg_rev_share_pct = (total_revenue / raw_total_revenue_yrs * 100) if raw_total_revenue_yrs > 0 else 0

total_tx = len(df)
total_penghuni = df["Jumlah Penghuni"].sum()
avg_durasi = df["Durasi_Hari"].mean()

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
cost_ratio_pct = (total_ops / total_revenue * 100) if pd.notna(total_ops) and total_revenue > 0 else np.nan

if ops is not None and not ops.empty:
    ops_yr_avg = ops.groupby("Tahun")["Total_Biaya"].mean()
    cost_growth_pct = (
        (ops_yr_avg.iloc[-1] - ops_yr_avg.iloc[0]) / ops_yr_avg.iloc[0] * 100
        if len(ops_yr_avg) > 1 and ops_yr_avg.iloc[0] > 0 else 0.0
    )
    ops_f_yr, ops_l_yr = int(ops_yr_avg.index.min()), int(ops_yr_avg.index.max())
else:
    cost_growth_pct, ops_f_yr, ops_l_yr = 0.0, 2019, 2026

uniq_penghuni = max(df["Penghuni_ID"].nunique(), 1)
repeat_cnt = int((df["Penghuni_ID"].value_counts() > 1).sum())
repeat_pct = repeat_cnt / uniq_penghuni * 100

# Baris KPI (Tanpa Nominal Uang)
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric(
    "🧾 Total Transaksi",
    fmt_int(total_tx),
    f"{fmt_int(total_penghuni)} total penghuni",
)
k2.metric(
    "🛏️ Estimasi Okupansi",
    f"{est_occupancy_pct:.1f}%",
    f"Rata-rata huni {avg_durasi:.1f} hari",
)
if ops is not None and not ops.empty and is_full_property_scope:
    k3.metric(
        "📈 Margin Laba Rata-rata",
        f"{profit_margin:.1f}%",
        f"Rasio biaya ops {cost_ratio_pct:.1f}%",
    )
    k4.metric(
        "🔥 Kenaikan Biaya Ops",
        f"+{cost_growth_pct:.1f}%" if cost_growth_pct >= 0 else f"{cost_growth_pct:.1f}%",
        f"Tren bulanan ({ops_f_yr}→{ops_l_yr})",
    )
else:
    k3.metric(
        "📊 Porsi Pendapatan Segmen",
        f"{seg_rev_share_pct:.1f}%",
        "Dari total properti (tahun terpilih)",
    )
    overcap_pct_kpi = (df["Melebihi_Kapasitas"].sum() / total_tx) * 100
    k4.metric(
        "⚠️ Rasio Overcapacity",
        f"{overcap_pct_kpi:.1f}%",
        f"{fmt_int(df['Melebihi_Kapasitas'].sum())} transaksi",
    )

k5.metric(
    "🔁 Repeat Tenants",
    f"{repeat_pct:.1f}%",
    f"{fmt_int(repeat_cnt)} dari {fmt_int(uniq_penghuni)} penyewa",
)

if not is_full_property_scope:
    st.info(
        "ℹ️ Filter segmen (Blok/AC/Tipe Sewa/Wilayah) sedang aktif — KPI & grafik transaksi menyesuaikan segmen terpilih, "
        "sedangkan rasio Margin & Biaya Operasional pada Tab Profitabilitas dihitung di tingkat seluruh properti per tahun terpilih."
    )


# ==============================================================================
# NAVIGASI TAB UTAMA (5 TAB FOKUS + INSIGHT INLINE — TANPA NOMINAL UANG)
# ==============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📈 Tren & Musiman",
        "🛏️ Kamar & Fasilitas",
        "🗺️ Demografi & Sewa",
        "🧩 Kapasitas Kamar",
        "📊 Profitabilitas & Biaya",
    ]
)


# ==============================================================================
# TAB 1: TREN & MUSIMAN
# ==============================================================================
with tab1:
    st.subheader("Tren Indeks Pendapatan & Tingkat Hunian (2019–2026)")

    # 1. Tren Bulanan (Indeks Pendapatan Rata-rata = 100 vs Jumlah Transaksi)
    monthly = (
        df.groupby("Tahun_Bulan", as_index=False)
        .agg(
            Pendapatan=("Tagihan", "sum"),
            Transaksi=("No", "count"),
            Rata_Durasi=("Durasi_Hari", "mean"),
        )
        .sort_values("Tahun_Bulan")
    )
    avg_m_rev = max(monthly["Pendapatan"].mean(), 1)
    monthly["Indeks_Pendapatan"] = monthly["Pendapatan"] / avg_m_rev * 100
    monthly["Deviasi_Pct"] = monthly["Indeks_Pendapatan"] - 100

    fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
    fig_trend.add_trace(
        go.Bar(
            x=monthly["Tahun_Bulan"],
            y=monthly["Indeks_Pendapatan"],
            name="Indeks Pendapatan (Rata-rata = 100)",
            marker_color=PALETTE["teal"],
            opacity=0.78,
            customdata=monthly["Deviasi_Pct"],
            hovertemplate="<b>%{x}</b><br>Indeks Pendapatan: %{y:.1f} (%{customdata:+.1f}% vs rata-rata)<extra></extra>",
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
    fig_trend.update_layout(title="1. Tren Bulanan Indeks Pendapatan & Jumlah Transaksi")
    fig_trend.update_yaxes(title_text="Indeks Pendapatan (Avg = 100)", secondary_y=False)
    fig_trend.update_yaxes(title_text="Jumlah Transaksi", secondary_y=True, showgrid=False)
    st.plotly_chart(style_fig(fig_trend, height=430, show_legend=True), width="stretch")

    c1, c2 = st.columns([1.05, 1.15])

    # 2. Kontribusi & Indeks Tahunan (%)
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
        yearly["Kontribusi_Pct"] = yearly["Pendapatan"] / max(yearly["Pendapatan"].sum(), 1) * 100
        yearly["Avg_Bulanan"] = yearly["Pendapatan"] / yearly["Bulan_Aktif"].clip(lower=1)
        base_yr_avg = max(yearly["Avg_Bulanan"].iloc[0], 1)
        yearly["Pertumbuhan_vs_Awal_Pct"] = (yearly["Avg_Bulanan"] / base_yr_avg - 1) * 100

        fig_yr = go.Figure()
        colors_yr = [
            PALETTE["amber"] if p == yearly["Pendapatan"].max() else PALETTE["navy"]
            for p in yearly["Pendapatan"]
        ]
        fig_yr.add_trace(
            go.Bar(
                x=yearly["Tahun_Label"],
                y=yearly["Kontribusi_Pct"],
                marker_color=colors_yr,
                text=yearly["Kontribusi_Pct"].map(lambda x: f"{x:.1f}%"),
                textposition="outside",
                customdata=np.stack(
                    [yearly["Transaksi"], yearly["Bulan_Aktif"], yearly["Pertumbuhan_vs_Awal_Pct"]], axis=-1
                ),
                hovertemplate=(
                    "<b>Tahun %{x}</b><br>"
                    "Porsi Pendapatan: %{y:.1f}%<br>"
                    "Rata-rata Bulanan vs Tahun Awal: %{customdata[2]:+.1f}%<br>"
                    "Transaksi: %{customdata[0]:.0f} (%{customdata[1]:.0f} bln)<extra></extra>"
                ),
            )
        )
        fig_yr.update_layout(
            title="2. Kontribusi Pendapatan per Tahun (%) (*2026 = 6 bln)",
            yaxis_title="Kontribusi Pendapatan (%)",
            xaxis_title="Tahun",
        )
        fig_yr.update_yaxes(range=[0, yearly["Kontribusi_Pct"].max() * 1.22])
        st.plotly_chart(style_fig(fig_yr, height=400, show_legend=False), width="stretch")

    # 3. Heatmap Musiman (Bulan x Tahun — Indeks % atau Transaksi)
    with c2:
        heat_metric = st.radio(
            "Metrik Heatmap Musiman:",
            options=["Indeks Pendapatan (Avg = 100)", "Jumlah Transaksi"],
            horizontal=True,
            key="heat_metric",
        )
        if heat_metric == "Indeks Pendapatan (Avg = 100)":
            piv_raw = df.pivot_table(
                index="Tahun_Masuk",
                columns="Bulan_Masuk",
                values="Tagihan",
                aggfunc="sum",
                fill_value=0,
            )
            nonzero_vals = piv_raw.values[piv_raw.values > 0]
            mean_cell = nonzero_vals.mean() if len(nonzero_vals) > 0 else 1
            piv = (piv_raw / mean_cell) * 100
            text_tpl = "%{z:.0f}"
            cb_title = "Indeks"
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
            title=f"3. Pola Musiman: {heat_metric}",
            xaxis_title="Bulan",
            yaxis_title="Tahun",
            yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(style_fig(fig_heat, height=360, show_legend=False), width="stretch")

    # Inline Insights Tab 1 (2 Insight dinamis — tanpa nominal uang)
    best_yr_row = yearly.loc[yearly["Pendapatan"].idxmax()]
    first_yr_row = yearly.iloc[0]
    growth_to_peak = (
        (best_yr_row["Avg_Bulanan"] - first_yr_row["Avg_Bulanan"]) / first_yr_row["Avg_Bulanan"] * 100
        if first_yr_row["Avg_Bulanan"] > 0 else 0
    )
    best_m_row = monthly.loc[monthly["Pendapatan"].idxmax()]
    worst_m_row = monthly.loc[monthly["Pendapatan"].idxmin()]

    m_avg_rev = df.groupby("Bulan_Masuk")["Tagihan"].sum() / df.groupby("Bulan_Masuk")["Tahun_Masuk"].nunique()
    m_avg_idx = m_avg_rev / max(m_avg_rev.mean(), 1) * 100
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
            f"Puncak Pendapatan di {int(best_yr_row['Tahun_Masuk'])} ({best_yr_row['Kontribusi_Pct']:.1f}% Porsi Total)",
            f"Tahun <b>{int(best_yr_row['Tahun_Masuk'])}</b> mencatat kinerja terbaik dengan <b>{fmt_int(best_yr_row['Transaksi'])} transaksi</b> "
            f"(laju bulanan <b>+{growth_to_peak:.1f}%</b> dibanding {int(first_yr_row['Tahun_Masuk'])}), dengan puncak bulanan pada "
            f"<b>{best_m_row['Tahun_Bulan']}</b> (indeks <b>{best_m_row['Indeks_Pendapatan']:.1f}</b> atau <b>{best_m_row['Deviasi_Pct']:+.1f}%</b> di atas rata-rata).",
            "Pertahankan kesiapan kamar sebelum periode puncak dan selaraskan penyesuaian tarif berkala dengan tingginya permintaan.",
            variant="navy",
        )
    with ins1_col2:
        render_insight(
            "Insight 2 • Pola Musiman",
            f"Gap Musiman {seasonal_gap:.1f}% antara {BULAN_ORDER[peak_m_idx - 1]} vs {BULAN_ORDER[low_m_idx - 1]}",
            f"Rata-rata pendapatan tertinggi terjadi di <b>{BULAN_ORDER[peak_m_idx - 1]}</b> "
            f"(indeks <b>{m_avg_idx.loc[peak_m_idx]:.1f}</b>), sedangkan terendah di <b>{BULAN_ORDER[low_m_idx - 1]}</b> "
            f"(indeks <b>{m_avg_idx.loc[low_m_idx]:.1f}</b>; titik terendah historis <b>{worst_m_row['Tahun_Bulan']}</b>: "
            f"<b>{worst_m_row['Deviasi_Pct']:.1f}%</b> di bawah rata-rata).",
            f"Jadwalkan promo diskon masuk dan perawatan besar menjelang periode sepi ({BULAN_ORDER[low_m_idx - 1]}) agar okupansi tetap terjaga.",
            variant="amber",
        )


# ==============================================================================
# TAB 2: PERFORMA KAMAR, BLOK & FASILITAS
# ==============================================================================
with tab2:
    st.subheader("Analisis Performa Blok, Fasilitas AC & Produktivitas Ruang")

    col_a, col_b = st.columns(2)

    # 4. Kontribusi Pendapatan (%) per Blok & Status AC
    with col_a:
        blok_ac = (
            df.groupby(["Blok", "Status_AC_Label"], as_index=False)
            .agg(Pendapatan=("Tagihan", "sum"), Transaksi=("No", "count"))
        )
        blok_ac["Kontribusi_Pct"] = blok_ac["Pendapatan"] / max(total_revenue, 1) * 100

        fig_blok = px.bar(
            blok_ac,
            x="Blok",
            y="Kontribusi_Pct",
            color="Status_AC_Label",
            barmode="group",
            text=blok_ac["Kontribusi_Pct"].map(lambda x: f"{x:.1f}%"),
            color_discrete_map={"AC": PALETTE["navy"], "Non-AC": PALETTE["teal"]},
            title="4. Kontribusi Pendapatan (%) per Blok & AC",
            labels={"Kontribusi_Pct": "Kontribusi Pendapatan (%)", "Status_AC_Label": "Fasilitas"},
            hover_data={"Transaksi": True, "Kontribusi_Pct": ":.1f"},
        )
        fig_blok.update_traces(textposition="outside")
        fig_blok.update_yaxes(range=[0, blok_ac["Kontribusi_Pct"].max() * 1.22])
        st.plotly_chart(style_fig(fig_blok, height=420, show_legend=True), width="stretch")

    # 5. Perbandingan AC vs Non-AC (Porsi Transaksi vs Kontribusi Pendapatan %)
    with col_b:
        ac_comp = (
            df.groupby("Status_AC_Label", as_index=False)
            .agg(Pendapatan=("Tagihan", "sum"), Transaksi=("No", "count"))
        )
        ac_comp["Share_Transaksi"] = ac_comp["Transaksi"] / max(ac_comp["Transaksi"].sum(), 1) * 100
        ac_comp["Share_Pendapatan"] = ac_comp["Pendapatan"] / max(ac_comp["Pendapatan"].sum(), 1) * 100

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
            title="5. Kontras Porsi Transaksi vs Pendapatan (AC vs Non-AC)",
            yaxis_title="Persentase (%)",
            yaxis=dict(range=[0, 82]),
        )
        st.plotly_chart(style_fig(fig_ac_share, height=420, show_legend=True), width="stretch")

    # 6. Indeks Produktivitas Ruang (Rata-rata = 100) & 7. Pemetaan 26 Kamar
    room_perf = (
        df.groupby(["Nomor kamar", "Nama_kamar", "Blok", "Status_AC_Label", "Luas_kamar_m2", "Kapasitas"], as_index=False)
        .agg(
            Total_Pendapatan=("Tagihan", "sum"),
            Transaksi=("No", "count"),
            Total_Hari=("Durasi_Hari", "sum"),
            Overcap_Count=("Melebihi_Kapasitas", "sum"),
        )
    )
    room_perf["Rev_per_m2_Raw"] = np.where(
        room_perf["Luas_kamar_m2"] > 0, room_perf["Total_Pendapatan"] / room_perf["Luas_kamar_m2"], 0
    )
    avg_raw_m2 = max(room_perf["Rev_per_m2_Raw"].mean(), 1)
    room_perf["Indeks_Produktivitas_m2"] = room_perf["Rev_per_m2_Raw"] / avg_raw_m2 * 100
    room_perf["Porsi_Pendapatan_Pct"] = room_perf["Total_Pendapatan"] / max(total_revenue, 1) * 100

    c_r1, c_r2 = st.columns([1.15, 1.0])

    with c_r1:
        room_sorted = room_perf.sort_values("Indeks_Produktivitas_m2", ascending=True)
        fig_m2 = px.bar(
            room_sorted,
            x="Indeks_Produktivitas_m2",
            y="Nomor kamar",
            color="Status_AC_Label",
            orientation="h",
            color_discrete_map={"AC": PALETTE["navy"], "Non-AC": PALETTE["teal"]},
            title="6. Indeks Produktivitas Ruang / m² (Rata-rata = 100)",
            labels={
                "Indeks_Produktivitas_m2": "Indeks Produktivitas / m² (Avg = 100)",
                "Nomor kamar": "Kode Kamar",
                "Status_AC_Label": "Fasilitas",
            },
            hover_data={
                "Blok": True,
                "Luas_kamar_m2": True,
                "Transaksi": True,
                "Porsi_Pendapatan_Pct": ":.2f",
                "Indeks_Produktivitas_m2": ":.1f",
            },
        )
        fig_m2.add_vline(
            x=100,
            line_dash="dash",
            line_color=PALETTE["amber"],
            annotation_text="Rata-rata = 100",
            annotation_position="bottom right",
        )
        st.plotly_chart(style_fig(fig_m2, height=580, show_legend=True), width="stretch")

    with c_r2:
        fig_scatter = px.scatter(
            room_perf,
            x="Transaksi",
            y="Porsi_Pendapatan_Pct",
            size="Luas_kamar_m2",
            color="Blok",
            symbol="Status_AC_Label",
            text="Nomor kamar",
            color_discrete_map={
                "Lantai 2": PALETTE["navy"],
                "Bawah": PALETTE["amber"],
                "Rumah sebelah": PALETTE["teal"],
            },
            title="7. Pemetaan Kamar: Transaksi vs Porsi Pendapatan (%)",
            labels={
                "Transaksi": "Jumlah Transaksi Sewa",
                "Porsi_Pendapatan_Pct": "Kontribusi Pendapatan (%)",
                "Luas_kamar_m2": "Luas (m²)",
            },
            hover_data={
                "Porsi_Pendapatan_Pct": ":.2f",
                "Indeks_Produktivitas_m2": ":.1f",
                "Luas_kamar_m2": True,
            },
        )
        fig_scatter.update_traces(textposition="top center", textfont=dict(size=9))
        st.plotly_chart(style_fig(fig_scatter, height=580, show_legend=True), width="stretch")

    # Inline Insights Tab 2 (2 Insight dinamis — tanpa nominal uang)
    ac_units = df_raw[df_raw["Status_AC_Label"] == "AC"]["Nomor kamar"].nunique()
    tot_units = max(df_raw["Nomor kamar"].nunique(), 1)
    ac_df = df[df["Status_AC_Label"] == "AC"]
    ac_tx_share = (len(ac_df) / total_tx * 100) if total_tx > 0 else 0
    ac_rev_share = (ac_df["Tagihan"].sum() / total_revenue * 100) if total_revenue > 0 else 0

    top_rm = room_perf.loc[room_perf["Indeks_Produktivitas_m2"].idxmax()]
    bot_rm = room_perf.loc[room_perf["Indeks_Produktivitas_m2"].idxmin()]
    rm_ratio = (
        top_rm["Indeks_Produktivitas_m2"] / bot_rm["Indeks_Produktivitas_m2"]
        if bot_rm["Indeks_Produktivitas_m2"] > 0 else 1.0
    )

    ins2_col1, ins2_col2 = st.columns(2)
    with ins2_col1:
        render_insight(
            "Insight 3 • Dominasi Kamar AC",
            f"Hanya {ac_units/tot_units*100:.1f}% Unit (AC) Menyumbang {ac_rev_share:.1f}% Pendapatan",
            f"Meski kamar AC hanya berjumlah <b>{ac_units} dari {tot_units} kamar</b> dengan <b>{ac_tx_share:.1f}%</b> volume transaksi, "
            f"kontribusinya mencapai <b>{ac_rev_share:.1f}%</b> dari total pendapatan karena nilai sewa per transaksi hampir 2× lipat kamar Non-AC.",
            "Prioritaskan preventive maintenance unit AC agar bebas downtime dan konversi bertahap kamar Non-AC terlaris di Lantai 2 & Rumah Sebelah menjadi AC.",
            variant="navy",
        )
    with ins2_col2:
        render_insight(
            "Insight 4 • Kesenjangan Produktivitas Ruang",
            f"Kamar {top_rm['Nomor kamar']} (Indeks {top_rm['Indeks_Produktivitas_m2']:.0f}) = {rm_ratio:.1f}× Kamar {bot_rm['Nomor kamar']}",
            f"Kamar paling produktif adalah <b>{top_rm['Nomor kamar']} ({top_rm['Status_AC_Label']})</b> "
            f"(<b>+{top_rm['Indeks_Produktivitas_m2'] - 100:.1f}%</b> di atas rata-rata, porsi <b>{top_rm['Porsi_Pendapatan_Pct']:.1f}%</b>), "
            f"berbanding jauh dengan <b>{bot_rm['Nomor kamar']} ({bot_rm['Status_AC_Label']})</b> "
            f"(<b>{bot_rm['Indeks_Produktivitas_m2'] - 100:.1f}%</b> di bawah rata-rata).",
            f"Audit kondisi fisik dan daya tarik kamar kuadran bawah (seperti {bot_rm['Nomor kamar']}) untuk renovasi ringan atau upgrade fasilitas.",
            variant="teal",
        )

    with st.expander("📋 Lihat Tabel Ringkas Performa Semua Kamar (Berbasis Persentase & Indeks)"):
        t_room = room_perf.sort_values("Porsi_Pendapatan_Pct", ascending=False)[
            [
                "Nomor kamar", "Nama_kamar", "Blok", "Status_AC_Label",
                "Luas_kamar_m2", "Kapasitas", "Transaksi", "Total_Hari",
                "Porsi_Pendapatan_Pct", "Indeks_Produktivitas_m2", "Overcap_Count",
            ]
        ].copy()
        t_room["Porsi_Pendapatan_Pct"] = t_room["Porsi_Pendapatan_Pct"].map(lambda x: f"{x:.2f}%")
        t_room["Indeks_Produktivitas_m2"] = t_room["Indeks_Produktivitas_m2"].map(lambda x: f"{x:.1f}")
        t_room = t_room.rename(
            columns={
                "Porsi_Pendapatan_Pct": "Kontribusi Pendapatan (%)",
                "Indeks_Produktivitas_m2": "Indeks Produktivitas/m²",
            }
        )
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
            .agg(Transaksi=("No", "count"))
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
        fig_prov.update_xaxes(range=[0, top_prov["Transaksi"].max() * 1.26])
        st.plotly_chart(style_fig(fig_prov, height=440, show_legend=False), width="stretch")

    # 9. Sunburst Segmentasi Wilayah -> Pulau Asal
    with g2:
        geo_tree = (
            df.groupby(["Segmentasi_Wilayah", "Pulau_Asal"], as_index=False)
            .agg(Transaksi=("No", "count"))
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
        st.plotly_chart(style_fig(fig_sun, height=440, show_legend=False), width="stretch")

    # 10. Tipe Sewa: Transaksi vs Pendapatan (%) + Insight cards
    s_col1, s_col2 = st.columns([1.25, 1.0])
    with s_col1:
        sewa_df = (
            df.groupby("Tipe_Sewa", as_index=False)
            .agg(Transaksi=("No", "count"), Pendapatan=("Tagihan", "sum"), Avg_Durasi=("Durasi_Hari", "mean"))
        )
        sewa_df["Porsi_Transaksi"] = sewa_df["Transaksi"] / max(sewa_df["Transaksi"].sum(), 1) * 100
        sewa_df["Porsi_Pendapatan"] = sewa_df["Pendapatan"] / max(sewa_df["Pendapatan"].sum(), 1) * 100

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
            title="10. Tipe Sewa: Porsi Transaksi vs Pendapatan (%)",
            yaxis_title="Persentase (%)",
            yaxis=dict(range=[0, 116]),
        )
        st.plotly_chart(style_fig(fig_sewa, height=400, show_legend=True), width="stretch")

    with s_col2:
        luar_pct = (df["Segmentasi_Wilayah"].eq("Luar Kalsel").sum() / total_tx * 100) if total_tx > 0 else 0
        jawa_pct = (df["Pulau_Asal"].eq("Jawa").sum() / total_tx * 100) if total_tx > 0 else 0
        top_p_name = df["Provinsi_Asal"].value_counts().idxmax()
        top_p_cnt = int(df["Provinsi_Asal"].value_counts().max())

        bul_df = df[df["Tipe_Sewa"] == "Bulanan"]
        bul_tx_pct = (len(bul_df) / total_tx * 100) if total_tx > 0 else 0
        bul_rev_pct = (bul_df["Tagihan"].sum() / total_revenue * 100) if total_revenue > 0 else 0

        render_insight(
            "Insight 5 • Pasar Perantau",
            f"{luar_pct:.1f}% Penghuni Perantau Luar Kalsel ({jawa_pct:.1f}% Pulau Jawa)",
            f"Mayoritas penghuni berasal dari luar daerah dengan provinsi tertinggi <b>{top_p_name}</b> "
            f"(<b>{fmt_int(top_p_cnt)} transaksi</b> atau <b>{top_p_cnt/total_tx*100:.1f}%</b>), menunjukkan profil utama pekerja proyek dan mahasiswa rantau.",
            "Fokuskan iklan & listing di platform pencari kost online (Mamikos, Google Maps, media sosial) yang mudah ditemukan pendatang luar daerah.",
            variant="teal",
        )
        render_insight(
            "Insight 6 • Stabilitas Sewa & Retensi",
            f"Sewa Bulanan = {bul_rev_pct:.1f}% Pendapatan & {repeat_pct:.1f}% Repeat Tenants",
            f"Skema <b>Bulanan</b> mencakup <b>{bul_tx_pct:.1f}%</b> transaksi tetapi menyumbang <b>{bul_rev_pct:.1f}%</b> total pendapatan, "
            f"didukung <b>{fmt_int(repeat_cnt)} dari {fmt_int(uniq_penghuni)}</b> penyewa unik ({repeat_pct:.1f}%) yang menyewa berulang.",
            "Tawarkan diskon paket sewa 3–6 bulan untuk mengunci loyalitas repeat tenants dan menjaga stabilitas arus kas bulanan.",
            variant="navy",
        )


# ==============================================================================
# TAB 4: UTILISASI & KAPASITAS KAMAR
# ==============================================================================
with tab4:
    st.subheader("Evaluasi Kepatuhan & Utilisasi Kapasitas Kamar per Blok")

    cap_c1, cap_c2 = st.columns(2)

    # 11. Status Kapasitas Kamar per Blok (Volume Transaksi)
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
            title="11. Volume Transaksi per Status Kapasitas",
            labels={"Transaksi": "Jumlah Transaksi", "Status_Kapasitas": "Status"},
        )
        fig_cap.update_traces(textposition="inside")
        st.plotly_chart(style_fig(fig_cap, height=410, show_legend=True), width="stretch")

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
            title="12. Proporsi (%) Status Kapasitas per Blok",
            labels={"Persen": "Persentase (%)", "Status_Kapasitas": "Status"},
        )
        fig_cap_pct.update_traces(textposition="inside")
        fig_cap_pct.update_xaxes(range=[0, 100])
        st.plotly_chart(style_fig(fig_cap_pct, height=410, show_legend=True), width="stretch")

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
        "Buka paket sharing room resmi untuk Blok Bawah agar aset ruang besar termonetisasi optimal, dan tegakkan pencatatan biaya tambah penghuni pada setiap kasus overcapacity.",
        variant="amber",
    )


# ==============================================================================
# TAB 5: PROFITABILITAS & BIAYA OPERASIONAL (100% PERSEN & INDEKS — TANPA UANG)
# ==============================================================================
with tab5:
    st.subheader("Analisis Profitabilitas: Tren Indeks, Margin Laba (%) & Struktur Biaya (%)")

    if ops is None or ops.empty:
        st.warning("File `Dataset/Biaya operasional kost.xlsx` tidak ditemukan atau tidak memiliki data pada tahun terpilih.")
    else:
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
        fin_yr["Rasio_Biaya_Pct"] = np.where(
            fin_yr["Pendapatan"] > 0, fin_yr["Biaya_Operasional"] / fin_yr["Pendapatan"] * 100, 0
        )
        fin_yr["Avg_Rev_Bln"] = fin_yr["Pendapatan"] / fin_yr["Jumlah_Bulan"].clip(lower=1)
        fin_yr["Avg_Ops_Bln"] = fin_yr["Biaya_Operasional"] / fin_yr["Jumlah_Bulan"].clip(lower=1)

        base_rev_idx = max(fin_yr["Avg_Rev_Bln"].iloc[0], 1)
        base_ops_idx = max(fin_yr["Avg_Ops_Bln"].iloc[0], 1)
        fin_yr["Indeks_Pendapatan"] = fin_yr["Avg_Rev_Bln"] / base_rev_idx * 100
        fin_yr["Indeks_Biaya"] = fin_yr["Avg_Ops_Bln"] / base_ops_idx * 100

        base_yr_num = int(fin_yr["Tahun"].iloc[0])
        fin_yr["Tahun_Str"] = fin_yr.apply(
            lambda r: f"{int(r['Tahun'])}*" if r["Jumlah_Bulan"] < 12 else str(int(r["Tahun"])),
            axis=1,
        )

        # 13. Indeks Pendapatan vs Indeks Biaya Operasional (Basis Tahun Awal = 100) + Margin Laba (%)
        fig_fin = make_subplots(specs=[[{"secondary_y": True}]])
        fig_fin.add_trace(
            go.Bar(
                name=f"Indeks Pendapatan/Bln ({base_yr_num}=100)",
                x=fin_yr["Tahun_Str"],
                y=fin_yr["Indeks_Pendapatan"],
                marker_color=PALETTE["navy"],
                text=fin_yr["Indeks_Pendapatan"].map(lambda x: f"{x:.0f}"),
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Indeks Pendapatan: %{y:.1f}<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_fin.add_trace(
            go.Bar(
                name=f"Indeks Biaya Ops/Bln ({base_yr_num}=100)",
                x=fin_yr["Tahun_Str"],
                y=fin_yr["Indeks_Biaya"],
                marker_color=PALETTE["coral"],
                text=fin_yr["Indeks_Biaya"].map(lambda x: f"{x:.0f}"),
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Indeks Biaya Ops: %{y:.1f}<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_fin.add_trace(
            go.Scatter(
                name="Margin Laba Bersih (%)",
                x=fin_yr["Tahun_Str"],
                y=fin_yr["Margin_Pct"],
                mode="lines+markers+text",
                text=fin_yr["Margin_Pct"].map(lambda x: f"{x:.1f}%"),
                textposition="top center",
                line=dict(color=PALETTE["amber"], width=3),
                marker=dict(size=8),
                hovertemplate="<b>%{x}</b><br>Margin Laba: %{y:.1f}%<extra></extra>",
            ),
            secondary_y=True,
        )
        fig_fin.update_layout(
            barmode="group",
            title=f"13. Tren Indeks Pendapatan, Biaya Ops ({base_yr_num}=100) & Margin Laba (%)",
        )
        max_idx_val = max(fin_yr["Indeks_Pendapatan"].max(), fin_yr["Indeks_Biaya"].max(), 100)
        fig_fin.update_yaxes(title_text=f"Indeks Bulanan ({base_yr_num} = 100)", secondary_y=False, range=[0, max_idx_val * 1.25])
        fig_fin.update_yaxes(title_text="Margin Laba Bersih (%)", secondary_y=True, range=[0, 90], showgrid=False)
        st.plotly_chart(style_fig(fig_fin, height=450, show_legend=True), width="stretch")

        f1, f2 = st.columns([1.05, 1.05])

        # 14. Komposisi 12 Komponen Biaya Operasional (% saja, tanpa nominal uang)
        with f1:
            cost_cols = [c for c in ops.columns if c in COST_LABELS]
            cost_sum = (
                ops[cost_cols]
                .sum()
                .reset_index()
                .rename(columns={"index": "Komponen_Raw", 0: "Total"})
            )
            cost_sum["Komponen"] = cost_sum["Komponen_Raw"].map(COST_LABELS)
            cost_sum["Pct"] = cost_sum["Total"] / max(cost_sum["Total"].sum(), 1) * 100
            cost_sum = cost_sum.sort_values("Pct", ascending=True)

            fig_cost = px.bar(
                cost_sum,
                x="Pct",
                y="Komponen",
                orientation="h",
                text=cost_sum["Pct"].map(lambda x: f"{x:.1f}%"),
                color="Pct",
                color_continuous_scale="OrRd",
                title="14. Struktur 12 Komponen Biaya Operasional (%)",
                labels={"Pct": "Proporsi terhadap Total Biaya (%)", "Komponen": "Komponen Biaya"},
                hover_data={"Pct": ":.2f", "Total": False},
            )
            fig_cost.update_traces(textposition="outside")
            fig_cost.update_layout(coloraxis_showscale=False)
            fig_cost.update_xaxes(range=[0, cost_sum["Pct"].max() * 1.25])
            st.plotly_chart(style_fig(fig_cost, height=450, show_legend=False), width="stretch")

        # 15. Tren Bulanan Margin Laba (%) vs Rasio Biaya Operasional (%)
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
            fin_m["Rasio_Biaya_Pct"] = np.where(
                fin_m["Pendapatan"] > 0, fin_m["Total_Biaya"] / fin_m["Pendapatan"] * 100, 0
            )
            fin_m["Margin_Laba_Pct"] = 100 - fin_m["Rasio_Biaya_Pct"]

            fig_cf = go.Figure()
            fig_cf.add_trace(
                go.Scatter(
                    x=fin_m["Tahun_Bulan"],
                    y=fin_m["Margin_Laba_Pct"],
                    name="Margin Laba Bersih (%)",
                    mode="lines",
                    line=dict(color=PALETTE["emerald"], width=2.2),
                    fill="tozeroy",
                    fillcolor="rgba(5, 150, 105, 0.12)",
                    hovertemplate="<b>%{x}</b><br>Margin Laba: %{y:.1f}%<extra></extra>",
                )
            )
            fig_cf.add_trace(
                go.Scatter(
                    x=fin_m["Tahun_Bulan"],
                    y=fin_m["Rasio_Biaya_Pct"],
                    name="Rasio Biaya Operasional (%)",
                    mode="lines",
                    line=dict(color=PALETTE["coral"], width=2.2),
                    hovertemplate="<b>%{x}</b><br>Rasio Biaya: %{y:.1f}%<extra></extra>",
                )
            )
            fig_cf.add_hline(
                y=50,
                line_dash="dot",
                line_color=PALETTE["slate"],
                annotation_text="Batas 50%",
                annotation_position="top left",
            )
            fig_cf.update_layout(
                title="15. Tren Bulanan Margin Laba vs Rasio Biaya (%)",
                yaxis_title="Persentase terhadap Pendapatan (%)",
                xaxis_title="Bulan",
                yaxis=dict(range=[0, 100]),
            )
            st.plotly_chart(style_fig(fig_cf, height=450, show_legend=True), width="stretch")

        # Inline Insights Tab 5 (2 Insight keuangan dinamis — 100% persen & indeks, tanpa nominal uang)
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
                f"Indeks biaya operasional bulanan melonjak <b>+{c_growth:.1f}%</b> (dari <b>100</b> di {f_yr} ke <b>{fin_yr['Indeks_Biaya'].iloc[-1]:.1f}</b> di {l_yr}), "
                f"jauh melampaui indeks pendapatan. Akibatnya, <b>margin laba bersih menyusut {max_m_row['Margin_Pct'] - last_m_row['Margin_Pct']:.1f} poin persen</b> "
                f"dari puncak <b>{max_m_row['Margin_Pct']:.1f}%</b> ({int(max_m_row['Tahun'])}) menjadi <b>{last_m_row['Margin_Pct']:.1f}%</b> ({int(last_m_row['Tahun'])}) dan berisiko turun di bawah 40%.",
                "Lakukan penyesuaian tarif sewa bertahap 5–10% untuk penyewa baru dan kendalikan komponen biaya variabel.",
                variant="coral",
            )
        with ins5_col2:
            render_insight(
                "Insight 9 • Dominasi Utilitas",
                f"Listrik PLN ({pln_pct:.1f}%) & Air PDAM ({pdam_pct:.1f}%) = {pln_pct + pdam_pct:.1f}% Total Beban",
                f"Dua pos utilitas menyedot <b>{pln_pct + pdam_pct:.1f}%</b> dari seluruh 12 komponen biaya operasional, "
                f"sementara 10 komponen lainnya hanya menyumbang <b>{100 - (pln_pct + pdam_pct):.1f}%</b> — dipicu skema sewa all-in tanpa batas konsumsi listrik AC.",
                "Terapkan token listrik prabayar terpisah pada kamar AC dan jadwalkan servis AC rutin setiap 3 bulan agar konsumsi daya lebih hemat.",
                variant="coral",
            )
