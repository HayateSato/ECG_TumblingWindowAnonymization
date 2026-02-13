"""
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

"""

import pandas as pd
import time
from pathlib import Path
from datetime import datetime
from collections import Counter

class EcgHierarchy:
    """
    ECG Hierarchy loader and accessor.
    Loads the predefined hierarchy from CSV (8 levels: 7 intermediate + 1 root).
    """

    def __init__(self):
        self.hierarchy_map = {}  # {ecg_value: [level1, level2, ..., level7, root]}
        self.is_loaded = False

    def load_from_csv(self, csv_path):
        """Load hierarchy from CSV file."""
        print(f"📂 Loading ECG hierarchy from: {csv_path}")

        try:
            # Read CSV without header
            with open(csv_path, 'r') as f:
                lines = f.readlines()

            valid_lines = 0
            for line in lines:
                line = line.strip()
                if not line:
                    continue

                parts = [p.strip() for p in line.split(',')]
                if len(parts) < 9:  # Need: leaf + 7 levels + root
                    continue

                try:
                    # Parse leaf value (column 0)
                    leaf_value = int(parts[0])

                    # Store hierarchy path: [level1, level2, ..., level7, root]
                    hierarchy_path = parts[1:9]

                    self.hierarchy_map[leaf_value] = hierarchy_path
                    valid_lines += 1
                except ValueError:
                    continue

            self.is_loaded = True
            print(f"✅ Loaded ECG hierarchy: {valid_lines} values (-2500 to 2500)")

            if valid_lines < 5000:
                print(f"⚠️ Warning: Expected ~5001 values, got {valid_lines}")

        except Exception as e:
            print(f"❌ Failed to load ECG hierarchy: {e}")
            self.is_loaded = False

    def get_range_at_level(self, ecg_value, level):
        """
        Get the range value for a specific ECG value at a specific level.

        Args:
            ecg_value: Raw ECG value (-2500 to 2500)
            level: Hierarchy level (1=finest to 8=root *)

        Returns:
            Range string (e.g., "-2500;-2499") or "*" for root/suppression
        """
        if not self.is_loaded:
            return None

        if level < 1 or level > 8:
            return None

        hierarchy_path = self.hierarchy_map.get(ecg_value)
        if hierarchy_path is None:
            return None

        # Level 1 is at index 0, Level 2 at index 1, etc.
        return hierarchy_path[level - 1]


class LevelByLevelAnonymizer:
    """
    Level-by-level hierarchy-based anonymizer for ECG data.
    Implements the algorithm from myLogic.txt.
    """

    def __init__(self, hierarchy: EcgHierarchy):
        self.hierarchy = hierarchy

    def anonymize_buffer(self, buffer_data, k_value):
        """
        Anonymize a buffer of ECG values using level-by-level approach.

        Args:
            buffer_data: List of dicts with 'timestamp' and 'ecg' keys
            k_value: K-anonymity parameter

        Returns:
            List of anonymized records with 'timestamp', 'ecg_anonymized', 'range_value'
        """
        if not buffer_data:
            return []

        # Step 1: Sort by ECG value (small → large)
        sorted_data = sorted(buffer_data, key=lambda x: x['ecg'])

        # Calculate buffer mean for imputation (before anonymization)
        buffer_mean = sum(r['ecg'] for r in sorted_data) / len(sorted_data)

        # Temporal box to store satisfied records
        temporal_box = []
        remaining_records = sorted_data.copy()

        # Step 2: Try each level from 1 (finest) to 8 (root *)
        for level in range(1, 9):
            if not remaining_records:
                break

            # Step 3: Map each record to its range at current level
            for record in remaining_records:
                ecg_value = record['ecg']
                range_value = self.hierarchy.get_range_at_level(ecg_value, level)
                record['range_value'] = range_value if range_value else '*'

            # Step 4: Count identical range values
            range_counter = Counter(r['range_value'] for r in remaining_records)

            # Step 5-6: Move records satisfying k-anonymity to temporal box
            satisfied_records = []
            for record in remaining_records:
                if range_counter[record['range_value']] >= k_value:
                    temporal_box.append(record)
                    satisfied_records.append(record)

            # Step 7: Remove satisfied records from remaining
            for record in satisfied_records:
                remaining_records.remove(record)

            # If all records moved, done
            if not remaining_records:
                break

        # Step 8: Handle remaining records (< k) with suppression (*)
        if remaining_records:
            for record in remaining_records:
                record['range_value'] = '*'
                temporal_box.append(record)

        # Step 9: Sort temporal box by timestamp
        temporal_box.sort(key=lambda x: x['timestamp'])

        # Step 10: Apply mean imputation
        for record in temporal_box:
            range_value = record['range_value']

            if range_value == '*':
                # Suppression: use buffer mean
                record['ecg_anonymized'] = buffer_mean
            else:
                # Parse range and calculate mean
                record['ecg_anonymized'] = self._apply_mean_imputation(range_value, buffer_mean)

        return temporal_box

    def _apply_mean_imputation(self, range_value, buffer_mean):
        """
        Apply mean imputation to convert range to single value.

        Args:
            range_value: Range string like "-2500;-2499" or "*"
            buffer_mean: Mean value of the buffer (for * suppression)

        Returns:
            Imputed ECG value (float)
        """
        if range_value == '*':
            return buffer_mean

        # Parse range: "min;max"
        try:
            parts = range_value.split(';')
            if len(parts) == 2:
                min_val = int(parts[0])
                max_val = int(parts[1])
                return (min_val + max_val) / 2.0
            else:
                # Single value
                return int(parts[0])
        except:
            # Fallback
            return buffer_mean


def load_and_clean_data(csv_path):
    """
    Load original CSV and extract timestamp and ECG values.

    Returns:
        DataFrame with 'timestamp' and 'ecg' columns
    """
    print(f"\n📥 Loading original data from: {csv_path}")

    try:
        data = pd.read_csv(csv_path)

        # Extract only timestamp and ecg columns
        if 'timestamp' not in data.columns or 'ecg' not in data.columns:
            raise ValueError("CSV must contain 'timestamp' and 'ecg' columns")

        cleaned_data = data[['timestamp', 'ecg']].copy()

        # Filter out invalid ECG values (0 or out of range)
        original_count = len(cleaned_data)
        cleaned_data = cleaned_data[
            (cleaned_data['ecg'] != 0) &
            (cleaned_data['ecg'] >= -2500) &
            (cleaned_data['ecg'] <= 2500)
        ]

        filtered_count = len(cleaned_data)

        print(f"✅ Loaded {original_count} records")
        print(f"   Filtered to {filtered_count} valid ECG records")
        print(f"   Removed {original_count - filtered_count} invalid records")

        return cleaned_data

    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return None


def partition_by_time_window(data, time_window_ms):
    """
    Partition data into time windows.

    Args:
        data: DataFrame with 'timestamp' column (in milliseconds)
        time_window_ms: Time window size in milliseconds

    Returns:
        List of DataFrames, each representing a time window partition
    """
    if data.empty:
        return []

    # Sort by timestamp
    data = data.sort_values('timestamp')

    partitions = []
    current_window_start = data['timestamp'].iloc[0]
    current_window_data = []

    for _, row in data.iterrows():
        timestamp = row['timestamp']

        # Check if we need to start a new window
        if timestamp >= current_window_start + time_window_ms:
            # Save current window
            if current_window_data:
                partitions.append(pd.DataFrame(current_window_data))

            # Start new window
            current_window_start = timestamp
            current_window_data = [row.to_dict()]
        else:
            current_window_data.append(row.to_dict())

    # Add final window
    if current_window_data:
        partitions.append(pd.DataFrame(current_window_data))

    return partitions


def apply_anonymization(data, k_value, time_window_ms, hierarchy, anonymizer):
    """
    Apply anonymization with specific k-value and time window.

    Returns:
        DataFrame with anonymized data, timing info
    """
    print(f"\n  🔒 Applying k={k_value}, window={time_window_ms}ms...")

    start_time = time.time()

    # Step 1: Partition data by time window
    partitions = partition_by_time_window(data, time_window_ms)
    print(f"     Created {len(partitions)} time window partitions")

    # Step 2: Anonymize each partition
    all_anonymized = []

    for i, partition in enumerate(partitions):
        # Convert partition to list of dicts
        buffer_data = partition.to_dict('records')

        # Anonymize buffer
        anonymized_buffer = anonymizer.anonymize_buffer(buffer_data, k_value)

        all_anonymized.extend(anonymized_buffer)

    # Step 3: Create result DataFrame
    result_df = pd.DataFrame(all_anonymized)

    # Keep only necessary columns
    result_df = result_df[['timestamp', 'ecg_anonymized', 'range_value']]
    result_df.rename(columns={'ecg_anonymized': 'ecg'}, inplace=True)

    end_time = time.time()
    duration_ms = (end_time - start_time) * 1000

    print(f"     ✅ Anonymized {len(result_df)} records in {duration_ms:.2f}ms")
    print(f"     Records/ms: {len(result_df) / duration_ms:.2f}")

    return result_df, duration_ms, len(partitions)


def save_anonymized_data(data, k_value, time_window_ms, output_dir):
    """Save anonymized data to CSV."""
    output_path = Path(output_dir) / f"k{k_value}_{time_window_ms}ms_anonymized.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data.to_csv(output_path, index=False)
    return str(output_path)

