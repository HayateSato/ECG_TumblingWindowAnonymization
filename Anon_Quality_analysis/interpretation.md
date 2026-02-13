# Statistical Results Interpretation Guide

This guide helps you interpret the statistical metrics from the ECG anonymization quality analysis.

## Quick Reference Table

| Metric | Good Value | Acceptable | Poor | What it Measures |
|--------|------------|-----------|------|------------------|
| **MAE** | < 15 | 15-30 | > 30 | Average error magnitude |
| **RMSE** | < 20 | 20-40 | > 40 | Root mean squared error |
| **Pearson r** | > 0.95 | 0.90-0.95 | < 0.90 | Linear correlation |
| **R²** | > 0.90 | 0.80-0.90 | < 0.80 | Variance explained |
| **SNR (dB)** | > 30 | 20-30 | < 20 | Signal quality |
| **PRD (%)** | < 5 | 5-10 | > 10 | ECG distortion |

---

## 1. Error Metrics (How Much Data Changed?)

### MAE (Mean Absolute Error)
**What it is**: Average absolute difference between original and anonymized values.

**Formula**: `MAE = mean(|original - anonymized|)`

**Example Values**:
- `MAE = 10.5` → On average, values differ by 10.5 ECG units
- `MAE = 25.3` → On average, values differ by 25.3 ECG units

**Interpretation**:
```
MAE < 15:      Excellent - minimal distortion
MAE = 15-30:   Good - moderate distortion
MAE = 30-50:   Acceptable - noticeable distortion
MAE > 50:      Poor - significant distortion
```

**Context**: If your ECG range is -200 to +200 (400 units total), MAE=20 means 5% relative error.

---

### RMSE (Root Mean Squared Error)
**What it is**: Square root of average squared differences. Penalizes large errors more than MAE.

**Formula**: `RMSE = sqrt(mean((original - anonymized)²))`

**Relationship**: `RMSE ≥ MAE` always (RMSE is more sensitive to outliers)

**Interpretation**:
```
RMSE / MAE ≈ 1.0-1.3:  Uniform errors (good)
RMSE / MAE > 1.5:      Large outlier errors (check data)
```

**Example**:
- `MAE=15, RMSE=18` → Ratio=1.2 → Consistent small errors ✓
- `MAE=15, RMSE=35` → Ratio=2.3 → Some large spikes ⚠️

---

### MAPE (Mean Absolute Percentage Error)
**What it is**: Average error as a percentage of original values.

**Formula**: `MAPE = mean(|original - anonymized| / |original|) × 100`

**Interpretation**:
```
MAPE < 5%:     Excellent
MAPE = 5-10%:  Good
MAPE = 10-20%: Acceptable
MAPE > 20%:    Poor
```

**Note**: Sensitive to small original values (division by zero issues). Use with caution for ECG near zero.

---

## 2. Distribution Metrics (Did Statistical Properties Change?)

### Mean Difference
**What it is**: Change in average value (bias).

**Formula**: `mean_diff = mean(anonymized) - mean(original)`

**Interpretation**:
```
mean_diff ≈ 0:     No bias (good)
mean_diff > 0:     Anonymized values shifted upward
mean_diff < 0:     Anonymized values shifted downward
```

**Example**:
- `Original mean = 25.3, Anonymized mean = 27.8, Diff = +2.5`
- → Anonymization adds +2.5 units bias (systematic shift)

**Acceptable**: `|mean_diff| < 5` for ECG data

---

### Standard Deviation Difference
**What it is**: Change in variability/spread.

**Formula**: `std_diff = std(anonymized) - std(original)`

**Interpretation**:
```
std_diff ≈ 0:      Variability preserved (ideal)
std_diff > 0:      More variable (generalized)
std_diff < 0:      Less variable (smoothed)
```

**Example**:
- `Original std = 45.2, Anonymized std = 38.7, Diff = -6.5`
- → Anonymization reduced variability by 6.5 units (14% reduction)

---

### Variance Ratio
**What it is**: Ratio of anonymized variance to original variance.

**Formula**: `variance_ratio = var(anonymized) / var(original)`

**Interpretation**:
```
ratio = 1.0:   Perfect variance preservation
ratio = 0.8-1.2: Good variance preservation
ratio < 0.8:   Over-smoothing (too uniform)
ratio > 1.2:   Increased variability (unusual)
```

---

## 3. Correlation & Similarity (How Related Are They?)

### Pearson Correlation (r)
**What it is**: Linear relationship strength between original and anonymized.

**Range**: -1 (perfect negative) to +1 (perfect positive)

**Interpretation**:
```
r > 0.95:      Excellent correlation (highly similar)
r = 0.90-0.95: Good correlation
r = 0.80-0.90: Acceptable correlation
r < 0.80:      Poor correlation (data heavily modified)
```

**Example**:
- `r = 0.987` → 98.7% linear correlation → Very strong relationship ✓
- `r = 0.823` → 82.3% linear correlation → Moderate relationship ⚠️

**P-value**: Should be < 0.001 (correlation is statistically significant)

---

### R² (Coefficient of Determination)
**What it is**: Proportion of variance explained.

**Formula**: `R² = 1 - (SS_residual / SS_total)`

**Interpretation**:
```
R² = 0.95: 95% of original variance is explained by anonymized
R² = 0.80: 80% of variance explained (20% lost)
```

**Relationship**: `R² ≈ (Pearson r)²`

**Example**:
- `r = 0.95, R² = 0.90` → 90% predictive power
- Anonymized data can predict 90% of original variation

---

### Spearman Correlation (ρ)
**What it is**: Rank-based correlation (non-parametric alternative to Pearson).

**When to use**: When relationship is non-linear or data has outliers.

**Interpretation**: Same scale as Pearson r (−1 to +1)

**Comparison**:
```
Pearson ≈ Spearman:    Linear relationship
Pearson < Spearman:    Non-linear but monotonic
Large difference:      Check for outliers
```

---

### Cosine Similarity
**What it is**: Angle between original and anonymized vectors.

**Range**: -1 to +1 (usually positive for similar data)

**Interpretation**:
```
cosine ≈ 1.0:  Very similar direction (good)
cosine = 0.9:  Some directional difference
cosine < 0.8:  Different patterns
```

**Use case**: Alternative similarity measure, less sensitive to magnitude differences.

---

## 4. Statistical Tests (Are Differences Significant?)

### Paired t-test
**What it is**: Tests if mean difference is statistically significant (parametric).

**Hypotheses**:
- H₀: No difference between original and anonymized means
- H₁: Significant difference exists

**Interpretation**:
```
p-value < 0.05:  Reject H₀ → Significant difference (expected!)
p-value > 0.05:  Fail to reject H₀ → No significant difference
```

**For anonymization**: We **expect** p < 0.05 (data was modified)

**Example**:
- `t-statistic = 12.34, p-value = 0.0001` → Significant change confirmed ✓

---

### Wilcoxon Signed-Rank Test
**What it is**: Non-parametric alternative to t-test (median-based).

**When to use**: When data is not normally distributed or has outliers.

**Interpretation**: Same as t-test (p < 0.05 = significant difference)

**Advantage**: More robust than t-test for non-normal data.

---

### Kolmogorov-Smirnov (KS) Test
**What it is**: Tests if two distributions are different.

**Hypotheses**:
- H₀: Distributions are the same
- H₁: Distributions differ

**Interpretation**:
```
p-value < 0.05:  Distributions differ (anonymization changed shape)
p-value > 0.05:  Distributions similar (good - shape preserved!)
```

**For anonymization**: We **prefer** p > 0.05 (distribution shape preserved)

**Example**:
- `KS statistic = 0.034, p-value = 0.234` → Distributions similar ✓
- Anonymization preserved overall distribution shape

---

## 5. Signal Quality Metrics (ECG-Specific)

### SNR (Signal-to-Noise Ratio)
**What it is**: Ratio of signal power to noise power (in decibels).

**Formula**: `SNR = 10 × log₁₀(signal_power / noise_power)`

**Interpretation**:
```
SNR > 30 dB:   Excellent quality (research grade)
SNR = 20-30 dB: Good quality (clinical acceptable)
SNR = 10-20 dB: Fair quality (usable but noisy)
SNR < 10 dB:    Poor quality (not recommended)
```

**Example**:
- `SNR = 28.5 dB` → Good quality, suitable for most analyses
- `SNR = 15.2 dB` → Fair quality, limited utility

**Context**: Medical ECG typically requires SNR > 20 dB

---

### PRD (Percentage Root mean squared Difference)
**What it is**: ECG compression/distortion metric (standard in biosignal processing).

**Formula**: `PRD = (RMSE / RMS_original) × 100`

**Interpretation**:
```
PRD < 5%:      Very good quality (near-lossless)
PRD = 5-10%:   Good quality (acceptable loss)
PRD = 10-15%:  Fair quality (noticeable distortion)
PRD > 15%:     Poor quality (significant distortion)
```

**Example**:
- `PRD = 7.8%` → Good quality, 7.8% distortion level
- Suitable for most clinical applications

**Standard**: Many ECG studies accept PRD < 9%

---

### NRMSE (Normalized Root Mean Squared Error)
**What it is**: RMSE normalized by data range (scale-independent).

**Formula**: `NRMSE = RMSE / (max(original) - min(original))`

**Interpretation**:
```
NRMSE < 0.05:  Excellent (< 5% of range)
NRMSE = 0.05-0.10: Good
NRMSE = 0.10-0.15: Acceptable
NRMSE > 0.15:  Poor (> 15% of range)
```

**Advantage**: Allows comparison across different ECG scales/amplitudes.

---

## Practical Decision Framework

### Step 1: Check Overall Quality
```
✓ Pearson r > 0.95
✓ MAE < 20
✓ SNR > 25 dB
✓ PRD < 10%
→ High quality anonymization
```

### Step 2: Check Distribution Preservation
```
✓ KS test p > 0.05
✓ Variance ratio ≈ 0.9-1.1
✓ |mean_diff| < 5
→ Statistical properties preserved
```

### Step 3: Verify Significance
```
✓ t-test p < 0.05 (data was changed)
✓ Wilcoxon p < 0.05 (confirms change)
→ Anonymization is effective
```

### Step 4: Select Best Combination

**For Maximum Quality** (research):
- Choose lowest MAE
- Example: K=2, Window=15s

**For Balanced Privacy-Quality**:
- Choose moderate K (5-10)
- Example: K=5, Window=15s

**For Maximum Privacy**:
- Choose highest K
- Example: K=20, Window=30s

---

## Real-World Examples

### Example 1: Excellent Anonymization
```
K=2, Window=15s:
- MAE = 12.3 (excellent)
- RMSE = 18.5 (good)
- Pearson r = 0.995 (excellent)
- SNR = 32.1 dB (excellent)
- PRD = 4.2% (very good)
- t-test p < 0.001 (significant)
- KS test p = 0.345 (distribution preserved)

Interpretation: Very high quality, minimal distortion, suitable for
clinical analysis. Trade-off: Low privacy (K=2).
```

### Example 2: Balanced Anonymization
```
K=5, Window=15s:
- MAE = 18.7 (good)
- RMSE = 24.3 (good)
- Pearson r = 0.987 (excellent)
- SNR = 28.4 dB (good)
- PRD = 7.8% (good)
- t-test p < 0.001 (significant)
- KS test p = 0.156 (distribution preserved)

Interpretation: Good quality with moderate privacy. Recommended
for most applications. Good balance of utility and privacy.
```

### Example 3: High Privacy, Lower Quality
```
K=20, Window=5s:
- MAE = 45.2 (poor)
- RMSE = 58.9 (poor)
- Pearson r = 0.923 (acceptable)
- SNR = 18.3 dB (fair)
- PRD = 15.7% (poor)
- t-test p < 0.001 (significant)
- KS test p = 0.012 (distribution changed)

Interpretation: High privacy but significant quality loss. May not
be suitable for detailed clinical analysis. Use only when maximum
privacy is required.
```

---

## Common Patterns

### Pattern 1: K-value Effect
```
As K increases (2 → 5 → 10 → 20):
- MAE ↑ (increases ~5-8 units per K step)
- Pearson r ↓ (decreases ~0.01 per K step)
- SNR ↓ (decreases ~2-3 dB per K step)
- Privacy ↑ (increases)

Conclusion: Higher K = More privacy, Less quality
```

### Pattern 2: Time Window Effect
```
As Window increases (5s → 10s → 15s → 20s → 30s):
- MAE ↓ (decreases, best at 15-20s)
- Pearson r ↑ (increases, peaks at 15s)
- SNR ↑ (increases with window)
- Diminishing returns after 15-20s

Conclusion: Larger windows help (up to 15-20s), then plateau
```

### Pattern 3: Interaction Effect
```
Small K + Large Window = Best Quality
Large K + Small Window = Worst Quality
Medium K + Medium Window = Balanced

Example:
K=2, 30s: MAE=14.5, r=0.994 (best quality)
K=20, 5s: MAE=52.3, r=0.912 (worst quality)
K=5, 15s: MAE=18.7, r=0.987 (balanced)
```

---

## For Research Papers

### Reporting Template

> "We evaluated 30 anonymization configurations (K ∈ {2,3,5,10,15,20},
> Time Window ∈ {5,10,15,20,30}s) using comprehensive statistical metrics.
> The optimal configuration (K=5, Window=15s) achieved MAE=18.7 (RMSE=24.3),
> Pearson r=0.987 (p<0.001), R²=0.974, and SNR=28.4dB (PRD=7.8%), indicating
> high data utility preservation. Paired t-tests confirmed significant differences
> (t=45.2, p<0.001), while Kolmogorov-Smirnov tests showed preserved
> distributional characteristics (D=0.034, p=0.156). This configuration balances
> privacy requirements with clinical utility, suitable for [your application]."

### Key Metrics to Report
1. **Primary**: MAE or RMSE (effect size)
2. **Correlation**: Pearson r with p-value
3. **Quality**: SNR or PRD (domain-specific)
4. **Significance**: t-test or Wilcoxon (p-value)
5. **Distribution**: KS test (preservation)

---

## Troubleshooting Interpretation

### Issue: All metrics look good except KS test (p < 0.05)
**Meaning**: Distribution shape changed but overall relationship maintained
**Action**: Check distribution plots, may still be acceptable

### Issue: High correlation but high error (r=0.95, MAE=40)
**Meaning**: Linear relationship preserved but with systematic bias
**Action**: Check mean_diff for bias, may need recalibration

### Issue: Low RMSE/MAE ratio (RMSE/MAE < 1.2)
**Meaning**: Very uniform errors, no outliers
**Status**: Good sign, consistent quality

### Issue: Very high RMSE/MAE ratio (> 2.0)
**Meaning**: Large outlier errors exist
**Action**: Investigate specific time windows with high errors

---

## Summary Checklist

Before publishing results, verify:

- [ ] MAE/RMSE are in acceptable range for your application
- [ ] Pearson r > 0.90 (preferably > 0.95)
- [ ] SNR > 20 dB for clinical applications
- [ ] PRD < 10% for ECG applications
- [ ] t-test p < 0.05 (anonymization was effective)
- [ ] KS test p > 0.05 (distribution preserved) - optional but preferred
- [ ] Variance ratio close to 1.0 (0.8-1.2)
- [ ] Mean bias is minimal (|mean_diff| < 5)
- [ ] Trade-off between K-value (privacy) and quality is justified

---

## Questions Answered

**Q1: Which combination is best?**
→ Lowest MAE + highest correlation (usually K=2-3, Window=15s)

**Q2: How much quality is lost?**
→ Check RMSE, SNR, PRD values against acceptable thresholds

**Q3: Is the difference significant?**
→ p-values from t-test < 0.05 (yes, data changed)

**Q4: How does K affect quality?**
→ Trend analysis: Higher K = Higher error, Lower correlation

**Q5: What's the optimal trade-off?**
→ Balance MAE vs K-value (typically K=5-10, Window=15s)

**Q6: Are distributions preserved?**
→ KS test p > 0.05 + variance ratio ≈ 1.0 = Yes

**Q7: Is it publication-worthy?**
→ SNR > 25dB + r > 0.95 + PRD < 10% = Yes

---

For more details, see README_STATISTICAL_ANALYSIS.md
