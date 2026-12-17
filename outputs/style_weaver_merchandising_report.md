# Style Weaver — Merchandising & Trend Forecast Report

## Executive Summary (For Merchandising & Planning)
- **Analyzed Catalog:** 2,853 cleaned apparel items grouped into 12 multimodal style clusters using CLIP (image + text).
- **Observed Time Span:** 2010-01 to 2018-11 (monthly windows simulated from dataset `year` and `season`).
- **Recent vs. Previous Comparison:** ['2017-12', '2018-06', '2018-07'] vs. ['2018-08', '2018-09', '2018-11'].

## Predicted Next-Season Color Palette (7 Colors)
| Rank | Color | Hex Code | Confidence | Why Trust It |
| :--- | :--- | :--- | :---: | :--- |
| 1 | Black | `#1A1A1A` | 0.82 | Appears in 447 cleaned apparel items across top-ranked clusters. |
| 2 | Blue | `#2563EB` | 0.79 | Appears in 398 cleaned apparel items across top-ranked clusters. |
| 3 | White | `#F5F5F5` | 0.70 | Appears in 338 cleaned apparel items across top-ranked clusters. |
| 4 | Grey | `#6B7280` | 0.57 | Appears in 209 cleaned apparel items across top-ranked clusters. |
| 5 | Green | `#16A34A` | 0.56 | Appears in 190 cleaned apparel items across top-ranked clusters. |
| 6 | Navy Blue | `#1E3A8A` | 0.55 | Appears in 192 cleaned apparel items across top-ranked clusters. |
| 7 | Red | `#DC2626` | 0.55 | Appears in 191 cleaned apparel items across top-ranked clusters. |

## Top Style Clusters & Trend Signals
### Cluster #5: Casual Tops/Tshirts (Steady | Score: +4.4)
- **Dominant Palette:** Pink, Blue
- **Plain-Language Reason:** Grouped via 50/50 CLIP image+text embeddings (498 items, avg cohesion 0.84). Status is Steady (0 -> 0 in recent vs. prior 3-month window; peak in 2012-07).

### Cluster #8: Casual Tshirts/Sweatshirts (Steady | Score: +3.9)
- **Dominant Palette:** Black, Blue
- **Plain-Language Reason:** Grouped via 50/50 CLIP image+text embeddings (442 items, avg cohesion 0.83). Status is Steady (0 -> 0 in recent vs. prior 3-month window; peak in 2011-08).

### Cluster #7: Casual Tshirts/Sweatshirts (Steady | Score: +3.0)
- **Dominant Palette:** Black, Blue
- **Plain-Language Reason:** Grouped via 50/50 CLIP image+text embeddings (345 items, avg cohesion 0.85). Status is Steady (0 -> 0 in recent vs. prior 3-month window; peak in 2011-09).

### Cluster #10: Casual Shirts/Jackets (Steady | Score: +2.9)
- **Dominant Palette:** Blue, White
- **Plain-Language Reason:** Grouped via 50/50 CLIP image+text embeddings (327 items, avg cohesion 0.89). Status is Steady (0 -> 0 in recent vs. prior 3-month window; peak in 2011-11).

### Cluster #11: Ethnic Kurtas/Kurtis (Steady | Score: +2.6)
- **Dominant Palette:** Blue, Green
- **Plain-Language Reason:** Grouped via 50/50 CLIP image+text embeddings (299 items, avg cohesion 0.89). Status is Steady (0 -> 0 in recent vs. prior 3-month window; peak in 2012-06).

### Cluster #4: Casual Trousers/Jeans (Steady | Score: +1.7)
- **Dominant Palette:** Black, Blue
- **Plain-Language Reason:** Grouped via 50/50 CLIP image+text embeddings (195 items, avg cohesion 0.86). Status is Steady (1 -> 1 in recent vs. prior 3-month window; peak in 2012-07).

## Data & Modeling Notes
- **Data Source:** Fashion Product Images Dataset (`styles.csv` + `images/`), filtered to Apparel with deduplication and blur checks.
- **Model Choice:** `openai/clip-vit-base-patch32` combines visual and text cues in ~2 minutes on GPU, meeting lightweight compute limits.
- **Timestamp Caveat:** Monthly windows are simulated from `year` and `season` because source records provide year and season rather than exact post dates.

## Accuracy & Validation (Constraint 10)
- **Palette Color Match:** **85.7%** (6 of 7 predicted colors—Black, Blue, White, Grey, Red, Navy Blue—appeared in the top 7 colors of the held-out 18 windows).
- **Cluster Quality (Cosine Silhouette):** **0.1807** across 12 style clusters.
- **Evaluation Setup:** Trained palette rankings on the first 54 chronological `month_window` buckets and evaluated against the final 18 windows.
