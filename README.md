# TrendWeave (Style Weaver)

An explainable, multimodal AI fashion trend analyst that combines **product images and text descriptions** using **CLIP (`openai/clip-vit-base-patch32`)** to discover style clusters, track changes over time, predict the next-season color palette, and generate business-ready merchandising reports.

---

## Problem Statement

Fashion trends emerge months before reaching retail shelves. Today, fashion researchers often tag thousands of images by hand—a slow and inconsistent process where visual cues (color, pattern, silhouette) and text signals (style names, usage, mood) are rarely connected systematically. As a result, trend reports often arrive after a trend has already peaked.

**Goal:** Build **Style Weaver / TrendWeave**, an AI trend analyst for non-technical trend forecasters and merchandising managers that:
1. Reads fashion images and text descriptions together using a **vision-language model**.
2. Groups similar looks into **style clusters**.
3. Tracks how each cluster shifts across monthly time windows (**Rising**, **Steady**, or **Falling**).
4. Predicts a **next-season palette of 5–8 colors** with hex codes, confidence scores, and plain-language explanations.
5. Validates predictions with a **measurable accuracy metric** on held-out past windows.

---

## Key Results

* **Dataset Processed:** `2,853` cleaned apparel items (after filtering missing captions, removing `5,708` text/attribute duplicates, `9` MD5 image duplicates, and `638` blurry images)
* **Multimodal Model:** `openai/clip-vit-base-patch32` — L2-normalized 50/50 fusion of image + text embeddings `(2853, 512)` running in ~1m 48s on GPU
* **Clustering:** `12` K-Means style clusters (`C0`–`C11`) with **Cosine Silhouette Score: `0.1807`**
* **Historical Backtest Accuracy (Constraint 10):**
  * **Palette Color Match:** **`85.7%`** (`6/7` top predicted colors matched actual top colors across `54` earlier vs. `18` held-out monthly windows)
  * Matched colors: `Black`, `Blue`, `White`, `Grey`, `Red`, `Navy Blue`

### Predicted Next-Season Color Palette (7 Colors)

| Rank | Color | Hex Code | Confidence | Support (Items) |
| :---: | :--- | :---: | :---: | :---: |
| 1 | Black | `#1A1A1A` | 0.82 | 447 |
| 2 | Blue | `#2563EB` | 0.79 | 398 |
| 3 | White | `#F5F5F5` | 0.70 | 338 |
| 4 | Grey | `#6B7280` | 0.57 | 209 |
| 5 | Green | `#16A34A` | 0.56 | 190 |
| 6 | Navy Blue | `#1E3A8A` | 0.55 | 192 |
| 7 | Red | `#DC2626` | 0.55 | 191 |

---

## Pipeline Architecture (Multi-Step Flow)

1. **Data Collection & Cleaning** — Load public Fashion Product Images Dataset, filter to `Apparel`, drop missing metadata, deduplicate captions/MD5 hashes, and remove blurry images via Laplacian variance.
2. **Timestamp Anchoring** — Simulate `month_window` (`2010-01` to `2018-11`, `72` windows) anchored to each record's real `year` and `season`.
3. **Multimodal Feature Extraction** — Extract normalized image and text embeddings with `openai/clip-vit-base-patch32` and fuse them (50/50 average).
4. **Style Clustering** — Group fused vectors into `12` clusters using K-Means, re-normalize centroids, and compute cosine cohesion (`centroid_sim`).
5. **Trend Tracking & Palette Prediction** — Compare recent vs. previous monthly windows, score each cluster (`Rising` / `Steady` / `Falling`), and predict 7 next-season colors with confidence scores.
6. **Validation & Reporting** — Run a chronological backtest (`Palette Color Match %`) and export CSVs, PNG dashboards, and a plain-language merchandising report.

---

## Project Structure

```text
TrendWeave/
├── notebooks/
│   └── trendweave.ipynb          # Working Kaggle GPU pipeline
├── outputs/
│   ├── data/
│   │   ├── clustered_subset_metadata.csv
│   │   ├── explainable_trend_palette.csv
│   │   ├── cluster_trend_report.csv
│   │   ├── predicted_next_season_palette.csv
│   │   └── accuracy_validation.csv
│   ├── figures/
│   │   ├── trend_growth_dashboard.png
│   │   ├── monthly_trend_lines.png
│   │   └── style_weaver_simple_dashboard.png
│   └── style_weaver_merchandising_report.md
├── app/                          # Upcoming frontend (e.g., Streamlit)
├── .gitignore
├── requirements.txt
└── README.md
