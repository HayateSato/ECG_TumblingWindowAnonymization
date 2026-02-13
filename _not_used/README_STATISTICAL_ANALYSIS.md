## Statistical Analysis of ECG Anonymization Quality

Comprehensive quantitative analysis comparing original vs anonymized ECG data across all combinations of K-values and time windows.

## Purpose

After running the anonymization and visualization, use this script to:
- **Quantify** the quality/utility loss due to anonymization
- **Compare** different combinations objectively
- **Select** optimal K-value and time window based on metrics
- **Report** statistical findings for research papers

## Metrics Calculated

### 1. Error Metrics
| Metric | Description | Best Value | Use Case |
|--------|-------------|------------|----------|
| **MAE** (Mean Absolute Error) | Average absolute difference | Lower | Overall error magnitude |
| **MSE** (Mean Squared Error) | Average squared difference | Lower | Penalizes large errors |
| **RMSE** (Root Mean Squared Error) | Square root of MSE | Lower | Same units as original data |
| **MAPE** (Mean Absolute Percentage Error) | Average % error | Lower | Relative error assessment |

### 2. Distribution Metrics
| Metric | Description | Interpretation |
|--------|-------------|----------------|
| **Mean Difference** | Δ(mean_anon - mean_orig) | Shows bias (+ or -) |
| **Std Difference** | Δ(std_anon - std_orig) | Variability change |
| **Median Difference** | Δ(median_anon - median_orig) | Robust central tendency |
| **Variance Ratio** | var_anon / var_orig | =1 perfect, >1 more variable |

### 3. Correlation & Similarity
| Metric | Description | Range | Best Value |
|--------|-------------|-------|------------|
| **Pearson r** | Linear correlation | [-1, 1] | 1.0 |
| **Spearman r** | Rank correlation | [-1, 1] | 1.0 |
| **Cosine Similarity** | Vector similarity | [-1, 1] | 1.0 |
| **R²** | Coefficient of determination | [0, 1] | 1.0 |

### 4. Statistical Tests
| Test | Purpose | P-value < 0.05 |
|------|---------|----------------|
| **Paired t-test** | Mean difference significance | Significant difference |
| **Wilcoxon signed-rank** | Non-parametric alternative | Significant difference |
| **Kolmogorov-Smirnov** | Distribution difference | Distributions differ |

### 5. Signal Quality Metrics
| Metric | Description | Best Value |
|--------|-------------|------------|
| **SNR (dB)** | Signal-to-Noise Ratio | Higher |
| **PRD (%)** | Percentage Root mean squared Difference | Lower |
| **NRMSE** | Normalized RMSE | Lower |

## Usage

### Quick Start

```bash
cd "C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\.claude\my_prompts\anon_quality\oneData_comparison"

# Step 1: Generate anonymized data (if not done)
python apply_all_anonymization_combinations.py

# Step 2: Run statistical analysis
python statistical_analysis.py
```

### Requirements

```bash
pip install pandas numpy scipy plotly kaleido
```

## Output Files

### 1. Detailed Results CSV
**File**: `analysis/detailed_statistical_analysis.csv`

**Columns** (40+ metrics per combination):
```csv
k_value,time_window_ms,time_window_s,n_samples,
MAE,MSE,RMSE,MAPE,
mean_diff,std_diff,median_diff,variance_ratio,
original_mean,anonymized_mean,original_std,anonymized_std,
pearson_r,pearson_p_value,spearman_r,spearman_p_value,
cosine_similarity,r_squared,
t_statistic,t_p_value,wilcoxon_statistic,wilcoxon_p_value,
ks_statistic,ks_p_value,
SNR_dB,PRD_percent,NRMSE
```

### 2. Summary Report
**File**: `analysis/analysis_summary.txt`

**Contents**:
- Overall statistics
- Top 5 best combinations (lowest MAE)
- Bottom 5 worst combinations (highest MAE)
- Top 5 highest correlation
- Effect of K-value (averaged)
- Effect of time window (averaged)
- Key findings and trends

### 3. Interactive Heatmaps
**Files**: `analysis/heatmap_*.html`

- `heatmap_MAE.html` - MAE across K-values and time windows
- `heatmap_RMSE.html` - RMSE heatmap
- `heatmap_correlation.html` - Pearson correlation heatmap
- `heatmap_SNR.html` - SNR heatmap

### 4. Multi-Metric Comparison
**File**: `analysis/multi_metric_comparison.html`

Bar charts showing all combinations side-by-side for:
- MAE
- RMSE
- Pearson r
- SNR (dB)
- PRD (%)
- R²

## Example Output

```
================================================================================
Statistical Analysis of ECG Anonymization Quality
================================================================================

🔍 Discovering result files...
📁 Found results for 6 K-values

🔬 Analyzing all combinations...
================================================================================
  Analyzing K=2, Window=5000ms...
    Aligned 2451 data points
    ✅ MAE=15.23, RMSE=22.45, Pearson r=0.9876, SNR=28.34dB
  Analyzing K=2, Window=10000ms...
    Aligned 2451 data points
    ✅ MAE=12.67, RMSE=19.82, Pearson r=0.9912, SNR=30.12dB
  ...
  (28 more combinations)

💾 Saved detailed results: analysis/detailed_statistical_analysis.csv

================================================================================
ANALYSIS COMPLETE - SUMMARY
================================================================================

Total combinations analyzed: 30

Error Metrics (Average):
  MAE:  18.45 (min=12.34, max=45.67)
  RMSE: 26.78 (min=18.23, max=58.91)

Correlation Metrics (Average):
  Pearson r:  0.9823 (min=0.9234, max=0.9945)
  Spearman r: 0.9801

Quality Metrics (Average):
  SNR: 27.34 dB
  PRD: 8.67%

🏆 Best combination (Lowest MAE):
  K=2, Window=15.0s
  MAE=12.34, r=0.9945

⚠️  Worst combination (Highest MAE):
  K=20, Window=5.0s
  MAE=45.67, r=0.9234

📊 Creating summary visualizations...
  💾 Saved heatmap: heatmap_MAE.html
  💾 Saved heatmap: heatmap_RMSE.html
  💾 Saved heatmap: heatmap_correlation.html
  💾 Saved heatmap: heatmap_SNR.html
  💾 Saved multi-metric plot: multi_metric_comparison.html

📝 Generating summary report...
  💾 Saved summary report: analysis_summary.txt

✅ Statistical analysis complete!
📁 All results saved to: C:\...\analysis
================================================================================
```

## Interpreting Results

### Error Metrics

**MAE = 15.0** means:
- On average, anonymized values differ from original by 15 ECG units
- Lower is better
- **Typical range**: 10-50 for ECG data

**RMSE = 22.0** means:
- Root mean squared error is 22 ECG units
- Similar to MAE but penalizes large errors more
- **Typical range**: 15-60

### Correlation Metrics

**Pearson r = 0.98** means:
- Very strong linear correlation (98%)
- Values close to 1.0 indicate high similarity
- **Interpretation**:
  - r > 0.95: Excellent
  - r = 0.90-0.95: Good
  - r = 0.80-0.90: Acceptable
  - r < 0.80: Poor

**R² = 0.96** means:
- 96% of variance in original is explained by anonymized
- Useful for assessing predictive power

### Quality Metrics

**SNR = 28 dB** means:
- Signal-to-Noise Ratio is 28 decibels
- Higher is better
- **Interpretation**:
  - SNR > 30 dB: Excellent quality
  - SNR = 20-30 dB: Good quality
  - SNR = 10-20 dB: Acceptable
  - SNR < 10 dB: Poor quality

**PRD = 8.5%** means:
- 8.5% percentage root mean squared difference
- Common in ECG compression/processing
- **Interpretation**:
  - PRD < 5%: Very good quality
  - PRD = 5-10%: Good quality
  - PRD = 10-15%: Acceptable
  - PRD > 15%: Poor quality

### Statistical Tests

**t-test p-value = 0.001** (< 0.05) means:
- Statistically significant difference between original and anonymized
- **Expected**: Should be significant (data has changed due to anonymization)
- Use to confirm anonymization actually modified the data

**KS test p-value = 0.234** (> 0.05) means:
- Distributions are similar (not significantly different)
- **Desirable**: Anonymization preserves overall distribution shape

## Analysis Workflow

### Step 1: Identify Best Combination

Look at **summary report** for:
```
TOP 5 COMBINATIONS (Lowest MAE = Best Quality)

1. K=2, Window=15.0s: MAE=12.34, RMSE=18.23, r=0.9945
2. K=3, Window=15.0s: MAE=14.56, RMSE=20.12, r=0.9923
3. K=2, Window=20.0s: MAE=15.67, RMSE=21.34, r=0.9912
...
```

### Step 2: Check Trade-offs

Compare **best quality** vs **best privacy**:

**Best Quality** (K=2, 15s):
- ✅ Low error (MAE=12.34)
- ✅ High correlation (r=0.9945)
- ❌ Low privacy (K=2)

**Best Privacy** (K=20, 30s):
- ❌ High error (MAE=35.67)
- ❌ Lower correlation (r=0.9512)
- ✅ High privacy (K=20)

**Balanced** (K=5, 15s):
- ✓ Moderate error (MAE=18.45)
- ✓ Good correlation (r=0.9867)
- ✓ Reasonable privacy (K=5)

### Step 3: Visualize Trends

Open **heatmaps**:
- **MAE heatmap**: Shows which combinations minimize error
- **Correlation heatmap**: Shows which preserve relationships
- **SNR heatmap**: Shows signal quality across combinations

Look for patterns:
- Diagonal trends (K vs Window effect)
- Clusters of good/bad combinations
- Sweet spots (balanced quality-privacy)

### Step 4: Report Findings

Use metrics for paper:

**Example**:
> "We evaluated 30 anonymization combinations (K ∈ {2,3,5,10,15,20}, Window ∈ {5,10,15,20,30}s).
> The optimal combination (K=5, Window=15s) achieved MAE=18.45 (RMSE=24.67),
> Pearson r=0.9867 (p<0.001), and SNR=28.34dB, balancing privacy preservation
> with data utility retention."

## Advanced Analysis

### Effect of K-value

From summary report:
```
EFFECT OF K-VALUE (Average across all time windows)

K=2:  MAE=13.45, RMSE=19.23, r=0.9923, SNR=31.23dB
K=3:  MAE=15.67, RMSE=21.45, r=0.9901, SNR=29.45dB
K=5:  MAE=19.23, RMSE=25.67, r=0.9867, SNR=27.12dB
K=10: MAE=25.89, RMSE=32.45, r=0.9745, SNR=24.56dB
K=15: MAE=32.45, RMSE=39.23, r=0.9645, SNR=22.34dB
K=20: MAE=38.67, RMSE=45.89, r=0.9534, SNR=20.67dB
```

**Interpretation**:
- MAE increases linearly with K (~6 units per K increment)
- Correlation decreases slowly (~0.005 per K increment)
- Higher K = More privacy but lower utility

### Effect of Time Window

```
EFFECT OF TIME WINDOW (Average across all K-values)

Window=5s:  MAE=28.34, RMSE=35.67, r=0.9723, SNR=24.56dB
Window=10s: MAE=22.45, RMSE=29.23, r=0.9812, SNR=26.78dB
Window=15s: MAE=18.67, RMSE=24.56, r=0.9878, SNR=28.45dB
Window=20s: MAE=19.23, RMSE=25.12, r=0.9856, SNR=27.89dB
Window=30s: MAE=20.45, RMSE=26.34, r=0.9834, SNR=27.23dB
```

**Interpretation**:
- Larger windows generally improve quality (up to ~15-20s)
- Diminishing returns after 15s
- Very small windows (5s) hurt quality significantly

## Customization

### Add Custom Metrics

Edit the script to add your own metric:

```python
def calculate_custom_metrics(original, anonymized):
    """Add your custom metric here"""
    # Example: Structural Similarity Index (SSIM)
    from skimage.metrics import structural_similarity as ssim

    # Normalize to 0-1 range
    orig_norm = (original - original.min()) / (original.max() - original.min())
    anon_norm = (anonymized - anonymized.min()) / (anonymized.max() - anonymized.min())

    ssim_score = ssim(orig_norm, anon_norm)

    return {'SSIM': ssim_score}

# Then add to analyze_combination():
custom_metrics = calculate_custom_metrics(original, anonymized)
results.update(custom_metrics)
```

### Filter Specific Combinations

Analyze only certain K-values or windows:

```python
# In main(), after discovering files:
filtered_structure = {k: v for k, v in data_structure.items() if k in [2, 5, 10]}
```

### Export to Different Format

```python
# JSON export
df.to_json(output_dir / 'results.json', orient='records', indent=2)

# Excel export
df.to_excel(output_dir / 'results.xlsx', index=False)
```

## Troubleshooting

### Issue: Different number of samples

**Warning**: `Aligned 1234 data points` varies across combinations

**Cause**: Time windows create different numbers of partitions

**Impact**: Normal, does not affect metric validity

### Issue: Very high MAE/RMSE

**Observation**: MAE > 100 for some combinations

**Cause**: High K-value with small window = excessive suppression (*)

**Solution**: Expected behavior, shows poor quality combination

### Issue: Correlation is negative

**Observation**: Pearson r < 0

**Cause**: Very poor anonymization, inverted relationship

**Solution**: Avoid this combination, indicates severe data corruption

### Issue: NaN values in metrics

**Cause**: Division by zero or invalid calculation

**Check**: Ensure data has variance (not all same value)

## Integration with Visualization

Use statistical results to guide visualization:

```python
# 1. Run statistical analysis
python statistical_analysis.py

# 2. Check summary report for best combinations
# Example: K=5, Window=15s is best

# 3. Visualize specific combinations
# Edit visualize_anonymization_results.py to focus on top 5

# 4. Include metrics in paper figures
# Annotate plots with r, MAE values from CSV
```

## Complete Workflow

```
Step 1: Anonymize
└─ python apply_all_anonymization_combinations.py
   └─ Output: results/*.csv (30 files)

Step 2: Statistical Analysis
└─ python statistical_analysis.py
   └─ Output: analysis/*.csv, *.html, *.txt
   └─ Identify: Best K=5, Window=15s (MAE=18.45, r=0.9867)

Step 3: Visualize
└─ python visualize_anonymization_results.py
   └─ Output: visualizations/*.png (publication figures)

Step 4: Report
└─ Use metrics + figures in research paper
   └─ Table: All metrics from CSV
   └─ Figure: Heatmaps showing trends
   └─ Figure: Best combination visualization
```

## Contact

For questions, refer to main project documentation.
