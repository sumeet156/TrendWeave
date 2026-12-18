from pathlib import Path

p = Path("app.py")
s = p.read_text(encoding="utf-8")

if "Clean dataset explorer" in s:
    print("Dataset Explorer already exists. No duplicate changes made.")
    raise SystemExit(0)

s = s.replace(
    'FIGURES = PROJECT / "outputs" / "figures"',
    'FIGURES = PROJECT / "outputs" / "figures"\nFINAL_DATA = ROOT / "governance" / "styles_final.csv"'
)

s = s.replace(
    'metadata = load_csv("clustered_subset_metadata.csv")',
    '''metadata = load_csv("clustered_subset_metadata.csv")

@st.cache_data
def load_final_dataset():
    if not FINAL_DATA.exists():
        return pd.DataFrame()
    return pd.read_csv(FINAL_DATA, low_memory=False)

final_metadata = load_final_dataset()'''
)

s = s.replace(
    '"Trend analysis", "Validation", "Data governance"]',
    '"Trend analysis", "Validation", "Data governance", "Clean dataset explorer"]'
)

marker = 'elif page == "Data governance":'

page_code = '''elif page == "Clean dataset explorer":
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

'''

if marker not in s:
    raise SystemExit("Data governance section not found. No changes made.")

s = s.replace(marker, page_code + marker)

s = s.replace(
    'Reads original project exports only',
    'Reads original project exports and separately prepared governance data'
)

p.write_text(s, encoding="utf-8")
print("Dataset Explorer added successfully.")
