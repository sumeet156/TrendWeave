from pathlib import Path
p = Path("app/trend_predictor.py")
s = p.read_text(encoding="utf-8")

s = s.replace(
    "from sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity",
    "import re\nfrom collections import Counter"
)

start = s.index("def analyse(")
end = s.index("\nst.title(", start)

replacement = '''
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
'''

s = s[:start] + replacement + s[end:]
p.write_text(s, encoding="utf-8")
print("Scikit-learn removed. Built-in matching enabled.")
