"""
Statistical Analysis of ECG Anonymization Quality

This script performs comprehensive quantitative analysis comparing original vs anonymized ECG data.

Metrics Calculated:
1. Error Metrics:
   - Mean Absolute Error (MAE)
   - Mean Squared Error (MSE)
   - Root Mean Squared Error (RMSE)
   - Mean Absolute Percentage Error (MAPE)

2. Distribution Metrics:
   - Mean difference
   - Standard deviation difference
   - Median difference
   - Variance ratio

3. Correlation & Similarity:
   - Pearson correlation
   - Spearman correlation
   - Cosine similarity
   - R-squared (coefficient of determination)

4. Statistical Tests:
   - Paired t-test
   - Wilcoxon signed-rank test
   - Kolmogorov-Smirnov test

5. Data Quality Metrics:
   - Signal-to-Noise Ratio (SNR)
   - Percentage of Root mean squared Difference (PRD)
   - Normalized Root Mean Square Error (NRMSE)

Output:
- Detailed CSV report with all metrics
- Summary statistics table
- Heatmap visualizations
- Ranking of best combinations
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from scipy import stats
from scipy.spatial.distance import cosine
import json
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# Configuration
ORIGINAL_DATA_PATH = r"C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\.claude\my_prompts\anon_quality\data\k3\k3_5s_original.csv"
RESULTS_DIR = r"C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\.claude\my_prompts\anon_quality\oneData_comparison\results"
OUTPUT_DIR = r"C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\.claude\my_prompts\anon_quality\oneData_comparison\analysis"


def load_and_align_data(original_csv, anonymized_csv):
    """
    Load both original and anonymized data and align them by timestamp.

    Returns:
        Tuple of (original_ecg, anonymized_ecg) as aligned numpy arrays
    """
    try:
        # Load original
        orig = pd.read_csv(original_csv)
        orig = orig[['timestamp', 'ecg']].copy()
        orig = orig[(orig['ecg'] != 0) & (orig['ecg'] >= -2500) & (orig['ecg'] <= 2500)]

        # Load anonymized
        anon = pd.read_csv(anonymized_csv)
        anon = anon[['timestamp', 'ecg']].copy()
        anon = anon[(anon['ecg'] != 0) & (anon['ecg'] >= -2500) & (anon['ecg'] <= 2500)]

        # Merge on timestamp to align
        merged = pd.merge(orig, anon, on='timestamp', how='inner', suffixes=('_orig', '_anon'))

        if len(merged) == 0:
            return None, None

        return merged['ecg_orig'].values, merged['ecg_anon'].values

    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return None, None


def calculate_error_metrics(original, anonymized):
    """
    Calculate error-based metrics.

    Returns:
        Dictionary with MAE, MSE, RMSE, MAPE
    """
    # Mean Absolute Error
    mae = np.mean(np.abs(original - anonymized))

    # Mean Squared Error
    mse = np.mean((original - anonymized) ** 2)

    # Root Mean Squared Error
    rmse = np.sqrt(mse)

    # Mean Absolute Percentage Error
    # Avoid division by zero
    mask = original != 0
    if np.any(mask):
        mape = np.mean(np.abs((original[mask] - anonymized[mask]) / original[mask])) * 100
    else:
        mape = np.nan

    return {
        'MAE': mae,
        'MSE': mse,
        'RMSE': rmse,
        'MAPE': mape
    }


def calculate_distribution_metrics(original, anonymized):
    """
    Calculate distribution-based metrics.

    Returns:
        Dictionary with mean, std, median differences
    """
    mean_diff = np.mean(anonymized) - np.mean(original)
    std_diff = np.std(anonymized) - np.std(original)
    median_diff = np.median(anonymized) - np.median(original)

    # Variance ratio
    var_orig = np.var(original)
    var_anon = np.var(anonymized)
    variance_ratio = var_anon / var_orig if var_orig != 0 else np.nan

    return {
        'mean_diff': mean_diff,
        'std_diff': std_diff,
        'median_diff': median_diff,
        'variance_ratio': variance_ratio,
        'original_mean': np.mean(original),
        'anonymized_mean': np.mean(anonymized),
        'original_std': np.std(original),
        'anonymized_std': np.std(anonymized)
    }


def calculate_correlation_metrics(original, anonymized):
    """
    Calculate correlation and similarity metrics.

    Returns:
        Dictionary with Pearson, Spearman, Cosine similarity, R²
    """
    # Pearson correlation
    pearson_r, pearson_p = stats.pearsonr(original, anonymized)

    # Spearman correlation (rank-based)
    spearman_r, spearman_p = stats.spearmanr(original, anonymized)

    # Cosine similarity
    cosine_sim = 1 - cosine(original, anonymized)

    # R-squared (coefficient of determination)
    ss_res = np.sum((original - anonymized) ** 2)
    ss_tot = np.sum((original - np.mean(original)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else np.nan

    return {
        'pearson_r': pearson_r,
        'pearson_p_value': pearson_p,
        'spearman_r': spearman_r,
        'spearman_p_value': spearman_p,
        'cosine_similarity': cosine_sim,
        'r_squared': r_squared
    }


def calculate_statistical_tests(original, anonymized):
    """
    Perform statistical significance tests.

    Returns:
        Dictionary with test statistics and p-values
    """
    # Paired t-test (parametric)
    t_stat, t_pval = stats.ttest_rel(original, anonymized)

    # Wilcoxon signed-rank test (non-parametric)
    wilcoxon_stat, wilcoxon_pval = stats.wilcoxon(original, anonymized)

    # Kolmogorov-Smirnov test (distribution comparison)
    ks_stat, ks_pval = stats.ks_2samp(original, anonymized)

    return {
        't_statistic': t_stat,
        't_p_value': t_pval,
        'wilcoxon_statistic': wilcoxon_stat,
        'wilcoxon_p_value': wilcoxon_pval,
        'ks_statistic': ks_stat,
        'ks_p_value': ks_pval
    }


def calculate_quality_metrics(original, anonymized):
    """
    Calculate signal quality metrics specific to ECG/biosignals.

    Returns:
        Dictionary with SNR, PRD, NRMSE
    """
    # Signal-to-Noise Ratio (SNR)
    signal_power = np.mean(original ** 2)
    noise_power = np.mean((original - anonymized) ** 2)
    snr_db = 10 * np.log10(signal_power / noise_power) if noise_power != 0 else np.inf

    # Percentage Root mean squared Difference (PRD)
    # Common metric in ECG compression/processing
    prd = (np.sqrt(np.mean((original - anonymized) ** 2)) / np.sqrt(np.mean(original ** 2))) * 100

    # Normalized RMSE
    rmse = np.sqrt(np.mean((original - anonymized) ** 2))
    nrmse = rmse / (np.max(original) - np.min(original)) if (np.max(original) - np.min(original)) != 0 else np.nan

    return {
        'SNR_dB': snr_db,
        'PRD_percent': prd,
        'NRMSE': nrmse
    }


def analyze_combination(k_value, time_window_ms, original_csv, anonymized_csv):
    """
    Perform complete statistical analysis for one combination.

    Returns:
        Dictionary with all metrics
    """
    print(f"  Analyzing K={k_value}, Window={time_window_ms}ms...")

    # Load and align data
    original, anonymized = load_and_align_data(original_csv, anonymized_csv)

    if original is None or anonymized is None:
        print(f"    ⚠️ Failed to load or align data")
        return None

    if len(original) == 0:
        print(f"    ⚠️ No data after alignment")
        return None

    print(f"    Aligned {len(original)} data points")

    # Calculate all metrics
    results = {
        'k_value': k_value,
        'time_window_ms': time_window_ms,
        'time_window_s': time_window_ms / 1000,
        'n_samples': len(original)
    }

    # 1. Error metrics
    error_metrics = calculate_error_metrics(original, anonymized)
    results.update(error_metrics)

    # 2. Distribution metrics
    dist_metrics = calculate_distribution_metrics(original, anonymized)
    results.update(dist_metrics)

    # 3. Correlation metrics
    corr_metrics = calculate_correlation_metrics(original, anonymized)
    results.update(corr_metrics)

    # 4. Statistical tests
    stat_tests = calculate_statistical_tests(original, anonymized)
    results.update(stat_tests)

    # 5. Quality metrics
    quality_metrics = calculate_quality_metrics(original, anonymized)
    results.update(quality_metrics)

    print(f"    ✅ MAE={results['MAE']:.2f}, RMSE={results['RMSE']:.2f}, "
          f"Pearson r={results['pearson_r']:.4f}, SNR={results['SNR_dB']:.2f}dB")

    return results


def discover_result_files():
    """
    Discover all anonymized CSV files.

    Returns:
        Dictionary: {k_value: {time_window_ms: file_path}}
    """
    results_path = Path(RESULTS_DIR)

    if not results_path.exists():
        return {}

    data_structure = {}

    for csv_file in results_path.glob("k*_*ms_anonymized.csv"):
        filename = csv_file.stem
        parts = filename.replace('_anonymized', '').split('_')

        if len(parts) >= 2:
            k_value = int(parts[0].replace('k', ''))
            time_window_ms = int(parts[1].replace('ms', ''))

            if k_value not in data_structure:
                data_structure[k_value] = {}

            data_structure[k_value][time_window_ms] = str(csv_file)

    return data_structure


def create_heatmap_visualization(df, metric_name, output_path):
    """
    Create heatmap visualization for a specific metric.
    """
    # Pivot data for heatmap
    pivot = df.pivot(index='k_value', columns='time_window_s', values=metric_name)

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[f"{col}s" for col in pivot.columns],
        y=[f"K={idx}" for idx in pivot.index],
        colorscale='RdYlGn_r' if metric_name in ['MAE', 'MSE', 'RMSE', 'PRD_percent'] else 'RdYlGn',
        text=np.round(pivot.values, 2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title=metric_name)
    ))

    fig.update_layout(
        title=f'{metric_name} Heatmap (Lower is better for errors, Higher for correlations)',
        xaxis_title='Time Window',
        yaxis_title='K-Value',
        width=800,
        height=600
    )

    fig.write_html(output_path)
    print(f"  💾 Saved heatmap: {Path(output_path).name}")


def create_summary_visualizations(df, output_dir):
    """
    Create summary visualization plots.
    """
    print("\n📊 Creating summary visualizations...")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 1. MAE Heatmap
    create_heatmap_visualization(df, 'MAE', output_path / 'heatmap_MAE.html')

    # 2. RMSE Heatmap
    create_heatmap_visualization(df, 'RMSE', output_path / 'heatmap_RMSE.html')

    # 3. Pearson Correlation Heatmap
    create_heatmap_visualization(df, 'pearson_r', output_path / 'heatmap_correlation.html')

    # 4. SNR Heatmap
    create_heatmap_visualization(df, 'SNR_dB', output_path / 'heatmap_SNR.html')

    # 5. Multi-metric comparison
    create_multi_metric_plot(df, output_path / 'multi_metric_comparison.html')


def create_multi_metric_plot(df, output_path):
    """
    Create multi-panel plot showing different metrics across combinations.
    """
    # Sort by k_value and time_window
    df_sorted = df.sort_values(['k_value', 'time_window_ms'])
    df_sorted['combination'] = df_sorted.apply(
        lambda row: f"K{int(row['k_value'])}_W{int(row['time_window_s'])}s",
        axis=1
    )

    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=['MAE', 'RMSE', 'Pearson r', 'SNR (dB)', 'PRD (%)', 'R²'],
        vertical_spacing=0.12,
        horizontal_spacing=0.1
    )

    # 1. MAE
    fig.add_trace(go.Bar(
        x=df_sorted['combination'],
        y=df_sorted['MAE'],
        name='MAE',
        marker_color='indianred',
        showlegend=False
    ), row=1, col=1)

    # 2. RMSE
    fig.add_trace(go.Bar(
        x=df_sorted['combination'],
        y=df_sorted['RMSE'],
        name='RMSE',
        marker_color='lightsalmon',
        showlegend=False
    ), row=1, col=2)

    # 3. Pearson r
    fig.add_trace(go.Bar(
        x=df_sorted['combination'],
        y=df_sorted['pearson_r'],
        name='Pearson r',
        marker_color='lightblue',
        showlegend=False
    ), row=2, col=1)

    # 4. SNR
    fig.add_trace(go.Bar(
        x=df_sorted['combination'],
        y=df_sorted['SNR_dB'],
        name='SNR',
        marker_color='lightgreen',
        showlegend=False
    ), row=2, col=2)

    # 5. PRD
    fig.add_trace(go.Bar(
        x=df_sorted['combination'],
        y=df_sorted['PRD_percent'],
        name='PRD',
        marker_color='plum',
        showlegend=False
    ), row=3, col=1)

    # 6. R²
    fig.add_trace(go.Bar(
        x=df_sorted['combination'],
        y=df_sorted['r_squared'],
        name='R²',
        marker_color='khaki',
        showlegend=False
    ), row=3, col=2)

    fig.update_layout(
        title_text='Multi-Metric Comparison Across All Combinations',
        height=1200,
        width=1400,
        showlegend=False
    )

    # Rotate x-axis labels
    fig.update_xaxes(tickangle=-45)

    fig.write_html(output_path)
    print(f"  💾 Saved multi-metric plot: {Path(output_path).name}")


def generate_summary_report(df, output_dir):
    """
    Generate text summary report with key findings.
    """
    print("\n📝 Generating summary report...")

    output_path = Path(output_dir) / 'analysis_summary.txt'

    with open(output_path, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("ECG ANONYMIZATION QUALITY - STATISTICAL ANALYSIS SUMMARY\n")
        f.write("=" * 80 + "\n\n")

        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total combinations analyzed: {len(df)}\n\n")

        # Overall statistics
        f.write("-" * 80 + "\n")
        f.write("OVERALL STATISTICS\n")
        f.write("-" * 80 + "\n\n")

        f.write(f"MAE:  Mean={df['MAE'].mean():.2f}, Min={df['MAE'].min():.2f}, Max={df['MAE'].max():.2f}\n")
        f.write(f"RMSE: Mean={df['RMSE'].mean():.2f}, Min={df['RMSE'].min():.2f}, Max={df['RMSE'].max():.2f}\n")
        f.write(f"Pearson r: Mean={df['pearson_r'].mean():.4f}, Min={df['pearson_r'].min():.4f}, Max={df['pearson_r'].max():.4f}\n")
        f.write(f"SNR (dB): Mean={df['SNR_dB'].mean():.2f}, Min={df['SNR_dB'].min():.2f}, Max={df['SNR_dB'].max():.2f}\n\n")

        # Best combinations (lowest error)
        f.write("-" * 80 + "\n")
        f.write("TOP 5 COMBINATIONS (Lowest MAE = Best Quality)\n")
        f.write("-" * 80 + "\n\n")

        top5_mae = df.nsmallest(5, 'MAE')
        for idx, row in top5_mae.iterrows():
            f.write(f"{int(idx+1)}. K={int(row['k_value'])}, Window={row['time_window_s']:.0f}s: "
                   f"MAE={row['MAE']:.2f}, RMSE={row['RMSE']:.2f}, r={row['pearson_r']:.4f}\n")

        f.write("\n")

        # Worst combinations (highest error)
        f.write("-" * 80 + "\n")
        f.write("BOTTOM 5 COMBINATIONS (Highest MAE = Worst Quality)\n")
        f.write("-" * 80 + "\n\n")

        bottom5_mae = df.nlargest(5, 'MAE')
        for idx, row in bottom5_mae.iterrows():
            f.write(f"{int(idx+1)}. K={int(row['k_value'])}, Window={row['time_window_s']:.0f}s: "
                   f"MAE={row['MAE']:.2f}, RMSE={row['RMSE']:.2f}, r={row['pearson_r']:.4f}\n")

        f.write("\n")

        # Best correlation
        f.write("-" * 80 + "\n")
        f.write("TOP 5 COMBINATIONS (Highest Correlation)\n")
        f.write("-" * 80 + "\n\n")

        top5_corr = df.nlargest(5, 'pearson_r')
        for idx, row in top5_corr.iterrows():
            f.write(f"{int(idx+1)}. K={int(row['k_value'])}, Window={row['time_window_s']:.0f}s: "
                   f"r={row['pearson_r']:.4f}, MAE={row['MAE']:.2f}, RMSE={row['RMSE']:.2f}\n")

        f.write("\n")

        # Effect of K-value
        f.write("-" * 80 + "\n")
        f.write("EFFECT OF K-VALUE (Average across all time windows)\n")
        f.write("-" * 80 + "\n\n")

        k_stats = df.groupby('k_value').agg({
            'MAE': 'mean',
            'RMSE': 'mean',
            'pearson_r': 'mean',
            'SNR_dB': 'mean'
        }).round(2)

        for k_val, row in k_stats.iterrows():
            f.write(f"K={int(k_val)}: MAE={row['MAE']:.2f}, RMSE={row['RMSE']:.2f}, "
                   f"r={row['pearson_r']:.4f}, SNR={row['SNR_dB']:.2f}dB\n")

        f.write("\n")

        # Effect of time window
        f.write("-" * 80 + "\n")
        f.write("EFFECT OF TIME WINDOW (Average across all K-values)\n")
        f.write("-" * 80 + "\n\n")

        tw_stats = df.groupby('time_window_s').agg({
            'MAE': 'mean',
            'RMSE': 'mean',
            'pearson_r': 'mean',
            'SNR_dB': 'mean'
        }).round(2)

        for tw_val, row in tw_stats.iterrows():
            f.write(f"Window={tw_val:.0f}s: MAE={row['MAE']:.2f}, RMSE={row['RMSE']:.2f}, "
                   f"r={row['pearson_r']:.4f}, SNR={row['SNR_dB']:.2f}dB\n")

        f.write("\n")

        # Key findings
        f.write("-" * 80 + "\n")
        f.write("KEY FINDINGS\n")
        f.write("-" * 80 + "\n\n")

        best_combo = df.loc[df['MAE'].idxmin()]
        worst_combo = df.loc[df['MAE'].idxmax()]

        f.write(f"1. Best combination: K={int(best_combo['k_value'])}, Window={best_combo['time_window_s']:.0f}s\n")
        f.write(f"   - Achieves MAE={best_combo['MAE']:.2f} with correlation r={best_combo['pearson_r']:.4f}\n\n")

        f.write(f"2. Worst combination: K={int(worst_combo['k_value'])}, Window={worst_combo['time_window_s']:.0f}s\n")
        f.write(f"   - Has MAE={worst_combo['MAE']:.2f} with correlation r={worst_combo['pearson_r']:.4f}\n\n")

        k_trend = k_stats['MAE'].diff().mean()
        f.write(f"3. K-value trend: MAE {'increases' if k_trend > 0 else 'decreases'} as K increases\n")
        f.write(f"   - Average change per K increment: {abs(k_trend):.2f}\n\n")

        tw_trend = tw_stats['MAE'].diff().mean()
        f.write(f"4. Time window trend: MAE {'increases' if tw_trend > 0 else 'decreases'} as window increases\n")
        f.write(f"   - Average change per 5s increment: {abs(tw_trend):.2f}\n\n")

        f.write("=" * 80 + "\n")

    print(f"  💾 Saved summary report: {output_path.name}")


def main():
    """
    Main function to perform statistical analysis on all combinations.
    """
    print("=" * 80)
    print("Statistical Analysis of ECG Anonymization Quality")
    print("=" * 80)

    # Discover result files
    print("\n🔍 Discovering result files...")
    data_structure = discover_result_files()

    if not data_structure:
        print("❌ No result files found. Run apply_all_anonymization_combinations.py first.")
        return

    print(f"📁 Found results for {len(data_structure)} K-values")

    # Analyze all combinations
    print("\n🔬 Analyzing all combinations...")
    print("=" * 80)

    all_results = []

    for k_value in sorted(data_structure.keys()):
        for time_window_ms in sorted(data_structure[k_value].keys()):
            anonymized_csv = data_structure[k_value][time_window_ms]

            result = analyze_combination(
                k_value,
                time_window_ms,
                ORIGINAL_DATA_PATH,
                anonymized_csv
            )

            if result is not None:
                all_results.append(result)

    if not all_results:
        print("\n❌ No results generated. Check data paths.")
        return

    # Create DataFrame
    df = pd.DataFrame(all_results)

    # Save detailed results to CSV
    output_dir = Path(OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_path = output_dir / 'detailed_statistical_analysis.csv'
    df.to_csv(csv_path, index=False)

    print(f"\n💾 Saved detailed results: {csv_path}")

    # Display summary
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE - SUMMARY")
    print("=" * 80)

    print(f"\nTotal combinations analyzed: {len(df)}")
    print(f"\nError Metrics (Average):")
    print(f"  MAE:  {df['MAE'].mean():.2f} (min={df['MAE'].min():.2f}, max={df['MAE'].max():.2f})")
    print(f"  RMSE: {df['RMSE'].mean():.2f} (min={df['RMSE'].min():.2f}, max={df['RMSE'].max():.2f})")

    print(f"\nCorrelation Metrics (Average):")
    print(f"  Pearson r:  {df['pearson_r'].mean():.4f} (min={df['pearson_r'].min():.4f}, max={df['pearson_r'].max():.4f})")
    print(f"  Spearman r: {df['spearman_r'].mean():.4f}")

    print(f"\nQuality Metrics (Average):")
    print(f"  SNR: {df['SNR_dB'].mean():.2f} dB")
    print(f"  PRD: {df['PRD_percent'].mean():.2f}%")

    # Best and worst
    best_idx = df['MAE'].idxmin()
    worst_idx = df['MAE'].idxmax()

    print(f"\n🏆 Best combination (Lowest MAE):")
    print(f"  K={int(df.loc[best_idx, 'k_value'])}, Window={df.loc[best_idx, 'time_window_s']:.0f}s")
    print(f"  MAE={df.loc[best_idx, 'MAE']:.2f}, r={df.loc[best_idx, 'pearson_r']:.4f}")

    print(f"\n⚠️  Worst combination (Highest MAE):")
    print(f"  K={int(df.loc[worst_idx, 'k_value'])}, Window={df.loc[worst_idx, 'time_window_s']:.0f}s")
    print(f"  MAE={df.loc[worst_idx, 'MAE']:.2f}, r={df.loc[worst_idx, 'pearson_r']:.4f}")

    # Create visualizations
    create_summary_visualizations(df, output_dir)

    # Generate summary report
    generate_summary_report(df, output_dir)

    print("\n✅ Statistical analysis complete!")
    print(f"📁 All results saved to: {OUTPUT_DIR}")
    print("=" * 80)


if __name__ == "__main__":
    main()
