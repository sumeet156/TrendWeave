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
        "Upload a fashion photo and add a description or hashtags. "
        "TrendWeave identifies the garment, focuses colour analysis on the "
        "garment area, and compares it only with relevant catalogue products."
    )

    if final_metadata.empty:
        st.error("The prepared fashion dataset is not available.")
    else:
        st.success(f"Connected dataset: {len(final_metadata):,} records")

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
                "Description / hashtags",
                placeholder="#RedPolo #MensFashion #CasualWear",
                key="predictor_description"
            )
            st.caption(
                "Include the product type where possible, for example "
                "'red polo t-shirt' or '#RedPolo'."
            )

        def _normalise_text(value):
            value = str(value).lower()
            value = re.sub(r"[^a-z0-9]+", " ", value)
            return re.sub(r"\s+", " ", value).strip()

        def _tokens(value):
            stop_words = {
                "the", "and", "for", "with", "from", "this", "that",
                "fashion", "style", "wear", "look", "outfit", "new"
            }
            return {
                word for word in _normalise_text(value).split()
                if len(word) > 1 and word not in stop_words
            }

        def _detect_garment_colour(uploaded_image):
            """
            Estimate colour from the central upper garment region.
            Avoids using the whole image, so a white studio background
            is much less likely to become the detected garment colour.
            """
            rgb_image = uploaded_image.convert("RGB")
            width, height = rgb_image.size

            # The central upper portion usually contains the shirt/top.
            x1, x2 = int(width * 0.20), int(width * 0.80)
            y1, y2 = int(height * 0.12), int(height * 0.76)
            crop = rgb_image.crop((x1, y1, x2, y2)).resize((160, 160))

            hsv = np.asarray(crop.convert("HSV"), dtype=np.uint8)
            pixels = hsv.reshape(-1, 3).astype(np.int16)
            hue, saturation, value = pixels[:, 0], pixels[:, 1], pixels[:, 2]

            # Ignore white/grey background pixels and very dark noise.
            mask = (saturation >= 55) & (value >= 45)
            saturated = pixels[mask]

            if len(saturated) < 30:
                # Fallback: compare the centre crop against the image border.
                arr = np.asarray(crop, dtype=np.float32)
                border = np.concatenate([
                    arr[0, :, :], arr[-1, :, :],
                    arr[:, 0, :], arr[:, -1, :]
                ])
                background_rgb = np.median(border, axis=0)
                all_rgb = arr.reshape(-1, 3)
                distances = np.linalg.norm(all_rgb - background_rgb, axis=1)
                foreground = all_rgb[distances > 35]
                if len(foreground):
                    median_rgb = np.median(foreground, axis=0).astype(int)
                    r, g, b = median_rgb.tolist()
                    hex_value = "#{:02X}{:02X}{:02X}".format(r, g, b)
                    return _rgb_colour_name(r, g, b), hex_value
                return "Uncertain", "#808080"

            # Use the most common hue family, rather than the image-wide mean.
            h = saturated[:, 0]
            s = saturated[:, 1]
            v = saturated[:, 2]

            hue_degrees = h * 2.0
            hue_bins = {
                "red": ((hue_degrees < 15) | (hue_degrees >= 345)),
                "orange": ((hue_degrees >= 15) & (hue_degrees < 45)),
                "yellow": ((hue_degrees >= 45) & (hue_degrees < 70)),
                "green": ((hue_degrees >= 70) & (hue_degrees < 165)),
                "blue": ((hue_degrees >= 165) & (hue_degrees < 255)),
                "purple": ((hue_degrees >= 255) & (hue_degrees < 290)),
                "pink": ((hue_degrees >= 290) & (hue_degrees < 345))
            }
            counts = {name: int(mask_values.sum())
                      for name, mask_values in hue_bins.items()}
            detected = max(counts, key=counts.get)

            # Red-family shades are refined using RGB channel relationships.
            rgb_pixels = np.asarray(crop, dtype=np.uint8).reshape(-1, 3)
            selected_hues = hue_bins[detected]
            selected_rgb = rgb_pixels[mask][selected_hues]
            if len(selected_rgb):
                median_rgb = np.median(selected_rgb, axis=0).astype(int)
                r, g, b = median_rgb.tolist()
                hex_value = "#{:02X}{:02X}{:02X}".format(r, g, b)
            else:
                hex_value = "#808080"

            return detected.title(), hex_value

        def _rgb_colour_name(r, g, b):
            high = max(r, g, b)
            low = min(r, g, b)
            if high - low < 28:
                if high < 65:
                    return "Black"
                if high > 205:
                    return "White"
                return "Grey"
            if r > g * 1.25 and r > b * 1.20:
                return "Red"
            if r > g * 1.15 and g > b * 1.15:
                return "Orange"
            if g > r * 1.20 and g > b * 1.10:
                return "Green"
            if b > r * 1.15 and b > g * 1.08:
                return "Blue"
            return "Multicolour"

        def _identify_product_type(text):
            """
            Product type comes from the user's description/hashtags.
            Do not infer it from unrelated nearest catalogue rows.
            """
            value = _normalise_text(text)
            patterns = [
                ("polo t-shirt", r"\b(polo|poloshirt)\b"),
                ("t-shirt", r"\b(t shirt|tshirt|tee|t tees)\b"),
                ("shirt", r"\bshirt\b"),
                ("hoodie", r"\bhoodie|sweatshirt\b"),
                ("jeans", r"\bjeans|denim\b"),
                ("trousers", r"\btrouser|pants\b"),
                ("dress", r"\bdress\b"),
                ("skirt", r"\bskirt\b"),
                ("jacket", r"\bjacket|coat\b"),
                ("saree", r"\bsaree|sari\b"),
                ("kurta", r"\bkurta|kurti\b"),
                ("bra", r"\bbra|bralette\b"),
                ("shorts", r"\bshorts\b"),
                ("shoes", r"\bshoe|sneaker|footwear\b"),
                ("bag", r"\bbag|handbag|backpack\b")
            ]
            for label, pattern in patterns:
                if re.search(pattern, value):
                    return label
            return None

        def _category_mask(frame, product_type, category_column):
            if not product_type or not category_column:
                return pd.Series(False, index=frame.index)

            values = frame[category_column].fillna("").astype(str).str.lower()
            if product_type == "polo t-shirt":
                terms = ["polo", "tshirt", "t-shirt", "tee"]
            elif product_type == "t-shirt":
                terms = ["tshirt", "t-shirt", "tee", "polo"]
            elif product_type == "shirt":
                terms = ["shirt", "shirts"]
            elif product_type == "hoodie":
                terms = ["hoodie", "sweatshirt"]
            elif product_type == "jeans":
                terms = ["jean", "denim"]
            elif product_type == "trousers":
                terms = ["trouser", "pant"]
            elif product_type == "jacket":
                terms = ["jacket", "coat"]
            elif product_type == "bra":
                terms = ["bra", "bralette"]
            elif product_type == "shoes":
                terms = ["shoe", "sneaker", "footwear"]
            else:
                terms = [product_type]
            pattern = "|".join(re.escape(term) for term in terms)
            return values.str.contains(pattern, regex=True, na=False)

        if st.button("Predict trend potential", type="primary", key="run_predictor"):
            if photo is None:
                st.warning("Please upload a fashion photo.")
            elif not description.strip():
                st.warning(
                    "Please add a short description or hashtags that identify "
                    "the product, such as #RedPolo or 'red polo t-shirt'."
                )
            else:
                try:
                    image = Image.open(photo).convert("RGB")
                    detected_colour, colour_hex = _detect_garment_colour(image)
                    product_type = _identify_product_type(description)

                    name_col = next((c for c in [
                        "productDisplayName", "clean_name",
                        "product_name", "title"
                    ] if c in final_metadata.columns), None)

                    article_col = next((c for c in [
                        "articleType", "article_type", "subCategory",
                        "sub_category", "masterCategory", "category"
                    ] if c in final_metadata.columns), None)

                    colour_col = next((c for c in [
                        "baseColour", "base_color", "colour", "color"
                    ] if c in final_metadata.columns), None)

                    cluster_col = next((c for c in [
                        "cluster", "cluster_id", "style_cluster"
                    ] if c in final_metadata.columns), None)

                    if article_col is None:
                        st.error(
                            "The dataset has no article/category column. "
                            "Cannot safely filter unrelated products."
                        )
                    elif product_type is None:
                        st.warning(
                            "Product type could not be identified from the text. "
                            "Please include a product keyword such as polo, shirt, "
                            "hoodie, jeans, dress or bra. No random category will "
                            "be selected from catalogue matches."
                        )
                    else:
                        category_matches = _category_mask(
                            final_metadata, product_type, article_col
                        )
                        data = final_metadata.loc[category_matches].copy()

                        if data.empty:
                            st.warning(
                                f"No catalogue records were found for "
                                f"'{product_type}'. The system will not substitute "
                                "an unrelated category such as bras."
                            )
                        else:
                            text_columns = [
                                c for c in [name_col, article_col, colour_col]
                                if c
                            ]
                            corpus = data[text_columns].fillna("").astype(str).agg(
                                " ".join, axis=1
                            )

                            query_tokens = _tokens(description)
                            query_tokens.update(_tokens(product_type))
                            query_tokens.update(_tokens(detected_colour))

                            def _jaccard(row_text):
                                row_tokens = _tokens(row_text)
                                if not query_tokens or not row_tokens:
                                    return 0.0
                                return len(query_tokens & row_tokens) / max(
                                    1, len(query_tokens | row_tokens)
                                )

                            data["_text_similarity"] = corpus.apply(_jaccard)

                            if colour_col:
                                catalogue_colours = (
                                    data[colour_col].fillna("").astype(str).str.lower()
                                )
                                data["_colour_match"] = (
                                    catalogue_colours.str.contains(
                                        detected_colour.lower(),
                                        regex=False
                                    ).astype(float)
                                )
                            else:
                                data["_colour_match"] = 0.0

                            # Category has already been strictly filtered.
                            # Text and colour only rank products within that category.
                            data["_ranking_score"] = (
                                data["_text_similarity"] * 0.75
                                + data["_colour_match"] * 0.25
                            )
                            top = data.sort_values(
                                ["_ranking_score", "_text_similarity"],
                                ascending=False
                            ).head(20).copy()

                            best = (
                                float(top["_text_similarity"].max())
                                if not top.empty else 0.0
                            )
                            colour_share = (
                                float(top["_colour_match"].mean())
                                if not top.empty else 0.0
                            )
                            category_fit = 1.0 if not top.empty else 0.0
                            hashtag_tokens = {
                                token.lower()
                                for token in re.findall(r"#([A-Za-z0-9_]+)", description)
                            }

                            # This is a catalogue-alignment heuristic, not a
                            # measured forecast of future popularity.
                            score = int(round(
                                50 * best
                                + 25 * colour_share
                                + 15 * category_fit
                                + min(10, len(hashtag_tokens) * 2)
                            ))
                            score = max(0, min(100, score))
                            level = (
                                "HIGH" if score >= 70 else
                                "MEDIUM" if score >= 45 else "LOW"
                            )

                            st.divider()
                            st.subheader("Trend potential estimate")
                            a, b, c = st.columns(3)
                            a.metric("Catalogue alignment", f"{score}/100")
                            b.metric("Product identified", product_type.title())
                            c.metric("Best text match", f"{best * 100:.1f}%")

                            if level == "HIGH":
                                st.success(
                                    "Strong alignment with products in the "
                                    "matching catalogue category."
                                )
                            elif level == "MEDIUM":
                                st.warning(
                                    "Moderate alignment with products in the "
                                    "matching catalogue category."
                                )
                            else:
                                st.info(
                                    "Limited catalogue alignment. This does not "
                                    "mean the product cannot become popular."
                                )

                            st.write(
                                f"**Garment colour estimate:** "
                                f"{detected_colour} ({colour_hex})"
                            )
                            st.write(
                                f"**Identified product type:** {product_type.title()}"
                            )
                            st.write(
                                f"**Catalogue category used:** {article_col} "
                                f"(filtered before similarity ranking)"
                            )
                            st.write(
                                f"**Relevant catalogue records:** {len(data):,}"
                            )
                            st.write(
                                f"**Hashtags detected:** "
                                f"{', '.join('#' + tag for tag in sorted(hashtag_tokens))}"
                                if hashtag_tokens else
                                "**Hashtags detected:** None"
                            )

                            st.subheader("Relevant catalogue colour distribution")
                            if colour_col:
                                palette_counts = (
                                    data[colour_col].dropna().astype(str)
                                    .value_counts().head(6)
                                )
                                if not palette_counts.empty:
                                    st.bar_chart(palette_counts)
                                else:
                                    st.caption(
                                        f"Detected garment colour: {detected_colour}"
                                    )
                            else:
                                st.caption(
                                    f"Detected garment colour: {detected_colour}"
                                )

                            st.subheader("Similar catalogue products")
                            display_columns = [
                                c for c in [
                                    name_col, article_col, colour_col, cluster_col
                                ] if c
                            ]
                            display = top[display_columns].copy()
                            display.insert(
                                0, "Text similarity (%)",
                                (top["_text_similarity"] * 100).round(1).values
                            )
                            display.insert(
                                1, "Colour match",
                                top["_colour_match"].map(
                                    {1.0: "Yes", 0.0: "No"}
                                ).values
                            )
                            st.dataframe(
                                display,
                                width="stretch",
                                hide_index=True
                            )

                            st.info(
                                "Important: this score measures similarity and "
                                "representation in the available historical "
                                "catalogue. It is not a validated probability of "
                                "future popularity and does not use live social "
                                "media engagement or real-time sales data."
                            )

                except Exception as exc:
                    st.error(f"Prediction failed: {exc}")

st.divider()
st.caption("TrendWeave • Enhancement dashboard • Reads original project exports and separately prepared governance data")



