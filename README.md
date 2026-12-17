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

The [Kaggle Fashion Product Images Small dataset](https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small)
is the starter catalogue for image previews and product metadata. Check its
license and metadata before use. A product catalogue does not provide social
captions, hashtags, or posting timestamps; those inputs need a separately
sourced, legally usable dataset.

### Download the small Kaggle dataset with KaggleHub

The project wraps the provided `kagglehub.dataset_download(...)` call. Install
the optional downloader and run it from the project root. KaggleHub caches
the dataset outside this repository:

```powershell
python -m pip install -e ".[data,dev]"
$datasetPath = python -m trendweave.download_dataset
```

KaggleHub downloads to its local cache and prints the resolved directory.
Set the returned path for the dashboard:

```powershell
$env:TRENDWEAVE_DATA_DIR = $datasetPath
streamlit run app.py
```

The environment variable applies to the current PowerShell window. Set it
again in a new window. The dashboard displays an error if the configured path
does not exist, reports the number of supported images, previews up to eight
images, and displays the first rows of `styles.csv` when present.

KaggleHub may require Kaggle authentication depending on your account and the
dataset's access settings. Do not copy the dataset into Git or commit API
credentials.

### Input data limitation

This Kaggle source is a fashion product catalogue, not a collection of social
posts. It does not provide genuine captions, hashtags, or social posting dates.
Use it to prototype image analysis and product-metadata text alignment. For
social trend and time-based claims, the pipeline must also ingest a
legally-usable post manifest with an image path, caption, hashtags, and
posting timestamp. Keep those signals distinct from the Kaggle catalogue
metadata rather than treating product season/year as a post date.

The social-post manifest loader expects a CSV with these columns:

```text
post_id,image_path,caption,hashtags,posted_at,source
```

Use an ISO 8601 timestamp, paths relative to the CSV (or absolute paths), and
space- or comma-separated hashtags. `source` records where the post data came
from so the report can document data provenance. The loader validates required
fields, timestamps, and image paths before analysis.

## Team implementation tracks

The project is at the data-ingestion foundation. The next tracks can be
developed on separate feature branches against the manifest contract above:

1. **Multimodal features:** compute image and caption/hashtag embeddings using
   a vision-language model; cache results and process in batches.
2. **Clusters and trend signals:** cluster joint embeddings, calculate
   month-over-month changes from `posted_at`, and produce evidence for each
   trend score. Use real post dates, not Kaggle catalogue season/year fields.
3. **Palette and business dashboard:** derive 5–8 color recommendations from
   the clustered images, show confidence and explanations, and display
   representative looks and trends for non-technical users.

Agree on a row-level feature output keyed by `post_id` before parallel work:
include image/text embeddings or their cache references, `posted_at`, cluster
ID, and the evidence needed to explain scores. Merge through pull requests into
`main`; cluster/trend and dashboard work should integrate after the input
contract and feature output shape are agreed.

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

- [x] KaggleHub downloader for the small product-image dataset
- [x] Local image inventory, image preview, and product metadata preview
- [x] Validated social-post CSV input contract
- [ ] Ingest image metadata and licensed text/time signals
- [ ] Extract image and text embeddings with a vision-language model
- [ ] Cluster styles and measure trends over time
- [ ] Predict and explain a next-season color palette
- [ ] Present example images, trend evidence, and exportable reports
