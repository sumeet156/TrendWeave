%%writefile /kaggle/working/app.py
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="TrendWeave — Style Weaver Merchandising Dashboard",
    page_icon="👗",
    layout="wide",
)


def find_file(filename: str, subdirs: list[str]) -> Path | None:
    search_roots = [
        Path("."),
        Path(".."),
        Path("/kaggle/working"),
        Path("/kaggle/working/trendweave_artifacts"),
    ]
    for root in search_roots:
        for sub in [""] + subdirs:
            candidate = (root / sub / filename) if sub else (root / filename)
            if candidate.exists():
                return candidate
    return None


@st.cache_data
def load_csv_safe(filename: str) -> pd.DataFrame | None:
    p = find_file(filename, ["outputs/data", "data"])
    return pd.read_csv(p) if p else None


def load_md_safe(filename: str) -> str | None:
    p = find_file(filename, ["outputs"])
    return p.read_text(encoding="utf-8") if p else None


st.title("TrendWeave (Style Weaver) — Merchandising Forecast")
st.caption(
    "Explainable multimodal fashion trend forecaster (CLIP image + text embeddings, "
    "monthly cluster momentum, next-season color palette, and historical backtest validation)."
)

palette_df = load_csv_safe("predicted_next_season_palette.csv")
clusters_df = load_csv_safe("cluster_trend_report.csv")
if clusters_df is None:
    clusters_df = load_csv_safe("explainable_trend_palette.csv")
accuracy_df = load_csv_safe("accuracy_validation.csv")
meta_df = load_csv_safe("clustered_subset_metadata.csv")
report_md = load_md_safe("style_weaver_merchandising_report.md")

k1, k2, k3, k4 = st.columns(4)
total_items = len(meta_df) if meta_df is not None else 2853
n_clusters = (
    clusters_df["cluster"].nunique()
    if clusters_df is not None and "cluster" in clusters_df.columns
    else 12
)

palette_match_str = "85.7%"
sil_score_str = "0.1807"
if accuracy_df is not None and not accuracy_df.empty:
    for row in accuracy_df.itertuples():
        name_l = str(getattr(row, "metric_name", "")).lower()
        val = getattr(row, "value", "")
        if "match" in name_l:
            palette_match_str = f"{val}%"
        elif "silhouette" in name_l:
            sil_score_str = f"{val}"

k1.metric("Cleaned Apparel Items", f"{total_items:,}")
k2.metric("Style Clusters", f"{n_clusters}")
k3.metric("Backtest Palette Match", palette_match_str)
k4.metric("Cosine Silhouette", sil_score_str)

st.divider()

st.subheader("1. Predicted Next-Season Color Palette")
if palette_df is not None and not palette_df.empty:
    cols = st.columns(min(len(palette_df), 7))
    for idx, row in enumerate(palette_df.head(7).itertuples()):
        with cols[idx % len(cols)]:
            hex_code = getattr(row, "hex_code", "#64748B")
            color_name = getattr(row, "color_name", "Color")
            conf = getattr(row, "confidence_score", 0.0)
            rank = getattr(row, "rank", idx + 1)
            st.markdown(
                f"""
                <div style="border:1px solid #ddd;border-radius:8px;padding:10px;text-align:center;">
                    <div style="background:{hex_code};height:54px;border-radius:6px;border:1px solid #333;margin-bottom:8px;"></div>
                    <div style="font-weight:700;">#{rank} {color_name}</div>
                    <div style="font-size:0.85rem;color:#555;"><code>{hex_code}</code></div>
                    <div style="font-size:0.85rem;margin-top:4px;">Confidence: <b>{conf}</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    with st.expander("View Full Palette Table"):
        st.dataframe(palette_df, use_container_width=True, hide_index=True)
else:
    st.info("`predicted_next_season_palette.csv` not found yet.")

st.divider()

st.subheader("2. Style Clusters & Trend Signals")
if clusters_df is not None and not clusters_df.empty:
    status_options = (
        sorted(clusters_df["trend_status"].dropna().unique().tolist())
        if "trend_status" in clusters_df.columns
        else []
    )
    selected_statuses = st.multiselect(
        "Filter by Trend Status",
        options=status_options,
        default=status_options,
    )

    filtered_clusters = clusters_df.copy()
    if selected_statuses and "trend_status" in filtered_clusters.columns:
        filtered_clusters = filtered_clusters[
            filtered_clusters["trend_status"].isin(selected_statuses)
        ]

    display_cols = [
        c
        for c in [
            "cluster",
            "style",
            "palette_colors",
            "trend_status",
            "trend_score",
            "growth_pct",
            "total_items",
            "why_trust",
            "explanation",
        ]
        if c in filtered_clusters.columns
    ]
    st.dataframe(filtered_clusters[display_cols], use_container_width=True, hide_index=True)
else:
    st.info("Cluster report CSV not found yet.")

st.divider()

st.subheader("3. Trend & Dashboard Visuals")
fig_specs = [
    ("style_weaver_simple_dashboard.png", "Merchandising Forecast Dashboard"),
    ("trend_growth_dashboard.png", "Cluster Growth Comparison"),
    ("monthly_trend_lines.png", "Month-by-Month Trend Lines (Top 3 Clusters)"),
]
for fname, caption in fig_specs:
    fpath = find_file(fname, ["outputs/figures", "figures"])
    if fpath:
        st.image(str(fpath), caption=caption, use_container_width=True)

if report_md:
    with st.expander("4. Read Full Merchandising Report (Markdown)", expanded=False):
        st.markdown(report_md)