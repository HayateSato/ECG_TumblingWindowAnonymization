# ECG Anonymization Quality Comparison

This project evaluates ECG signal anonymization quality across 30 configurations (6 K-values x 5 time windows) using k-anonymity with temporal buffering.

---

## Directory Structure

```
oneData_comparison/
├── Anonymized_ECG_csv/          # CSV files before and after anonymization
│   ├── Original_dataset_for_ECG_Anon.csv   # Original ECG (baseline)
│   ├── k2_5000ms_anonymized.csv            # K=2, T=5s
│   ├── k2_10000ms_anonymized.csv           # K=2, T=10s
│   ├── ...                                 # 30 anonymized files total
│   └── anonymization_summary.json          # Performance metrics
│
├── Anon_Quality_analysis/       # Statistical analysis results
│   ├── detailed_statistical_analysis.csv   # All metrics (MAE, Pearson r, SNR, etc.)
│   ├── analysis_summary.txt               # Summary with best/worst rankings
│   ├── interpretation.md                  # Guide to interpreting metrics
│   ├── pearson_r_heatmap.pdf/png/svg      # Correlation heatmap
│   ├── plot_pearson_heatmap.py            # Script that generates the heatmap
│   └── time_vs_kvalue/                    # Factor impact analysis
│       ├── factor_impact_analysis.py
│       ├── factor_impact_anova.csv
│       ├── factor_impact_comparison.png
│       └── ...
│
├── ECG_Siginal_visualizations/  # Plots showing anonymization effect on signal quality
│   ├── comparison_2x2_grid_start.png
│   ├── comparison_2x2_grid_middle.png/pdf
│   ├── comparison_2x2_grid_end.png
│   └── _not_used/                         # Archived older visualizations
│
├── apply_all_anonymization_combinations.py
├── statistical_analysis.py
├── ecg_comparison_2x2_grid.py
└── ecg_anonymization_byPy_comparison_publication.py
```

---

## Python Scripts: Inputs, Outputs, and Usage

### 1. `anonymize_AllCombinations.py`

**Purpose**: Applies k-anonymity anonymization to ECG data across all 30 combinations of K-values (2, 3, 5, 10, 15, 20) and time windows (5s, 10s, 15s, 20s, 30s).

| | Path |
|---|---|
| **Input** | Original ECG CSV + hierarchy definition (configured inside script) |
| **Output** | `Anonymized_ECG_csv/k{K}_{T}ms_anonymized.csv` (30 files) + `anonymization_summary.json` |

**Run this first** to generate the anonymized datasets that all other scripts depend on.

---

### 2. `statistical_analysis.py`

**Purpose**: Computes quantitative quality metrics comparing each anonymized file against the original. Calculates 40+ metrics per combination including MAE, RMSE, Pearson r, SNR, paired t-test, and more.

| | Path |
|---|---|
| **Input** | `Anonymized_ECG_csv/Original_dataset_for_ECG_Anon.csv` + all 30 anonymized CSVs in `Anonymized_ECG_csv/` |
| **Output** | `Anon_Quality_analysis/detailed_statistical_analysis.csv` + `Anon_Quality_analysis/analysis_summary.txt` |

**Run after** `anonymize_AllCombinations.py`.

---

### 3. `ecg_comparison_2x2_grid.py`

**Purpose**: Creates a 2x2 matplotlib grid comparing original vs anonymized ECG signals for selected K-values and time windows. Shows how anonymization visually affects signal shape.

| | Path |
|---|---|
| **Input** | `Anonymized_ECG_csv/Original_dataset_for_ECG_Anon.csv` (original signal) + anonymized CSVs from `Anonymized_ECG_csv/` |
| **Output** | `ECG_Siginal_visualizations/comparison_2x2_grid_{position}.pdf/png/svg` |

**Configuration** (edit at top of script):
- `K_VALUES` — which K-values to show as rows (default: `[2, 20]`)
- `TIME_WINDOWS` — which time windows to show as columns (default: `["5s", "30s"]`)
- `TIME_FILTER_DURATION` — seconds of signal to display (default: `5`)
- `TIME_FILTER_POSITION` — where to sample from: `"start"`, `"middle"`, or `"end"`
- `SAVE_FORMAT` — output format: `"pdf"`, `"png"`, or `"svg"`

---

### 4. `ECG_Siginal_visualizations/_not_used/ecg_anonymization_byPy_comparison_publication.py`

**Purpose**: Creates publication-ready interactive Plotly visualizations. Supports comparing across K-values (for a fixed time window) or across time windows (for a fixed K-value) in vertical or A4 grid layouts.

| | Path |
|---|---|
| **Input** | Anonymized CSVs from `Anonymized_ECG_csv/` |
| **Output** | `ECG_Siginal_visualizations/publication_*.png` (+ interactive HTML via browser) |

**Configuration** (in `main()`):
- `COMPARISON_MODE` — `MODE_COMPARE_K_VALUES` or `MODE_COMPARE_TIME_WINDOWS`
- `LAYOUT_MODE` — `LAYOUT_A4_GRID` (3x2) or `LAYOUT_VERTICAL`
- `TIME_FILTER_ENABLED` / `TIME_FILTER_DURATION_SECONDS` / `TIME_FILTER_POSITION`

---

### 5. `Anon_Quality_analysis/plot_pearson_heatmap.py`

**Purpose**: Generates a publication-quality heatmap of Pearson correlation values across all K-value and time window combinations. Uses a colorblind-friendly grayscale palette.

Anonymized_ECG_csv\plot_pearson_heatmap_v2.py produce the exactly the same heatmap but input data_dir path is updated!!

| | Path |
|---|---|
| **Input** | `Anon_Quality_analysis/detailed_statistical_analysis.csv` |
| **Output** | `Anon_Quality_analysis/pearson_r_heatmap.pdf/png/svg` |

**Run after** `statistical_analysis.py`.

---

### 6. `Anon_Quality_analysis/time_vs_kvalue/factor_impact_analysis.py`

**Purpose**: Determines whether K-value or time window has a bigger impact on anonymization quality using ANOVA, effect size, and coefficient of variation analyses.

| | Path |
|---|---|
| **Input** | `Anon_Quality_analysis/detailed_statistical_analysis.csv` |
| **Output** | `factor_impact_anova.csv`, `factor_impact_cv.csv`, `factor_impact_range.csv`, `factor_impact_comparison.png`, `factor_impact_heatmaps.png` |

**Run after** `statistical_analysis.py`.

---

## Workflow

```
Original ECG Data
       │
       ▼
┌──────────────────────────────────────────┐
│ 1. apply_all_anonymization_combinations  │  → Anonymized_ECG_csv/ (30 CSVs)
└──────────────────────────────────────────┘
       │
       ├──────────────────────┐
       ▼                      ▼
┌──────────────────┐   ┌─────────────────────────────────────────────┐
│ 2. statistical   │   │ 3. ecg_comparison_2x2_grid                  │
│    _analysis     │   │ 4. ecg_anonymization_byPy_comparison_publi- │
│                  │   │    cation                                    │
│ → Anon_Quality_  │   │ → ECG_Siginal_visualizations/               │
│   analysis/      │   └─────────────────────────────────────────────┘
└──────────────────┘
       │
       ▼
┌──────────────────────────────────┐
│ 5. plot_pearson_heatmap          │
│ 6. factor_impact_analysis        │
│ → Anon_Quality_analysis/         │
└──────────────────────────────────┘
```

---

## Anonymized CSV Format

Each anonymized file has three columns:

| Column | Description |
|---|---|
| `timestamp` | Original timestamp (ms since epoch) |
| `ecg` | Anonymized ECG value (uV) |
| `range_value` | Anonymization detail: single number = unchanged, `min;max` = anonymized to midpoint, `*` = suppressed |

---

## Parameters

| K-value | Privacy level | Typical Pearson r (T=30s) |
|---|---|---|
| 2 | Low privacy | ~0.99 |
| 3 | | ~0.98 |
| 5 | | ~0.97 |
| 10 | | ~0.93 |
| 15 | | ~0.89 |
| 20 | High privacy | ~0.95 |

| Time Window | Description |
|---|---|
| 5s (5000ms) | Smallest window, most distortion |
| 10s (10000ms) | |
| 15s (15000ms) | |
| 20s (20000ms) | |
| 30s (30000ms) | Largest window, least distortion |

**Key finding**: K-value has a larger impact on quality than time window size.
