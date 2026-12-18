from pathlib import Path
import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
MONETA = ROOT.parent

DATA_PATHS = [
    MONETA / "TrendWeave_Enhancement" / "governance" / "styles_final.csv",
    MONETA / "TrendWeave_Enhancement" / "governance" / "styles_clean.csv",
    MONETA / "TrendWeave" / "outputs" / "data" / "clustered_subset_metadata.csv"
]

COLOURS = {
    "black": (20,20,20), "white": (245,245,245),
    "grey": (128,128,128), "gray": (128,128,128),
    "beige": (210,190,150), "brown": (120,75,40),
    "blue": (50,100,180), "navy": (25,40,90),
    "red": (190,35,45), "pink": (230,140,170),
    "green": (50,130,75), "yellow": (230,205,50),
    "orange": (220,115,35), "purple": (115,65,145),
    "cream": (240,225,190), "maroon": (100,25,45),
    "olive": (125,125,45)
}

st.set_page_config(page_title="TrendWeave Predictor", page_icon="👗", layout="wide")

@st.cache_data
def load_data(path):
    return pd.read_csv(path, low_memory=False)

def find_column(df, options):
    for col in options:
        if col in df.columns:
            return col
    return None

def detect_colour(file):
    img = Image.open(file).convert("RGB")
    img.thumbnail((120,120))
    pixels = np.asarray(img).reshape(-1,3)
    rgb = np.median(pixels, axis=0)
    name = min(
        COLOURS,
        key=lambda c: np.linalg.norm(np.array(COLOURS[c])-rgb)
    )
    hex_code = "#{:02X}{:02X}{:02X}".format(*rgb.astype(int))
    return name, hex_code


def analyse(df, description, colour):
    name_col = find_column(df, [
        "productDisplayName", "clean_name", "product_name", "title"
    ])
    category_col = find_column(df, [
        "articleType", "subCategory", "masterCategory", "category"
    ])
    colour_col = find_column(df, ["baseColour", "base_color", "colour"])
    cluster_col = find_column(df, ["cluster", "cluster_id", "style_cluster"])

    columns = [c for c in [name_col, category_col, colour_col] if c]
    if not columns:
        raise ValueError("No usable product text columns found.")

    data = df.dropna(subset=columns, how="all").copy()
    corpus = data[columns].fillna("").astype(str).agg(" ".join, axis=1)

    def tokens(text):
        return set(re.findall(r"[a-z0-9]+", str(text).lower()))

    query_words = tokens(description + " " + colour)
    if not query_words:
        raise ValueError("Enter a meaningful fashion description.")

    scores = corpus.apply(
        lambda text: len(query_words & tokens(text)) /
        max(1, len(query_words | tokens(text)))
    )

    data["_similarity"] = scores
    top = data.nlargest(20, "_similarity")
    best = float(top["_similarity"].max()) if len(top) else 0

    similarity_points = min(45, best * 100)
    colour_points = 0

    if colour_col and len(top):
        colour_points = min(
            20,
            20 * top[colour_col].fillna("").astype(str)
            .str.lower().str.contains(colour, regex=False).mean()
        )

    category = "Fashion"
    category_points = 10

    if category_col and len(top):
        values = top[category_col].dropna().astype(str)
        if len(values):
            category = values.mode().iloc[0]
            share = (
                data[category_col].fillna("").astype(str).str.lower()
                == category.lower()
            ).mean()
            category_points = min(20, share * 100)

    cluster = "Not available"
    cluster_points = 5

    if cluster_col and len(top):
        values = top[cluster_col].dropna().astype(str)
        if len(values):
            cluster = values.mode().iloc[0]
            cluster_points = 15 * (values == cluster).mean()

    score = min(100, max(0, int(round(
        similarity_points + colour_points +
        category_points + cluster_points
    ))))

    level = "HIGH" if score >= 70 else (
        "MEDIUM" if score >= 45 else "LOW"
    )

    palette = []
    if colour_col:
        palette = top[colour_col].dropna().astype(str).value_counts().head(5).index.tolist()

    display_columns = [c for c in [
        name_col, category_col, colour_col, cluster_col
    ] if c]

    return score, level, category, cluster, palette, top[display_columns], best

st.title("👗 TrendWeave — Fashion Trend Predictor")
st.write("Upload a fashion image and describe the outfit to estimate its trend potential.")

dataset = next((p for p in DATA_PATHS if p.exists()), None)

if dataset is None:
    st.error("Dataset not found. Check TrendWeave_Enhancement/governance/styles_final.csv")
    st.stop()

try:
    df = load_data(str(dataset))
except Exception as e:
    st.error(f"Dataset loading failed: {e}")
    st.stop()

st.success(f"Connected dataset: {len(df):,} records")

left, right = st.columns(2)

with left:
    photo = st.file_uploader("Upload fashion photo", type=["jpg","jpeg","png","webp"])
    if photo:
        st.image(photo, width=300)

with right:
    description = st.text_area(
        "Describe your fashion style",
        placeholder="Oversized beige jacket, black trousers, minimal sneakers..."
    )

if st.button("🚀 PREDICT TREND", type="primary", use_container_width=True):
    if photo is None or not description.strip():
        st.warning("Upload a photo and enter a description.")
    else:
        try:
            colour, hex_code = detect_colour(photo)
            score, level, category, cluster, palette, products, similarity = analyse(
                df, description.strip(), colour
            )

            st.divider()
            st.header("Trend Prediction")

            a,b,c = st.columns(3)
            a.metric("Trend potential", level)
            b.metric("Trend score", f"{score}/100")
            c.metric("Best text match", f"{similarity*100:.1f}%")

            if level == "HIGH":
                st.success("HIGH TREND POTENTIAL")
            elif level == "MEDIUM":
                st.warning("MEDIUM TREND POTENTIAL")
            else:
                st.error("LOW TREND POTENTIAL")

            st.write("**Why?** The score combines text similarity, colour matches, category representation and cluster concentration in the available catalogue.")

            st.subheader("Image colour analysis")
            st.write(f"Detected dominant colour: **{colour.title()}** — {hex_code}")

            x,y = st.columns(2)
            x.metric("Matching category", category)
            y.metric("Matching cluster", str(cluster))

            st.subheader("Suggested colour palette")
            if palette:
                st.write(" | ".join(palette))
            else:
                st.write(colour.title())

            st.subheader("Similar products")
            st.dataframe(products, use_container_width=True)

            st.info(
                "Experimental estimate only: image analysis currently uses "
                "dominant colour, while text matching uses TF-IDF. This is "
                "not a trained future-popularity model, a real-time trend "
                "measurement or a validated probability."
            )

        except Exception as e:
            st.exception(e)

st.divider()
st.caption("TrendWeave Predictor | Experimental ML prototype")
