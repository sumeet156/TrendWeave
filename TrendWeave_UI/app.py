from pathlib import Path
import json
import pandas as pd
import numpy as np
import re
from PIL import Image
import streamlit as st

st.set_page_config(
    page_title="TrendWeave | Fashion Intelligence",
    page_icon="🎨",
    layout="wide"
)


# TRENDWEAVE_PREMIUM_THEME
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

:root {
    --tw-bg: #f6f5f0;
    --tw-ink: #20231f;
    --tw-muted: #777b70;
    --tw-accent: #c5f36b;
    --tw-card: #ffffff;
}

.stApp {
    background: var(--tw-bg);
    color: var(--tw-ink);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(246,245,240,.9);
}

[data-testid="stSidebar"] {
    background: #20231f;
    border-right: 1px solid #353a32;
}

[data-testid="stSidebar"] * {
    color: #f5f5ed !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #bfc5b8 !important;
}

[data-testid="stSidebar"] label {
    color: #f5f5ed !important;
    font-weight: 600;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,.045);
    border-radius: 10px;
    padding: 9px 12px;
    margin: 3px 0;
    transition: .2s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(197,243,107,.15);
}

h1, h2, h3 {
    color: var(--tw-ink) !important;
    font-family: 'Playfair Display', Georgia, serif !important;
    letter-spacing: -.6px;
}

h1 { font-size: 2.8rem !important; }
h2 { font-size: 2rem !important; }
h3 { font-size: 1.35rem !important; }

p, label, span, div {
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e9e9df;
    padding: 20px;
    border-radius: 17px;
    box-shadow: 0 5px 18px rgba(32,35,31,.035);
}

[data-testid="stMetricLabel"] {
    color: #777b70 !important;
    font-size: .85rem;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #20231f !important;
    font-weight: 800;
}

.stButton > button,
.stDownloadButton > button {
    background: #20231f;
    color: white;
    border: 1px solid #20231f;
    border-radius: 11px;
    padding: .65rem 1.2rem;
    font-weight: 700;
    transition: .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #c5f36b;
    color: #20231f;
    border-color: #c5f36b;
    transform: translateY(-1px);
}

input, textarea, [data-baseweb="select"] {
    border-radius: 10px !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #e8e8df;
    border-radius: 13px;
    overflow: hidden;
}

[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #aeb49f;
    border-radius: 16px;
    padding: 15px;
}

hr {
    border-color: #e4e4da !important;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

[data-testid="stImage"] img {
    border-radius: 15px;
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

.stCaption {
    color: #777b70;
}

@media (max-width: 768px) {
    h1 { font-size: 2rem !important; }
    h2 { font-size: 1.6rem !important; }
    .block-container {
        padding: 1rem;
    }
}
/* Sidebar title: keep TrendWeave on one line */
[data-testid="stSidebar"] h1 {
    font-size: 1.65rem !important;
    white-space: nowrap !important;
    overflow-wrap: normal !important;
    letter-spacing: -1px !important;
}
</style>
""", unsafe_allow_html=True)

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent / "TrendWeave"
DATA = PROJECT / "outputs" / "data"
FIGURES = PROJECT / "outputs" / "figures"
FINAL_DATA = ROOT / "governance" / "styles_final.csv"

def load_csv(filename):
    path = DATA / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception as exc:
        st.error(f"Could not read {filename}: {exc}")
        return pd.DataFrame()

palette = load_csv("predicted_next_season_palette.csv")
explainable = load_csv("explainable_trend_palette.csv")
trends = load_csv("cluster_trend_report.csv")
accuracy = load_csv("accuracy_validation.csv")
metadata = load_csv("clustered_subset_metadata.csv")

@st.cache_data
def load_final_dataset():
    if not FINAL_DATA.exists():
        return pd.DataFrame()
    return pd.read_csv(FINAL_DATA, low_memory=False)

final_metadata = load_final_dataset()

def metric_value(name):
    if accuracy.empty:
        return "N/A"
    found = accuracy[accuracy["metric_name"].astype(str) == name]
    return str(found.iloc[0]["value"]) if not found.empty else "N/A"

def show_table(df, columns=None):
    if df.empty:
        st.info("This output is not available yet.")
    else:
        st.dataframe(
            df[columns] if columns else df,
            width="stretch",
            hide_index=True
        )

st.title("🎨 TrendWeave")
st.caption("Fashion intelligence • Palette forecasting • Explainable style clusters")
st.markdown(
    "Explore predicted colours, understand style clusters, and inspect the "
    "evidence behind the trend reports."
)

with st.sidebar:
    st.title("TrendWeave")
    page = st.radio(
        "Navigate",
        ["Overview", "Next-season palette", "Style clusters",
         "Trend analysis", "Validation", "Data governance", "Clean dataset explorer", "Trend Predictor"]
    )
    st.divider()
    st.caption("Data source: exported outputs from the original TrendWeave project.")
    st.caption("This dashboard reads existing files; it does not rerun the ML pipeline.")

if page == "Overview":
    st.subheader("Project overview")
    a, b, c, d = st.columns(4)
    a.metric("Analysed items", f"{len(metadata):,}" if not metadata.empty else "N/A")
    b.metric("Style clusters", str(trends["cluster"].nunique()) if "cluster" in trends else "N/A")
    c.metric("Palette match", f"{metric_value('Palette Color Match (%)')}%" if metric_value("Palette Color Match (%)") != "N/A" else "N/A")
    d.metric("Silhouette score", metric_value("Cosine Silhouette Score"))

    st.divider()
    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("### Predicted colour palette")
        if not palette.empty and {"color_name", "hex_code"}.issubset(palette.columns):
            cols = st.columns(min(4, len(palette)))
            for i, (_, item) in enumerate(palette.iterrows()):
                with cols[i % len(cols)]:
                    color = str(item["hex_code"])
                    st.markdown(
                        f'<div style="height:64px;border-radius:10px;'
                        f'background:{color};border:1px solid #999"></div>',
                        unsafe_allow_html=True
                    )
                    st.write(f"**{item['color_name']}**")
                    st.caption(color)
        else:
            st.info("Palette output not available.")
    with right:
        st.markdown("### Existing project visual")
        image_path = FIGURES / "style_weaver_simple_dashboard.png"
        if image_path.exists():
            st.image(str(image_path), width="stretch")
        else:
            st.info("Dashboard image not found.")

    st.markdown("### What this dashboard contains")
    st.write(
        "- Next-season colour predictions and confidence scores.\n"
        "- Style clusters with growth and trend explanations.\n"
        "- Validation metrics exported by the existing project.\n"
        "- Data-source and privacy governance status."
    )

elif page == "Next-season palette":
    st.subheader("Next-season colour palette")
    st.write("Predictions shown below are loaded from the existing model output.")
    if palette.empty:
        st.warning("predicted_next_season_palette.csv was not found.")
    else:
        for _, item in palette.iterrows():
            color = str(item.get("hex_code", "#cccccc"))
            name = str(item.get("color_name", "Unknown"))
            rank = item.get("rank", "")
            confidence = item.get("confidence_score", None)
            count = item.get("dataset_items", None)
            rationale = str(item.get("rationale", ""))
            x, y = st.columns([1, 5])
            with x:
                st.markdown(
                    f'<div style="height:74px;width:90px;border-radius:9px;'
                    f'background:{color};border:1px solid #999"></div>',
                    unsafe_allow_html=True
                )
                st.caption(color)
            with y:
                st.markdown(f"**#{rank} — {name}**")
                if confidence is not None:
                    st.progress(max(0.0, min(1.0, float(confidence))))
                    st.caption(f"Confidence score: {float(confidence):.0%}")
                if pd.notna(count):
                    st.caption(f"Items represented: {count}")
                st.write(rationale)
            st.divider()
        show_table(palette)

elif page == "Style clusters":
    st.subheader("Style cluster explorer")
    if trends.empty:
        st.warning("Cluster trend report is unavailable.")
    else:
        options = sorted(trends["cluster"].dropna().astype(str).unique())
        selected = st.selectbox("Choose a cluster", options)
        chosen = trends[trends["cluster"].astype(str) == selected]
        if not chosen.empty:
            item = chosen.iloc[0]
            a, b, c = st.columns(3)
            a.metric("Style", str(item.get("style", "N/A")))
            b.metric("Total items", str(item.get("total_items", "N/A")))
            c.metric("Trend status", str(item.get("trend_status", "N/A")))
            st.markdown("**Cluster palette:** " + str(item.get("palette_colors", "N/A")))
            st.markdown("**Explanation**")
            st.write(item.get("explanation", "No explanation available."))
            st.markdown("**Why this trend report can be trusted**")
            st.write(item.get("why_trust", "No supporting details available."))

        if not metadata.empty and "cluster" in metadata.columns:
            subset = metadata[metadata["cluster"].astype(str) == selected]
            st.markdown(f"### Example catalogue items ({len(subset)})")
            cols = [c for c in [
                "productDisplayName", "articleType", "baseColour",
                "season", "year", "centroid_sim"
            ] if c in subset.columns]
            show_table(subset[cols].head(30))

elif page == "Trend analysis":
    st.subheader("Cluster trend analysis")
    if trends.empty:
        st.warning("Cluster trend report is unavailable.")
    else:
        display_cols = [
            c for c in ["cluster", "style", "palette_colors", "total_items",
                        "growth_pct", "trend_score", "trend_status"]
            if c in trends.columns
        ]
        show_table(trends[display_cols])
        if {"style", "growth_pct"}.issubset(trends.columns):
            chart = trends[["style", "growth_pct"]].copy()
            chart["growth_pct"] = pd.to_numeric(chart["growth_pct"], errors="coerce")
            chart = chart.dropna().set_index("style")
            if not chart.empty:
                st.markdown("### Reported cluster growth")
                st.bar_chart(chart)
    image_path = FIGURES / "monthly_trend_lines.png"
    if image_path.exists():
        st.markdown("### Monthly trend lines")
        st.image(str(image_path), width="stretch")
    st.caption(
        "Historical catalogue windows are not the same as a live social-media "
        "trend feed. Interpret growth in the context of the source data and time range."
    )

elif page == "Validation":
    st.subheader("Model validation")
    if accuracy.empty:
        st.warning("Validation metrics are unavailable.")
    else:
        for _, row in accuracy.iterrows():
            st.markdown(f"**{row.get('metric_name', 'Metric')}**")
            st.metric("Reported value", str(row.get("value", "N/A")))
            st.write(row.get("details", ""))
            st.divider()
    st.warning(
        "These are the metrics recorded in the project's validation CSV. "
        "Confirm the evaluation split, baseline, and calculation procedure "
        "before presenting them as independently verified performance."
    )

elif page == "Clean dataset explorer":
    st.subheader("Clean Fashion Dataset Explorer")
    st.caption("Prepared governance dataset: governance/styles_final.csv")

    if final_metadata.empty:
        st.error("Final dataset not found or empty.")
    else:
        a, b, c, d = st.columns(4)
        a.metric("Clean records", f"{len(final_metadata):,}")
        b.metric("Columns", len(final_metadata.columns))
        c.metric(
            "Product categories",
            final_metadata["masterCategory"].nunique()
            if "masterCategory" in final_metadata else "N/A"
        )
        d.metric(
            "Unique colours",
            final_metadata["baseColour"].nunique()
            if "baseColour" in final_metadata else "N/A"
        )

        st.markdown("### Filter products")
        filtered = final_metadata.copy()

        for column, label in [
            ("masterCategory", "Product category"),
            ("articleType", "Article type"),
            ("baseColour", "Base colour"),
            ("gender", "Gender"),
            ("season", "Season")
        ]:
            if column in filtered.columns:
                values = sorted(filtered[column].dropna().astype(str).unique())
                selected = st.multiselect(label, values, key=f"filter_{column}")
                if selected:
                    filtered = filtered[filtered[column].astype(str).isin(selected)]

        search = st.text_input("Search product names")
        if search and "productDisplayName" in filtered.columns:
            filtered = filtered[
                filtered["productDisplayName"].astype(str).str.contains(
                    search, case=False, na=False
                )
            ]

        st.write(f"Showing {len(filtered):,} matching records")
        st.dataframe(filtered.head(1000), width="stretch", hide_index=True)

        if "masterCategory" in final_metadata.columns:
            st.markdown("### Product category distribution")
            st.bar_chart(
                final_metadata["masterCategory"].fillna("Unknown").value_counts().head(10)
            )

        st.download_button(
            "Download filtered CSV",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="trendweave_filtered_dataset.csv",
            mime="text/csv"
        )

elif page == "Data governance":
    st.subheader("Data sources, privacy and compliance")

    registry_path = ROOT / "governance" / "source_registry.json"
    report_path = ROOT / "reports" / "governance_audit.txt"

    registry = {"sources": []}

    if registry_path.exists():
        try:
            registry = json.loads(
                registry_path.read_text(encoding="utf-8-sig")
            )
        except Exception as exc:
            st.error(f"Could not read source registry: {exc}")

    sources = registry.get("sources", [])
    approved = sum(
        1 for source in sources
        if source.get("permission_status") == "verified_permitted"
    )
    pending = len(sources) - approved

    col1, col2, col3 = st.columns(3)
    col1.metric("Registered sources", len(sources))
    col2.metric("Approved sources", approved)
    col3.metric("Pending verification", pending)

    st.markdown("### Registered data sources")

    if sources:
        display_sources = []
        for source in sources:
            display_sources.append({
                "Source": source.get("source_name", "Unknown"),
                "Publisher": source.get("publisher", "Unknown"),
                "Permission": source.get("permission_status", "unknown"),
                "Licence": source.get("license_name", "Unknown"),
                "Personal data review": source.get(
                    "personal_data_removed", "Not verified"
                )
            })

        st.dataframe(
            pd.DataFrame(display_sources),
            width="stretch",
            hide_index=True
        )
    else:
        st.warning("No sources registered.")

    st.markdown("### Privacy screening")
    st.info(
        "The current audit scanned productDisplayName, clean_name and vlm_text. "
        "It found zero email and phone pattern matches. This is preliminary "
        "screening, not proof that all personal data has been removed."
    )

    st.markdown("### Latest governance audit")
    if report_path.exists():
        st.code(
            report_path.read_text(encoding="utf-8-sig"),
            language="text"
        )
    else:
        st.warning("Run governance/audit_dataset.py to generate the report.")

    st.markdown("### Governance policy")
    st.write(
        "Only sources with verified reuse permission can be approved. "
        "Unknown permissions remain unapproved. Every source must have "
        "documented provenance, licence terms, attribution and privacy review."
    )


elif page == "Trend Predictor":
    st.subheader("Fashion Trend Predictor")
    st.write(
        "Upload a fashion photo and describe the style to estimate "
        "its similarity and representation in the available fashion catalogue."
    )

    if final_metadata.empty:
        st.error("The prepared fashion dataset is not available.")
    else:
        st.success(f"Connected dataset: {len(final_metadata):,} records")

        colours = {
            "black": (20, 20, 20), "white": (245, 245, 245),
            "grey": (128, 128, 128), "beige": (210, 190, 150),
            "brown": (120, 75, 40), "blue": (50, 100, 180),
            "navy": (25, 40, 90), "red": (190, 35, 45),
            "pink": (230, 140, 170), "green": (50, 130, 75),
            "yellow": (230, 205, 50), "orange": (220, 115, 35),
            "purple": (115, 65, 145), "cream": (240, 225, 190),
            "maroon": (100, 25, 45), "olive": (125, 125, 45)
        }

        left, right = st.columns(2)

        with left:
            photo = st.file_uploader(
                "Upload fashion photo",
                type=["jpg", "jpeg", "png", "webp"],
                key="predictor_photo"
            )
            if photo:
                st.image(photo, width=300)

        with right:
            description = st.text_area(
                "Describe your fashion style",
                placeholder="Oversized beige jacket, black trousers, minimal sneakers...",
                key="predictor_description"
            )

        if st.button("Predict trend potential", type="primary", key="run_predictor"):
            if photo is None or not description.strip():
                st.warning("Please upload a photo and enter a description.")
            else:
                try:
                    image = Image.open(photo).convert("RGB")
                    image.thumbnail((120, 120))
                    pixels = np.asarray(image).reshape(-1, 3)
                    rgb = np.median(pixels, axis=0)

                    detected_colour = min(
                        colours,
                        key=lambda name: np.linalg.norm(
                            np.array(colours[name]) - rgb
                        )
                    )
                    hex_code = "#{:02X}{:02X}{:02X}".format(
                        *rgb.astype(int)
                    )

                    name_col = next((c for c in [
                        "productDisplayName", "clean_name",
                        "product_name", "title"
                    ] if c in final_metadata.columns), None)

                    category_col = next((c for c in [
                        "articleType", "subCategory",
                        "masterCategory", "category"
                    ] if c in final_metadata.columns), None)

                    colour_col = next((c for c in [
                        "baseColour", "base_color", "colour"
                    ] if c in final_metadata.columns), None)

                    cluster_col = next((c for c in [
                        "cluster", "cluster_id", "style_cluster"
                    ] if c in final_metadata.columns), None)

                    columns = [
                        c for c in [name_col, category_col, colour_col]
                        if c
                    ]

                    if not columns:
                        st.error("No usable product text columns were found.")
                    else:
                        data = final_metadata.dropna(
                            subset=columns, how="all"
                        ).copy()

                        corpus = data[columns].fillna("").astype(str).agg(
                            " ".join, axis=1
                        )

                        def tokens(value):
                            return set(re.findall(
                                r"[a-z0-9]+", str(value).lower()
                            ))

                        query_words = tokens(
                            description + " " + detected_colour
                        )

                        if not query_words:
                            st.warning("Enter a meaningful fashion description.")
                        else:
                            similarities = corpus.apply(
                                lambda value: len(
                                    query_words & tokens(value)
                                ) / max(
                                    1, len(query_words | tokens(value))
                                )
                            )

                            data["_similarity"] = similarities
                            top = data.nlargest(20, "_similarity")
                            best = (
                                float(top["_similarity"].max())
                                if len(top) else 0
                            )

                            similarity_points = min(45, best * 100)
                            colour_points = 0

                            if colour_col and len(top):
                                colour_points = min(
                                    20,
                                    20 * top[colour_col].fillna("").astype(str)
                                    .str.lower().str.contains(
                                        detected_colour, regex=False
                                    ).mean()
                                )

                            category = "Fashion"
                            category_points = 10

                            if category_col and len(top):
                                values = top[category_col].dropna().astype(str)
                                if len(values):
                                    category = values.mode().iloc[0]
                                    share = (
                                        data[category_col].fillna("").astype(str)
                                        .str.lower() == category.lower()
                                    ).mean()
                                    category_points = min(20, share * 100)

                            cluster = "Not available"
                            cluster_points = 5

                            if cluster_col and len(top):
                                values = top[cluster_col].dropna().astype(str)
                                if len(values):
                                    cluster = values.mode().iloc[0]
                                    cluster_points = 15 * (
                                        values == cluster
                                    ).mean()

                            score = min(100, max(0, int(round(
                                similarity_points + colour_points
                                + category_points + cluster_points
                            ))))

                            level = (
                                "HIGH" if score >= 70 else
                                "MEDIUM" if score >= 45 else "LOW"
                            )

                            st.divider()
                            st.subheader("Trend potential estimate")

                            a, b, c = st.columns(3)
                            a.metric("Trend potential", level)
                            b.metric("Heuristic score", f"{score}/100")
                            c.metric("Best catalogue text match", f"{best*100:.1f}%")

                            if level == "HIGH":
                                st.success("HIGH catalogue-based trend potential")
                            elif level == "MEDIUM":
                                st.warning("MEDIUM catalogue-based trend potential")
                            else:
                                st.info("LOW catalogue-based trend potential")

                            st.write(
                                "**Image colour detected:** "
                                f"{detected_colour.title()} ({hex_code})"
                            )
                            st.write(f"**Matching category:** {category}")
                            st.write(f"**Matching cluster:** {cluster}")

                            st.subheader("Suggested colour palette")
                            if colour_col:
                                palette = (
                                    top[colour_col].dropna().astype(str)
                                    .value_counts().head(5).index.tolist()
                                )
                                st.write(
                                    " | ".join(palette)
                                    if palette else detected_colour.title()
                                )
                            else:
                                st.write(detected_colour.title())

                            st.subheader("Similar catalogue products")
                            display_columns = [
                                c for c in [
                                    name_col, category_col,
                                    colour_col, cluster_col
                                ] if c
                            ]
                            st.dataframe(
                                top[display_columns],
                                width="stretch",
                                hide_index=True
                            )

                            st.info(
                                "Experimental heuristic only. The image analysis "
                                "currently detects dominant colour, and text "
                                "matching uses word overlap. This is not a trained "
                                "future-popularity model, a real-time trend "
                                "measurement, or a validated probability."
                            )

                except Exception as exc:
                    st.error(f"Prediction failed: {exc}")

st.divider()
st.caption("TrendWeave • Enhancement dashboard • Reads original project exports and separately prepared governance data")



