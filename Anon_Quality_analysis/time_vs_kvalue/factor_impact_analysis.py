"""
Statistical Analysis: K-value vs Time Window Impact on Anonymization Quality

This script determines which factor (K-value or Time Window) has a bigger impact
on anonymization quality using multiple statistical approaches:
1. Two-way ANOVA (Analysis of Variance)
2. Effect Size (Eta-squared η²)
3. Coefficient of Variation (CV)
4. Correlation Analysis
5. Range Analysis
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

# Read the data
df = pd.read_csv('detailed_statistical_analysis.csv')

# Define quality metrics to analyze (lower is better for most)
error_metrics = ['MAE', 'RMSE', 'MAPE', 'PRD_percent', 'NRMSE']
# Higher is better for these
quality_metrics_higher_better = ['pearson_r', 'cosine_similarity', 'r_squared', 'SNR_dB']

print("="*80)
print("FACTOR IMPACT ANALYSIS: K-VALUE vs TIME WINDOW")
print("="*80)

# ============================================================================
# 1. TWO-WAY ANOVA
# ============================================================================
print("\n" + "="*80)
print("1. TWO-WAY ANOVA (Analysis of Variance)")
print("="*80)
print("\nANOVA determines if K-value or Time Window has statistically significant")
print("impact on quality metrics. F-statistic shows the strength of impact.")
print("\nInterpretation:")
print("  - Higher F-statistic = Stronger impact")
print("  - p-value < 0.05 = Statistically significant impact")
print("-"*80)

anova_results = []

for metric in error_metrics + quality_metrics_higher_better:
    # Create groups
    k_groups = [df[df['k_value'] == k][metric].values for k in df['k_value'].unique()]
    window_groups = [df[df['time_window_ms'] == w][metric].values for w in df['time_window_ms'].unique()]

    # One-way ANOVA for each factor
    f_k, p_k = stats.f_oneway(*k_groups)
    f_window, p_window = stats.f_oneway(*window_groups)

    # Calculate effect size (Eta-squared)
    # η² = SS_between / SS_total
    # Eta-squared interpretation: 0.01=small, 0.06=medium, 0.14=large effect

    # For K-value
    grand_mean_k = df[metric].mean()
    ss_between_k = sum([len(g) * (np.mean(g) - grand_mean_k)**2 for g in k_groups])
    ss_total_k = sum([(x - grand_mean_k)**2 for g in k_groups for x in g])
    eta_squared_k = ss_between_k / ss_total_k if ss_total_k > 0 else 0

    # For Time Window
    ss_between_w = sum([len(g) * (np.mean(g) - grand_mean_k)**2 for g in window_groups])
    ss_total_w = sum([(x - grand_mean_k)**2 for g in window_groups for x in g])
    eta_squared_w = ss_between_w / ss_total_w if ss_total_w > 0 else 0

    anova_results.append({
        'Metric': metric,
        'F_K_value': f_k,
        'p_K_value': p_k,
        'η²_K_value': eta_squared_k,
        'F_Time_Window': f_window,
        'p_Time_Window': p_window,
        'η²_Time_Window': eta_squared_w,
        'Dominant_Factor': 'K-value' if f_k > f_window else 'Time Window',
        'F_Ratio': f_k / f_window if f_window > 0 else float('inf')
    })

anova_df = pd.DataFrame(anova_results)

# Display results
print(f"\n{'Metric':<15} {'F (K-value)':<12} {'F (Window)':<12} {'Eta2 (K)':<10} {'Eta2 (Window)':<10} {'Dominant':<12}")
print("-"*80)
for _, row in anova_df.iterrows():
    print(f"{row['Metric']:<15} {row['F_K_value']:>11.2f} {row['F_Time_Window']:>11.2f} "
          f"{row['η²_K_value']:>9.4f} {row['η²_Time_Window']:>9.4f} {row['Dominant_Factor']:<12}")

# Save ANOVA results
anova_df.to_csv('factor_impact_anova.csv', index=False)
print("\n[SAVED] Detailed ANOVA results saved to: factor_impact_anova.csv")

# ============================================================================
# 2. EFFECT SIZE SUMMARY
# ============================================================================
print("\n" + "="*80)
print("2. EFFECT SIZE SUMMARY (Eta-squared)")
print("="*80)
print("\nEta-squared measures the proportion of variance explained by each factor.")
print("Interpretation: 0.01=small, 0.06=medium, 0.14=large effect")
print("-"*80)

avg_eta_k = anova_df['η²_K_value'].mean()
avg_eta_w = anova_df['η²_Time_Window'].mean()

print(f"\nAverage Eta-squared across all metrics:")
print(f"  K-value:      {avg_eta_k:.4f}")
print(f"  Time Window:  {avg_eta_w:.4f}")
print(f"\nConclusion: {'K-value' if avg_eta_k > avg_eta_w else 'Time Window'} has larger average effect size")
print(f"Ratio (K/Window): {avg_eta_k/avg_eta_w:.2f}x")

# ============================================================================
# 3. COEFFICIENT OF VARIATION ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("3. COEFFICIENT OF VARIATION (CV) ANALYSIS")
print("="*80)
print("\nCV = (Standard Deviation / Mean) × 100%")
print("Higher CV indicates more variability caused by that factor.")
print("-"*80)

cv_results = []

for metric in error_metrics + quality_metrics_higher_better:
    # Calculate CV for each K-value (across different time windows)
    cv_by_k = []
    for k in df['k_value'].unique():
        values = df[df['k_value'] == k][metric].values
        cv = (np.std(values) / np.abs(np.mean(values))) * 100 if np.mean(values) != 0 else 0
        cv_by_k.append(cv)

    # Calculate CV for each time window (across different K-values)
    cv_by_window = []
    for w in df['time_window_ms'].unique():
        values = df[df['time_window_ms'] == w][metric].values
        cv = (np.std(values) / np.abs(np.mean(values))) * 100 if np.mean(values) != 0 else 0
        cv_by_window.append(cv)

    avg_cv_k = np.mean(cv_by_k)
    avg_cv_w = np.mean(cv_by_window)

    cv_results.append({
        'Metric': metric,
        'CV_K_value': avg_cv_k,
        'CV_Time_Window': avg_cv_w,
        'Higher_Variability': 'K-value' if avg_cv_k > avg_cv_w else 'Time Window',
        'CV_Ratio': avg_cv_k / avg_cv_w if avg_cv_w > 0 else float('inf')
    })

cv_df = pd.DataFrame(cv_results)

print(f"\n{'Metric':<15} {'CV (K-value)%':<15} {'CV (Window)%':<15} {'Higher Variability':<20}")
print("-"*80)
for _, row in cv_df.iterrows():
    print(f"{row['Metric']:<15} {row['CV_K_value']:>14.2f} {row['CV_Time_Window']:>14.2f} {row['Higher_Variability']:<20}")

cv_df.to_csv('factor_impact_cv.csv', index=False)
print("\n[SAVED] CV analysis saved to: factor_impact_cv.csv")

# ============================================================================
# 4. RANGE ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("4. RANGE ANALYSIS (Max - Min)")
print("="*80)
print("\nRange shows the spread of values caused by varying each factor.")
print("Larger range = Stronger impact on that metric.")
print("-"*80)

range_results = []

for metric in error_metrics + quality_metrics_higher_better:
    # Range for K-value (at same time window)
    ranges_by_k = []
    for w in df['time_window_ms'].unique():
        subset = df[df['time_window_ms'] == w][metric]
        ranges_by_k.append(subset.max() - subset.min())

    # Range for Time Window (at same K-value)
    ranges_by_w = []
    for k in df['k_value'].unique():
        subset = df[df['k_value'] == k][metric]
        ranges_by_w.append(subset.max() - subset.min())

    avg_range_k = np.mean(ranges_by_k)
    avg_range_w = np.mean(ranges_by_w)

    range_results.append({
        'Metric': metric,
        'Avg_Range_K': avg_range_k,
        'Avg_Range_Window': avg_range_w,
        'Larger_Impact': 'K-value' if avg_range_k > avg_range_w else 'Time Window',
        'Range_Ratio': avg_range_k / avg_range_w if avg_range_w > 0 else float('inf')
    })

range_df = pd.DataFrame(range_results)

print(f"\n{'Metric':<15} {'Range (K-value)':<16} {'Range (Window)':<16} {'Larger Impact':<15}")
print("-"*80)
for _, row in range_df.iterrows():
    print(f"{row['Metric']:<15} {row['Avg_Range_K']:>15.4f} {row['Avg_Range_Window']:>15.4f} {row['Larger_Impact']:<15}")

range_df.to_csv('factor_impact_range.csv', index=False)
print("\n[SAVED] Range analysis saved to: factor_impact_range.csv")

# ============================================================================
# 5. OVERALL SUMMARY
# ============================================================================
print("\n" + "="*80)
print("5. OVERALL SUMMARY - WHICH FACTOR HAS BIGGER IMPACT?")
print("="*80)

# Count votes from each method
k_votes = 0
w_votes = 0

# ANOVA F-statistic votes
k_votes += sum(anova_df['F_K_value'] > anova_df['F_Time_Window'])
w_votes += sum(anova_df['F_Time_Window'] > anova_df['F_K_value'])

# Effect size votes
k_votes += sum(anova_df['η²_K_value'] > anova_df['η²_Time_Window'])
w_votes += sum(anova_df['η²_Time_Window'] > anova_df['η²_K_value'])

# CV votes
k_votes += sum(cv_df['CV_K_value'] > cv_df['CV_Time_Window'])
w_votes += sum(cv_df['CV_Time_Window'] > cv_df['CV_K_value'])

# Range votes
k_votes += sum(range_df['Avg_Range_K'] > range_df['Avg_Range_Window'])
w_votes += sum(range_df['Avg_Range_Window'] > range_df['Avg_Range_K'])

total_votes = k_votes + w_votes

print(f"\nVoting Summary (across all metrics and methods):")
print(f"  K-value dominant:     {k_votes}/{total_votes} ({k_votes/total_votes*100:.1f}%)")
print(f"  Time Window dominant: {w_votes}/{total_votes} ({w_votes/total_votes*100:.1f}%)")

print(f"\n{'='*80}")
print(f"CONCLUSION: {'K-VALUE' if k_votes > w_votes else 'TIME WINDOW'} has bigger impact on anonymization quality")
print(f"{'='*80}")

# ============================================================================
# 6. VISUALIZATIONS
# ============================================================================
print("\n" + "="*80)
print("6. GENERATING VISUALIZATIONS")
print("="*80)

# Create figure with subplots
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Factor Impact Analysis: K-value vs Time Window', fontsize=16, fontweight='bold')

# Plot 1: F-statistics comparison
ax1 = axes[0, 0]
metrics_short = [m[:8] for m in anova_df['Metric']]
x = np.arange(len(metrics_short))
width = 0.35

bars1 = ax1.bar(x - width/2, anova_df['F_K_value'], width, label='K-value', color='#2E86AB')
bars2 = ax1.bar(x + width/2, anova_df['F_Time_Window'], width, label='Time Window', color='#A23B72')

ax1.set_xlabel('Metrics', fontweight='bold')
ax1.set_ylabel('F-statistic', fontweight='bold')
ax1.set_title('ANOVA F-statistics (Higher = Stronger Impact)', fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(metrics_short, rotation=45, ha='right')
ax1.legend()
ax1.grid(True, alpha=0.3, axis='y')

# Plot 2: Effect size (Eta-squared) comparison
ax2 = axes[0, 1]
bars1 = ax2.bar(x - width/2, anova_df['η²_K_value'], width, label='K-value', color='#2E86AB')
bars2 = ax2.bar(x + width/2, anova_df['η²_Time_Window'], width, label='Time Window', color='#A23B72')

ax2.set_xlabel('Metrics', fontweight='bold')
ax2.set_ylabel('Eta-squared (Effect Size)', fontweight='bold')
ax2.set_title('Effect Size - Proportion of Variance Explained', fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(metrics_short, rotation=45, ha='right')
ax2.legend()
ax2.grid(True, alpha=0.3, axis='y')
ax2.axhline(y=0.01, color='gray', linestyle='--', alpha=0.5, label='Small effect')
ax2.axhline(y=0.06, color='gray', linestyle='--', alpha=0.5, label='Medium effect')
ax2.axhline(y=0.14, color='gray', linestyle='--', alpha=0.5, label='Large effect')

# Plot 3: Coefficient of Variation comparison
ax3 = axes[1, 0]
bars1 = ax3.bar(x - width/2, cv_df['CV_K_value'], width, label='K-value', color='#2E86AB')
bars2 = ax3.bar(x + width/2, cv_df['CV_Time_Window'], width, label='Time Window', color='#A23B72')

ax3.set_xlabel('Metrics', fontweight='bold')
ax3.set_ylabel('Coefficient of Variation (%)', fontweight='bold')
ax3.set_title('Variability Caused by Each Factor (Higher = More Impact)', fontweight='bold')
ax3.set_xticks(x)
ax3.set_xticklabels(metrics_short, rotation=45, ha='right')
ax3.legend()
ax3.grid(True, alpha=0.3, axis='y')

# Plot 4: Summary pie chart
ax4 = axes[1, 1]
labels = [f'K-value\n({k_votes} votes)', f'Time Window\n({w_votes} votes)']
sizes = [k_votes, w_votes]
colors = ['#2E86AB', '#A23B72']
explode = (0.1, 0) if k_votes > w_votes else (0, 0.1)

ax4.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%',
        shadow=True, startangle=90, textprops={'fontsize': 12, 'fontweight': 'bold'})
ax4.set_title('Overall Impact: Which Factor Dominates?', fontweight='bold', pad=20)

plt.tight_layout()
plt.savefig('factor_impact_comparison.png', dpi=300, bbox_inches='tight')
print("\n[SAVED] Visualization saved to: factor_impact_comparison.png")

# ============================================================================
# 7. HEATMAP: Impact across metrics
# ============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# Prepare data for heatmaps
k_values = sorted(df['k_value'].unique())
time_windows = sorted(df['time_window_ms'].unique())

# Heatmap 1: MAE across K-value and Time Window
mae_pivot = df.pivot(index='k_value', columns='time_window_ms', values='MAE')
sns.heatmap(mae_pivot, annot=True, fmt='.2f', cmap='RdYlGn_r', ax=ax1, cbar_kws={'label': 'MAE'})
ax1.set_title('Mean Absolute Error (MAE)\nRows=K-value, Columns=Time Window(ms)', fontweight='bold')
ax1.set_xlabel('Time Window (ms)', fontweight='bold')
ax1.set_ylabel('K-value', fontweight='bold')

# Heatmap 2: Pearson correlation across K-value and Time Window
pearson_pivot = df.pivot(index='k_value', columns='time_window_ms', values='pearson_r')
sns.heatmap(pearson_pivot, annot=True, fmt='.3f', cmap='RdYlGn', ax=ax2, cbar_kws={'label': 'Pearson r'})
ax2.set_title('Pearson Correlation (r)\nRows=K-value, Columns=Time Window(ms)', fontweight='bold')
ax2.set_xlabel('Time Window (ms)', fontweight='bold')
ax2.set_ylabel('K-value', fontweight='bold')

plt.tight_layout()
plt.savefig('factor_impact_heatmaps.png', dpi=300, bbox_inches='tight')
print("[SAVED] Heatmaps saved to: factor_impact_heatmaps.png")

# ============================================================================
# 8. METRIC-SPECIFIC IMPACT ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("7. METRIC-SPECIFIC RECOMMENDATIONS")
print("="*80)

print("\nBased on the analysis, here are the key findings:")
print("\nFor ERROR metrics (MAE, RMSE, MAPE, PRD, NRMSE):")
k_error_votes = sum(anova_df[anova_df['Metric'].isin(error_metrics)]['F_K_value'] >
                    anova_df[anova_df['Metric'].isin(error_metrics)]['F_Time_Window'])
if k_error_votes > len(error_metrics) / 2:
    print("  * K-value has STRONGER impact on error magnitude")
    print("  * Recommendation: Prioritize K-value selection to control error")
else:
    print("  * Time Window has STRONGER impact on error magnitude")
    print("  * Recommendation: Prioritize time window selection to control error")

print("\nFor QUALITY metrics (Pearson r, Cosine similarity, R², SNR):")
k_quality_votes = sum(anova_df[anova_df['Metric'].isin(quality_metrics_higher_better)]['F_K_value'] >
                      anova_df[anova_df['Metric'].isin(quality_metrics_higher_better)]['F_Time_Window'])
if k_quality_votes > len(quality_metrics_higher_better) / 2:
    print("  * K-value has STRONGER impact on signal quality")
    print("  * Recommendation: Prioritize K-value selection to maintain quality")
else:
    print("  * Time Window has STRONGER impact on signal quality")
    print("  * Recommendation: Prioritize time window selection to maintain quality")

print("\n" + "="*80)
print("ANALYSIS COMPLETE")
print("="*80)
print("\nGenerated files:")
print("  1. factor_impact_anova.csv          - ANOVA F-statistics and effect sizes")
print("  2. factor_impact_cv.csv             - Coefficient of Variation analysis")
print("  3. factor_impact_range.csv          - Range analysis")
print("  4. factor_impact_comparison.png     - Visual comparison charts")
print("  5. factor_impact_heatmaps.png       - Heatmaps showing patterns")
print("="*80)
