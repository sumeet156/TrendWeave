# TrendWeave

TrendWeave is a starter application for exploring fashion trends from product
images and, as data becomes available, captions, hashtags, and timestamps. The
prototype is designed to grow into a multimodal workflow for style clustering,
temporal trend analysis, and next-season color palette predictions.

## Requirements

- Python 3.11 or newer (Python 3.12 is a good default)
- Git

## Run locally (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
streamlit run app.py
```

The dashboard currently inventories local images. Model inference and trend
analysis are not implemented yet.

Run the focused tests from the project root:

```powershell
python -m pytest
python -m compileall -q app.py src tests
```

## Data

Place image files under `data/raw/`. Supported file types include JPEG, PNG,
WebP, BMP, and TIFF. The dashboard recursively counts images in that folder.
Raw and processed data are git-ignored; do not commit downloaded datasets.

The proposed [Kaggle Fashion Product Images dataset](https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-dataset/data)
can help prototype image analysis, but check its license and metadata before use.
Product catalogue data alone does not provide the social captions, hashtags,
and timestamps needed for reliable temporal trend claims; those inputs will
need a separately sourced, legally usable dataset.

### Download the Kaggle dataset (optional)

The dataset is large. Keep it outside this Git project; the dashboard scans
the configured directory recursively, including nested image folders.

1. Download your Kaggle API token (`kaggle.json`) from your Kaggle account
   settings and place it at
   `$env:USERPROFILE\.kaggle\kaggle.json`. Keep this credential outside the
   project and never commit it.
2. In the activated project virtual environment, install Kaggle's CLI and
   download/extract the dataset to a separate drive or folder:

```powershell
python -m pip install kaggle
$datasetPath = "D:\datasets\fashion-product-images"
New-Item -ItemType Directory -Force $datasetPath | Out-Null
kaggle datasets download -d paramaggarwal/fashion-product-images-dataset -p $datasetPath --unzip
```

3. Point the dashboard at that directory and run it from the project folder:

```powershell
$env:TRENDWEAVE_DATA_DIR = $datasetPath
streamlit run app.py
```

The environment variable applies to the current PowerShell window. Set it
again in a new window. The dashboard displays an error if the configured path
does not exist, and reports the number of supported images it finds.

If you prefer the Kaggle website, download and extract the archive manually,
then set `$datasetPath` to the extracted directory before running Streamlit.

## Optional machine-learning dependencies

Install the heavier analysis dependencies only when you begin implementing
model features:

```powershell
python -m pip install -e ".[ml]"
```

This extra includes scikit-learn, PyTorch, and Transformers for future
clustering and vision-language work. The starter dashboard does not download
models or make external API calls.

## Project layout

```text
app.py                  Streamlit dashboard entry point
src/trendweave/         Reusable application code
data/raw/               Local source images (ignored by Git)
data/processed/         Generated intermediate data (ignored by Git)
reports/                Generated reports (ignored by Git)
tests/                  Focused automated tests
```

## Current scope and next steps

- [x] Runnable dashboard scaffold and local image inventory
- [ ] Ingest image metadata and licensed text/time signals
- [ ] Extract image and text embeddings with a vision-language model
- [ ] Cluster styles and measure trends over time
- [ ] Predict and explain a next-season color palette
- [ ] Present example images, trend evidence, and exportable reports
