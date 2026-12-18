from pathlib import Path

p = Path("app.py")
s = p.read_text(encoding="utf-8")

# Add required imports
if "from PIL import Image" not in s:
    s = s.replace(
        "import pandas as pd\n",
        "import pandas as pd\nimport numpy as np\nimport re\nfrom PIL import Image\n",
        1
    )

# Add the predictor as the final sidebar page
old_pages = '"Trend analysis", "Validation", "Data governance", "Clean dataset explorer"]'
new_pages = '"Trend analysis", "Validation", "Data governance", "Clean dataset explorer", "Trend Predictor"]'

if old_pages not in s:
    raise SystemExit("Sidebar page list not found. No changes saved.")

s = s.replace(old_pages, new_pages, 1)

# Add predictor page before the common footer
footer = 'st.divider()\nst.caption("TrendWeave • Enhancement dashboard'

if footer not in s:
    raise SystemExit("Dashboard footer not found. No changes saved.")

predictor_page = '''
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

'''

s = s.replace(footer, predictor_page + footer, 1)

p.write_text(s, encoding="utf-8")
print("SUCCESS: Trend Predictor added as the last dashboard page.")
