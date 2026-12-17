import streamlit as st

from trendweave.dataset import count_images
from trendweave.settings import RAW_DATA_DIR


st.set_page_config(page_title="TrendWeave", layout="wide")

st.title("TrendWeave")
st.caption("A multimodal fashion trend analysis workspace")

first_column, second_column, third_column = st.columns(3)

if RAW_DATA_DIR.is_dir():
    image_count = count_images(RAW_DATA_DIR)
    first_column.metric("Images found", image_count)
    second_column.metric("Dataset status", "Ready" if image_count else "Empty")
    if image_count:
        st.success(f"Found {image_count} image(s) in `{RAW_DATA_DIR}`.")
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

st.subheader("Planned workflow")
st.write(
    "Image and text signals → multimodal features → style clusters → "
    "monthly trend analysis → next-season palette"
)
st.warning(
    "This starter version only inventories local images. It does not yet "
    "run model inference, clustering, or trend prediction."
)
