
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
from pathlib import Path

st.set_page_config(
    page_title="Dashboard Analisis Pelanggan",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = Path(__file__).parent
DATA = BASE / "data"

# ---------- Theme ----------
st.markdown("""
<style>
    .stApp {
        background: #f5f7fb;
    }
    [data-testid="stHeader"] {
        background: rgba(0,0,0,0);
    }
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e7eaf0;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }
    .hero {
        background: linear-gradient(135deg, #172033 0%, #273653 100%);
        padding: 28px 32px;
        border-radius: 18px;
        color: white;
        margin-bottom: 22px;
        box-shadow: 0 8px 28px rgba(23,32,51,.12);
    }
    .hero-title {
        font-size: 30px;
        font-weight: 750;
        margin: 0 0 5px 0;
        letter-spacing: -0.5px;
    }
    .hero-subtitle {
        font-size: 14px;
        opacity: .82;
        margin: 0;
    }
    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #172033;
        margin: 28px 0 4px 0;
    }
    .section-desc {
        color: #667085;
        font-size: 13px;
        margin-bottom: 14px;
    }
    .kpi {
        background: white;
        border: 1px solid #e7eaf0;
        border-radius: 14px;
        padding: 17px 19px;
        min-height: 105px;
        box-shadow: 0 3px 12px rgba(16,24,40,.04);
    }
    .kpi-label {
        color: #667085;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: .45px;
    }
    .kpi-value {
        color: #172033;
        font-size: 25px;
        font-weight: 750;
        margin-top: 7px;
    }
    .kpi-note {
        color: #98a2b3;
        font-size: 11px;
        margin-top: 3px;
    }
    .insight {
        background: white;
        border: 1px solid #e7eaf0;
        border-left: 5px solid #5267a9;
        border-radius: 12px;
        padding: 17px 19px;
        min-height: 125px;
        box-shadow: 0 3px 12px rgba(16,24,40,.04);
        margin-bottom: 10px;
    }
    .insight-title {
        font-size: 15px;
        font-weight: 750;
        color: #172033;
        margin-bottom: 7px;
    }
    .insight-text {
        font-size: 13px;
        line-height: 1.55;
        color: #475467;
    }
    .note-box {
        background: #eef3ff;
        border: 1px solid #dbe4ff;
        border-radius: 10px;
        padding: 12px 15px;
        color: #344054;
        font-size: 12px;
        line-height: 1.5;
    }
    .sidebar-note {
        background: #f5f7fb;
        border-radius: 10px;
        padding: 12px;
        font-size: 12px;
        color: #667085;
        line-height: 1.5;
    }
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e7eaf0;
        border-radius: 14px;
        padding: 10px 15px;
        box-shadow: 0 3px 12px rgba(16,24,40,.04);
    }
</style>
""", unsafe_allow_html=True)

# ---------- Data ----------
@st.cache_data
def load_data():
    cluster = pd.read_csv(DATA / "customer_cluster.csv")
    metrics = pd.read_csv(DATA / "overview_metrics.csv")
    monthly = pd.read_csv(DATA / "monthly_revenue.csv")
    return cluster, metrics, monthly

cluster_df, metrics_df, monthly_df = load_data()

segment_map = {
    0: "Pelanggan At Risk",
    1: "Pelanggan Regular",
    2: "Pelanggan VIP",
    3: "Pelanggan Loyal"
}
cluster_df["Segment"] = cluster_df["Cluster"].map(segment_map)
metric = dict(zip(metrics_df.metric, metrics_df.value))

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### Filter Dashboard")
    st.caption("Filter analisis pada tingkat pelanggan berdasarkan segmen.")
    selected = st.multiselect(
        "Segmen Pelanggan",
        list(segment_map.values()),
        default=list(segment_map.values())
    )
    st.markdown("---")
    st.markdown("**Model**")
    st.caption("K-Means • K = 4")
    st.caption("Fitur • Recency, Frequency, Monetary")
    st.caption("Graph • NetworkX")
    st.markdown("---")
    st.markdown(
        '<div class="sidebar-note">Dataset-level metrics such as transaction rows, '
        'unique invoices, revenue, and monthly revenue remain fixed when the customer '
        'segment filter changes.</div>',
        unsafe_allow_html=True
    )

filtered = cluster_df[cluster_df["Segment"].isin(selected)].copy()

# ---------- Hero ----------
st.markdown("""
<div class="hero">
    <div class="hero-title">Dashboard Analisis Pelanggan</div>
    <div class="hero-subtitle">
        Online Retail II · Segmentasi Pelanggan RFM · K-Means · Analisis Graph
    </div>
</div>
""", unsafe_allow_html=True)

# ---------- Overview ----------
st.markdown('<div class="section-title">Ringkasan Utama</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-desc">Ringkasan dataset dan segmen pelanggan yang sedang dipilih.</div>',
    unsafe_allow_html=True
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">Pelanggan Terpilih</div>
        <div class="kpi-value">{len(filtered):,}</div>
        <div class="kpi-note">Berubah sesuai filter segmen</div>
    </div>""", unsafe_allow_html=True)
with k2:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">Baris Transaksi</div>
        <div class="kpi-value">{int(metric['transaction_rows']):,}</div>
        <div class="kpi-note">Dataset bersih · tetap</div>
    </div>""", unsafe_allow_html=True)
with k3:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">Invoice Unik</div>
        <div class="kpi-value">{int(metric['unique_invoices']):,}</div>
        <div class="kpi-note">Tingkat dataset · tetap</div>
    </div>""", unsafe_allow_html=True)
with k4:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">Pendapatan</div>
        <div class="kpi-value">£{float(metric['total_revenue']):,.0f}</div>
        <div class="kpi-note">Tingkat dataset · tetap</div>
    </div>""", unsafe_allow_html=True)

fig_month = px.line(
    monthly_df, x="Month", y="Revenue", markers=True,
    title="Tren Pendapatan Bulanan"
)
fig_month.update_traces(line=dict(width=3), marker=dict(size=6))
fig_month.update_layout(
    xaxis_title="", yaxis_title="Pendapatan (£)", height=350,
    margin=dict(l=10, r=10, t=55, b=10),
    plot_bgcolor="white", paper_bgcolor="white"
)
st.plotly_chart(fig_month, use_container_width=True)

# ---------- Segmentation ----------
st.markdown('<div class="section-title">Segmentasi Pelanggan</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-desc">K-Means mengelompokkan pelanggan menjadi empat segmen berdasarkan karakteristik RFM.</div>',
    unsafe_allow_html=True
)

left, right = st.columns([1.05, 1.25])

with left:
    counts = (
        filtered.groupby(["Cluster", "Segment"], as_index=False)
        .size().rename(columns={"size": "Pelanggan"})
    )
    counts["Segment"] = pd.Categorical(
        counts["Segment"], categories=list(segment_map.values()), ordered=True
    )
    counts = counts.sort_values("Segment")
    fig_count = px.bar(
        counts, x="Segment", y="Pelanggan", color="Segment",
        title="Jumlah Pelanggan per Segmen", text="Pelanggan"
    )
    fig_count.update_traces(textposition="outside")
    fig_count.update_layout(
        showlegend=False, xaxis_title="", yaxis_title="Pelanggan",
        height=400, margin=dict(l=10,r=10,t=55,b=10),
        plot_bgcolor="white", paper_bgcolor="white"
    )
    st.plotly_chart(fig_count, use_container_width=True)

with right:
    summary = (
        filtered.groupby(["Cluster", "Segment"], as_index=False)
        .agg(
            Pelanggan=("Customer ID", "count"),
            Recency=("Recency", "mean"),
            Frequency=("Frequency", "mean"),
            Monetary=("Monetary", "mean")
        ).round(2)
    )
    summary["Segment"] = pd.Categorical(
        summary["Segment"], categories=list(segment_map.values()), ordered=True
    )
    summary = summary.sort_values("Segment")
    st.markdown("**Profil RFM berdasarkan segmen terpilih**")
    st.dataframe(summary, use_container_width=True, hide_index=True, height=350)

# ---------- RFM ----------
st.markdown('<div class="section-title">Perilaku Pelanggan Berdasarkan RFM</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-desc">Melihat perbedaan recency, frekuensi pembelian, dan nilai transaksi antar-segmen terpilih.</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)
with col1:
    fig_rm = px.scatter(
        filtered, x="Recency", y="Monetary", color="Segment",
        hover_data=["Customer ID", "Frequency"],
        title="Recency vs Monetary"
    )
    fig_rm.update_layout(
        height=430, xaxis_title="Recency (hari)", yaxis_title="Monetary (£)",
        margin=dict(l=10,r=10,t=55,b=10), plot_bgcolor="white", paper_bgcolor="white"
    )
    st.plotly_chart(fig_rm, use_container_width=True)

with col2:
    fig_fm = px.scatter(
        filtered, x="Frequency", y="Monetary", color="Segment",
        hover_data=["Customer ID", "Recency"],
        title="Frequency vs Monetary"
    )
    fig_fm.update_yaxes(type="log")
    fig_fm.update_layout(
        height=430, xaxis_title="Frequency", yaxis_title="Monetary (£, skala log)",
        margin=dict(l=10,r=10,t=55,b=10), plot_bgcolor="white", paper_bgcolor="white"
    )
    st.plotly_chart(fig_fm, use_container_width=True)

# ---------- Graph ----------
st.markdown('<div class="section-title">Analisis Graph</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-desc">Struktur hubungan konseptual antara empat cluster pelanggan.</div>',
    unsafe_allow_html=True
)

G = nx.Graph()
for c in sorted(segment_map):
    G.add_node(c)
G.add_edges_from([(0, 1), (1, 3), (3, 2)])
degree = nx.degree_centrality(G)

g1, g2 = st.columns([1.3, 1])

with g1:
    pos = {0: (0,0), 1: (1,0), 3: (2,0), 2: (3,0)}
    fig_g = go.Figure()

    for a, b in G.edges():
        x0, y0 = pos[a]
        x1, y1 = pos[b]
        fig_g.add_trace(go.Scatter(
            x=[x0, x1], y=[y0, y1], mode="lines",
            line=dict(width=3), hoverinfo="skip", showlegend=False
        ))

    nodes = list(G.nodes())
    xs = [pos[c][0] for c in nodes]
    ys = [pos[c][1] for c in nodes]
    labels = [f"Cluster {c}<br>{segment_map[c]}" for c in nodes]
    sizes = [90 if c in [1,3] else 70 for c in nodes]

    fig_g.add_trace(go.Scatter(
        x=xs, y=ys, mode="markers+text", text=labels,
        textposition="top center",
        marker=dict(size=sizes),
        hovertemplate=[
            f"Cluster {c}<br>Degree centrality: {degree[c]:.6f}<extra></extra>"
            for c in nodes
        ],
        showlegend=False
    ))
    fig_g.update_layout(
        title="Hubungan Antar-Cluster",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        height=390, margin=dict(l=20,r=20,t=55,b=20),
        plot_bgcolor="white", paper_bgcolor="white"
    )
    st.plotly_chart(fig_g, use_container_width=True)

with g2:
    centrality = pd.DataFrame({
        "Cluster": list(degree.keys()),
        "Segment": [segment_map[c] for c in degree.keys()],
        "Degree Centrality": [round(v, 6) for v in degree.values()]
    })
    centrality = centrality.sort_values("Degree Centrality", ascending=False)

    fig_dc = px.bar(
        centrality, x="Segment", y="Degree Centrality",
        text="Degree Centrality", title="Degree Centrality"
    )
    fig_dc.update_traces(textposition="outside")
    fig_dc.update_layout(
        yaxis_range=[0, 0.75], xaxis_title="", height=280,
        margin=dict(l=10,r=10,t=55,b=10),
        plot_bgcolor="white", paper_bgcolor="white"
    )
    st.plotly_chart(fig_dc, use_container_width=True)
    st.dataframe(centrality, use_container_width=True, hide_index=True, height=170)

st.markdown(
    '<div class="note-box"><b>Catatan interpretasi:</b> Graph merupakan representasi konseptual hubungan '
    'antar-cluster. Edge tidak menunjukkan transaksi langsung antar pelanggan.</div>',
    unsafe_allow_html=True
)

# ---------- Insight Bisnis ----------
st.markdown('<div class="section-title">Insight Bisnis</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-desc">Implikasi bisnis berdasarkan segmen pelanggan terpilih dan graph konseptual.</div>',
    unsafe_allow_html=True
)

all_summary = (
    cluster_df.groupby(["Cluster", "Segment"], as_index=False)
    .agg(
        Pelanggan=("Customer ID", "count"),
        Recency=("Recency", "mean"),
        Frequency=("Frequency", "mean"),
        Monetary=("Monetary", "mean")
    ).round(2)
)

if not selected:
    st.warning("Silakan pilih minimal satu segmen pelanggan pada sidebar.")
else:
    selected_summary = all_summary[all_summary["Segment"].isin(selected)].copy()

    insight_items = []
    for _, row in selected_summary.iterrows():
        segment = row["Segment"]
        if segment == "Pelanggan At Risk":
            insight_items.append((
                "At Risk",
                f"{int(row.Pelanggan):,} pelanggan dengan rata-rata Recency "
                f"{row.Recency:.2f} hari dan Frequency {row.Frequency:.2f}.",
                "Rekomendasi: lakukan kampanye re-engagement dan penawaran yang ditargetkan."
            ))
        elif segment == "Pelanggan Regular":
            insight_items.append((
                "Regular",
                f"{int(row.Pelanggan):,} pelanggan dengan rata-rata Frequency "
                f"{row.Frequency:.2f} dan Monetary £{row.Monetary:,.2f}.",
                "Rekomendasi: tingkatkan frekuensi pembelian melalui strategi growth dan cross-selling."
            ))
        elif segment == "Pelanggan VIP":
            insight_items.append((
                "VIP",
                f"{int(row.Pelanggan):,} pelanggan dengan rata-rata Frequency "
                f"{row.Frequency:.2f} dan Monetary £{row.Monetary:,.2f}.",
                "Rekomendasi: pertahankan pelanggan melalui penawaran personal dan layanan prioritas."
            ))
        elif segment == "Pelanggan Loyal":
            insight_items.append((
                "Loyal",
                f"{int(row.Pelanggan):,} pelanggan dengan rata-rata Frequency "
                f"{row.Frequency:.2f} dan Monetary £{row.Monetary:,.2f}.",
                "Rekomendasi: pertahankan pelanggan dan perkuat loyalitas."
            ))

    if insight_items:
        cols = st.columns(min(3, len(insight_items)))
        for i, (title, evidence, action) in enumerate(insight_items):
            with cols[i % len(cols)]:
                st.markdown(
                    f"""<div class="insight">
                        <div class="insight-title">{title}</div>
                        <div class="insight-text"><b>Bukti/Data Pendukung:</b> {evidence}</div>
                        <div class="insight-text" style="margin-top:8px;"><b>Rekomendasi Tindakan:</b> {action}</div>
                    </div>""",
                    unsafe_allow_html=True
                )

    if len(selected) == len(segment_map):
        graph_text = (
            f"Cluster 1 (Regular) dan Cluster 3 (Loyal) memiliki degree centrality tertinggi "
            f"({degree[1]:.6f}), yang menunjukkan posisi paling terhubung dalam graph konseptual."
        )
    else:
        selected_clusters = [c for c, name in segment_map.items() if name in selected]
        selected_cent = {c: degree[c] for c in selected_clusters}
        highest_cluster = max(selected_cent, key=selected_cent.get)
        graph_text = (
            f"Di antara segmen terpilih, Cluster {highest_cluster} "
            f"({segment_map[highest_cluster]}) memiliki degree centrality tertinggi "
            f"({degree[highest_cluster]:.6f}). Graph tetap menampilkan struktur keseluruhan."
        )

    st.markdown(
        f"""<div class="insight">
            <div class="insight-title">Posisi dalam Graph</div>
            <div class="insight-text"><b>Bukti/Data Pendukung:</b> {graph_text}</div>
            <div class="insight-text" style="margin-top:8px;">
                <b>Pemanfaatan Bisnis:</b> use graph position as an additional structural perspective,
                while customer value and behavior remain determined from RFM and clustering.
            </div>
        </div>""",
        unsafe_allow_html=True
    )

st.markdown("---")
st.caption(
    "Source: Assignment II analysis. Customer segmentation uses RFM + K-Means (K=4). "
    "Analisis Graph uses NetworkX and a conceptual cluster relationship structure."
)
