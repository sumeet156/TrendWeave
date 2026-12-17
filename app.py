import pandas as pd
import streamlit as st

from trendweave.dataset import find_styles_csv, image_inventory
from trendweave.settings import RAW_DATA_DIR


st.set_page_config(page_title="TrendWeave", layout="wide")

st.title("TrendWeave")
st.caption("A fashion catalogue exploration workspace")

first_column, second_column, third_column = st.columns(3)

if RAW_DATA_DIR.is_dir():
    image_count, image_preview = image_inventory(RAW_DATA_DIR)
    first_column.metric("Images found", image_count)
    second_column.metric("Dataset status", "Ready" if image_count else "Empty")
    if image_count:
        st.success(f"Found {image_count} image(s) in `{RAW_DATA_DIR}`.")
        st.subheader("Sample product images")
        preview_columns = st.columns(4)
        for index, image_path in enumerate(image_preview):
            preview_columns[index % len(preview_columns)].image(
                str(image_path),
                caption=image_path.name,
                width="stretch",
            )
    else:
        st.info(
            f"No supported images found in `{RAW_DATA_DIR}`. Check that the "
            "dataset is extracted and the configured directory is correct."
        )
else:
    first_column.metric("Images found", 0)
    second_column.metric("Dataset status", "Path not found")
    st.error(
        f"Dataset directory does not exist: `{RAW_DATA_DIR}`. "
        "Set `TRENDWEAVE_DATA_DIR` to the extracted dataset directory."
    )

third_column.metric("Analysis status", "Scaffold")

styles_csv = find_styles_csv(RAW_DATA_DIR)
if styles_csv is not None:
    st.subheader("Product metadata preview")
    st.caption(f"Metadata source: `{styles_csv}`")
    st.dataframe(
        pd.read_csv(styles_csv, nrows=8),
        width="stretch",
        hide_index=True,
    )
else:
    st.info("No `styles.csv` product metadata file was found in the dataset folder.")

st.subheader("Next analysis stages")
st.write("Pretrained vision-language features → style clusters → trend signals → palette")
st.warning(
    "This dataset is a product catalogue. It does not include social captions, "
    "hashtags, or social posting dates, and analysis features are not implemented yet."
)
