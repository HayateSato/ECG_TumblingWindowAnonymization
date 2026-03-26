"""
ECG Anonymization - 2x2 Grid Comparison Plot

Creates a matplotlib 2x2 grid comparing data quality across different
K-values (rows) and time windows (columns), with Pearson's R correlation.

Layout:
    Top-left:     K=2,  Time Window=5s
    Top-right:    K=2,  Time Window=30s
    Bottom-left:  K=20, Time Window=5s
    Bottom-right: K=20, Time Window=30s

Data format (results directory):
    Files: k{K}_{TIME_MS}ms_anonymized.csv
    Columns: timestamp, ecg (anonymized), range_value
    - range_value is a single number → original value (not anonymized)
    - range_value is "min;max"       → anonymized to midpoint
    - range_value is "*"             → suppressed

    Original signal is loaded from: Original_dataset_for ECG_Anon.csv
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from scipy import stats
import matplotlib.pyplot as plt
import os

# Configuration
ORIGINAL_DATA = r"Anonymized_ECG_csv\Original_dataset_for_ECG_Anon.csv"
ANON_DATA_DIR = r"Anonymized_ECG_csv\All_combinations_output"
OUTPUT_DIR = r"ECG_Signal_visualizations"

# Which K-values and time windows to compare (rows x columns)
K_VALUES = [2, 20]
TIME_WINDOWS = ["5s", "30s"]

# Time filter: show 5 seconds from the middle of the data
TIME_FILTER_DURATION = 5  # seconds of data to display
TIME_FILTER_POSITION = "middle"  # "start", "middle", or "end"

# Export settings
SAVE_FORMAT = "png"  # "png" or "pdf" or "svg"
EXPORT_DPI = 600


def build_file_path(k_value, time_window_str):
    """Build CSV file path. time_window_str is e.g. '5s' or '30s'."""
    ms = int(time_window_str.replace("s", "")) * 1000
    filename = f"k{k_value}_{ms}ms_anonymized.csv"
    return os.path.join(ANON_DATA_DIR, filename)


def load_anonymized_data(csv_path, filter_duration=None, filter_position="middle"):
    """Load an anonymized CSV and return DataFrame with timestamp, ecg, relative_time."""
    data = pd.read_csv(csv_path)
    data = data[['timestamp', 'ecg']].copy()
    data = data[(data['ecg'] != 0) & (data['ecg'] >= -2500) & (data['ecg'] <= 2500)]
    data['timestamp_dt'] = data['timestamp'].apply(lambda x: datetime.fromtimestamp(x / 1000.0))

    if filter_duration is not None:
        data = _apply_time_filter(data, filter_duration, filter_position)

    start_time = data['timestamp_dt'].min()
    data['relative_time'] = (data['timestamp_dt'] - start_time).dt.total_seconds()
    return data


def load_original_signal(filter_duration=None, filter_position="middle"):
    """Load the original ECG signal from the source CSV."""
    # path = os.path.join(DATA_DIR, "Original_dataset_for_ECG_Anon.csv")
    data = pd.read_csv(ORIGINAL_DATA, usecols=['timestamp', 'ecg'])
    data = data.dropna(subset=['ecg'])
    data = data[(data['ecg'] != 0) & (data['ecg'] >= -2500) & (data['ecg'] <= 2500)]
    data['timestamp_dt'] = data['timestamp'].apply(lambda x: datetime.fromtimestamp(x / 1000.0))

    if filter_duration is not None:
        data = _apply_time_filter(data, filter_duration, filter_position)

    start_time = data['timestamp_dt'].min()
    data['relative_time'] = (data['timestamp_dt'] - start_time).dt.total_seconds()
    return data


def _apply_time_filter(data, duration, position):
    """Filter to a time window of `duration` seconds from the given position."""
    min_time = data['timestamp_dt'].min()
    max_time = data['timestamp_dt'].max()
    total = (max_time - min_time).total_seconds()

    if total <= duration:
        return data

    if position == "start":
        window_start = min_time
    elif position == "end":
        window_start = max_time - timedelta(seconds=duration)
    else:  # middle
        mid = min_time + timedelta(seconds=total / 2)
        window_start = mid - timedelta(seconds=duration / 2)

    window_end = window_start + timedelta(seconds=duration)
    return data[(data['timestamp_dt'] >= window_start) & (data['timestamp_dt'] <= window_end)]


def compute_pearson_r(original, anonymized):
    """Compute Pearson's R between original and anonymized, aligned by timestamp."""
    if original is None or anonymized is None:
        return None

    # Merge on raw timestamp for exact alignment
    merged = pd.merge(original[['timestamp', 'ecg']],
                      anonymized[['timestamp', 'ecg']],
                      on='timestamp', suffixes=('_orig', '_anon'))

    if len(merged) < 10:
        return None

    r, _ = stats.pearsonr(merged['ecg_orig'], merged['ecg_anon'])
    return r


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load the original signal once (shared across all subplots)
    print("Loading original signal...")
    original = load_original_signal(filter_duration=TIME_FILTER_DURATION,
                                    filter_position=TIME_FILTER_POSITION)
    print(f"  {len(original)} samples loaded")

    n_rows = len(K_VALUES)
    n_cols = len(TIME_WINDOWS)

    fig, axes = plt.subplots(n_rows, n_cols, figsize=(10, 6), constrained_layout=True)

    # fig.suptitle("Comparison of Data Quality Across Different Time Windows",
    #              fontsize=13, fontweight='bold')

    for row_idx, k_val in enumerate(K_VALUES):
        for col_idx, tw in enumerate(TIME_WINDOWS):
            ax = axes[row_idx, col_idx]

            # Load anonymized data
            anon_path = build_file_path(k_val, tw)
            anonymized = load_anonymized_data(anon_path,
                                              filter_duration=TIME_FILTER_DURATION,
                                              filter_position=TIME_FILTER_POSITION)

            # Compute Pearson's R
            r_value = compute_pearson_r(original, anonymized)
            r_str = f"{r_value:.3f}" if r_value is not None else "N/A"

            # Plot original (dashed grey)
            ax.plot(original['relative_time'], original['ecg'],
                    color='#c0c0c0', linewidth=0.8, linestyle='--', label='Original')

            # Plot in a different color based on K value
            if k_val == 20:
                ax.plot(anonymized['relative_time'], anonymized['ecg'],
                    color='#ff7f0e', linewidth=0.8, label='Anonymized')
                ax.set_title(f"Privacy Guarantee K={k_val}\n when anonymized with Time Window Size (T) ={tw}",
                            fontsize=10)
            else:
                ax.plot(anonymized['relative_time'], anonymized['ecg'],
                        color="#0D2FEE", linewidth=0.8, label='Anonymized')
                ax.set_title(f"Privacy Guarantee K={k_val}\n when anonymized with Time Window Size (T) ={tw}",
                        fontsize=10)

            ax.set_xlabel("Time (seconds)", fontsize=9)
            ax.set_ylabel("ECG Value (uV)", fontsize=9)
            ax.legend(fontsize=7, loc='upper right')
            ax.tick_params(labelsize=8)

    # Save
    if SAVE_FORMAT == "png":
        output_path = os.path.join(OUTPUT_DIR, f"comparison_2x2_grid_{TIME_FILTER_POSITION}.png")
        fig.savefig(output_path, dpi=EXPORT_DPI, bbox_inches='tight')
        print(f"Saved to: {output_path}")
    elif SAVE_FORMAT == "pdf":
        output_path = os.path.join(OUTPUT_DIR, f"comparison_2x2_grid_{TIME_FILTER_POSITION}.pdf")
        fig.savefig(output_path, dpi=EXPORT_DPI, bbox_inches='tight')
        print(f"Saved to: {output_path}")
    elif SAVE_FORMAT == "svg":
        output_path = os.path.join(OUTPUT_DIR, f"comparison_2x2_grid_{TIME_FILTER_POSITION}.svg")
        fig.savefig(output_path, dpi=EXPORT_DPI, bbox_inches='tight')
        print(f"Saved to: {output_path}")

    plt.show()
    print("Done!")


if __name__ == "__main__":
    main()
