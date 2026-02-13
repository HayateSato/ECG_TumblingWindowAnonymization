"""
Apply All Anonymization Combinations to One Original Dataset

This script applies level-by-level hierarchy-based anonymization with all
combinations of K-values and time windows to a single original ECG dataset.

Algorithm (as per myLogic.txt):
1. Create buffer/bucket of time window (configurable: 5s, 10s, 15s, 20s, 30s)
2. Sort records by ECG value (small → large)
3. Replace raw values to range value of level N (N=1)
4. Count identical range values
5. Compare count with k-value
6. Move records satisfying k-anonymity to temporal box
7. Check if any records left
8. Replace left records to level N+1
9. Repeat until all moved (suppression * for remaining < k)
10. Sort temporal box by timestamp
11. Apply mean imputation (* → buffer mean)

Combinations:
- K-values: [2, 3, 5, 10, 15, 20]
- Time windows: [5s, 10s, 15s, 20s, 30s]
- Total: 30 combinations
"""

import pandas as pd
from pathlib import Path
import json


from Algorithm.tumbling_window_kanonymous_generalization import (
    EcgHierarchy,
    LevelByLevelAnonymizer,
    load_and_clean_data,
    apply_anonymization,
    save_anonymized_data,
)


# Configuration
ORIGINAL_DATA_PATH = r"C:\Users\hayat\Downloads\oneData_comparison\Anonymized_ECG_csv\Original_dataset_for_ECG_Anon.csv"
HIERARCHY_CSV_PATH = r"C:\Users\hayat\Downloads\oneData_comparison\Algorithm\smarko_hierarchy_ecg.csv"
OUTPUT_DIR = r"C:\Users\hayat\Downloads\oneData_comparison\Anonymized_ECG_csv\All_combinations_output"

# Anonymization combinations
K_VALUES = [2, 3, 5, 10, 15, 20, 30, 50, 100]
TIME_WINDOWS_MS = [5000, 10000, 15000, 20000, 30000, 40000, 50000]  # milliseconds



def main():
    """
    Main function to process all combinations.
    """
    print("=" * 80)
    print("ECG Anonymization - All Combinations Application")
    print("=" * 80)

    # Load hierarchy
    hierarchy = EcgHierarchy()
    hierarchy.load_from_csv(HIERARCHY_CSV_PATH)

    if not hierarchy.is_loaded:
        print("❌ Failed to load hierarchy. Exiting.")
        return

    # Create anonymizer
    anonymizer = LevelByLevelAnonymizer(hierarchy)

    # Load and clean original data
    original_data = load_and_clean_data(ORIGINAL_DATA_PATH)

    if original_data is None or original_data.empty:
        print("❌ Failed to load original data. Exiting.")
        return

    print(f"\n📊 Original data summary:")
    print(f"   Records: {len(original_data)}")
    print(f"   Time range: {original_data['timestamp'].min()} - {original_data['timestamp'].max()}")
    print(f"   ECG range: {original_data['ecg'].min()} - {original_data['ecg'].max()}")

    # Apply all combinations
    print(f"\n🔄 Processing {len(K_VALUES)} K-values × {len(TIME_WINDOWS_MS)} time windows = {len(K_VALUES) * len(TIME_WINDOWS_MS)} combinations")
    print("=" * 80)

    results_summary = []

    for k_value in K_VALUES:
        for time_window_ms in TIME_WINDOWS_MS:
            time_window_s = time_window_ms / 1000

            print(f"\n📦 Combination: K={k_value}, TimeWindow={time_window_s}s ({time_window_ms}ms)")

            # Apply anonymization
            anonymized_data, duration_ms, num_partitions = apply_anonymization(
                original_data.copy(),
                k_value,
                time_window_ms,
                hierarchy,
                anonymizer
            )

            # Save result
            output_path = save_anonymized_data(
                anonymized_data,
                k_value,
                time_window_ms,
                OUTPUT_DIR
            )

            # Record summary
            results_summary.append({
                'k_value': k_value,
                'time_window_ms': time_window_ms,
                'time_window_s': time_window_s,
                'num_partitions': num_partitions,
                'total_records': len(anonymized_data),
                'duration_ms': duration_ms,
                'records_per_ms': len(anonymized_data) / duration_ms if duration_ms > 0 else 0,
                'output_file': output_path
            })

            print(f"     💾 Saved to: {output_path}")

    # Save summary
    print("\n" + "=" * 80)
    print("📊 SUMMARY - All Combinations Completed")
    print("=" * 80)

    summary_df = pd.DataFrame(results_summary)

    # Display summary
    print(f"\n{'K-Value':<10} {'Window':<12} {'Partitions':<12} {'Records':<10} {'Duration(ms)':<15} {'Rec/ms':<10}")
    print("-" * 80)

    for _, row in summary_df.iterrows():
        print(f"{row['k_value']:<10} {row['time_window_s']:<12.1f} {row['num_partitions']:<12} {row['total_records']:<10} {row['duration_ms']:<15.2f} {row['records_per_ms']:<10.2f}")

    # Save summary to JSON
    summary_path = Path(OUTPUT_DIR) / "anonymization_summary.json"
    with open(summary_path, 'w') as f:
        json.dump(results_summary, f, indent=2)

    print(f"\n💾 Summary saved to: {summary_path}")

    # Statistics
    print(f"\n📈 Statistics:")
    print(f"   Total combinations processed: {len(results_summary)}")
    print(f"   Average duration: {summary_df['duration_ms'].mean():.2f}ms")
    print(f"   Min duration: {summary_df['duration_ms'].min():.2f}ms (K={summary_df.loc[summary_df['duration_ms'].idxmin(), 'k_value']}, Window={summary_df.loc[summary_df['duration_ms'].idxmin(), 'time_window_s']}s)")
    print(f"   Max duration: {summary_df['duration_ms'].max():.2f}ms (K={summary_df.loc[summary_df['duration_ms'].idxmax(), 'k_value']}, Window={summary_df.loc[summary_df['duration_ms'].idxmax(), 'time_window_s']}s)")
    print(f"   Average records/ms: {summary_df['records_per_ms'].mean():.2f}")

    print("\n✅ All combinations processed successfully!")
    print("=" * 80)


if __name__ == "__main__":
    main()
