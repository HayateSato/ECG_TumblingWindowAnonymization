# Apply All Anonymization Combinations

This script applies **level-by-level hierarchy-based anonymization** with all combinations of K-values and time windows to a single original ECG dataset.

## Purpose

Compare the effect of anonymization with **different strength/levels** by applying all possible anonymization settings to the same original data.

## Algorithm

Based on `myLogic.txt` - Level-by-level hierarchy approach:

1. **Create buffer/bucket** of time window (5s, 10s, 15s, 20s, 30s)
2. **Sort records** by ECG value (small → large)
3. **Replace raw values** to range value of level N (N=1)
4. **Count identical** range values
5. **Compare count** with k-value
6. **Move satisfied records** to temporal box
7. **Check remaining** records
8. **Replace to level N+1** for remaining
9. **Repeat** until all moved (suppression * for remaining < k)
10. **Sort by timestamp**
11. **Apply mean imputation** (* → buffer mean)

## Combinations

**K-values**: `[2, 3, 5, 10, 15, 20]`
**Time windows**: `[5s, 10s, 15s, 20s, 30s]`

**Total combinations**: `6 × 5 = 30`

## Input

**Original dataset**: `C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\.claude\my_prompts\anon_quality\data\k3\k3_5s_original.csv`

**Hierarchy file**: `C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\lib\src\privacy\asset\smarko_hierarchy_ecg.csv`

## Output

### Anonymized CSV Files

**Location**: `./results/`

**Naming**: `k{value}_{time_window}ms_anonymized.csv`

**Examples**:
```
results/
├── k2_5000ms_anonymized.csv
├── k2_10000ms_anonymized.csv
├── k2_15000ms_anonymized.csv
├── ...
├── k20_30000ms_anonymized.csv
└── anonymization_summary.json
```

### Summary JSON

**File**: `results/anonymization_summary.json`

**Contents**:
```json
[
  {
    "k_value": 2,
    "time_window_ms": 5000,
    "time_window_s": 5.0,
    "num_partitions": 12,
    "total_records": 2451,
    "duration_ms": 245.67,
    "records_per_ms": 9.98,
    "output_file": "path/to/k2_5000ms_anonymized.csv"
  },
  ...
]
```

## Usage

### Quick Start

```bash
cd "C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\.claude\my_prompts\anon_quality\oneData_comparison"
python apply_all_anonymization_combinations.py
```

### Requirements

```bash
pip install pandas
```

### Expected Runtime

- **Per combination**: ~100-500ms (depending on data size)
- **Total (30 combinations)**: ~3-15 seconds

## Output Example

```
================================================================================
ECG Anonymization - All Combinations Application
================================================================================
📂 Loading ECG hierarchy from: .../smarko_hierarchy_ecg.csv
✅ Loaded ECG hierarchy: 5001 values (-2500 to 2500)

📥 Loading original data from: .../k3_5s_original.csv
✅ Loaded 4478 records
   Filtered to 2451 valid ECG records
   Removed 2027 invalid records

📊 Original data summary:
   Records: 2451
   Time range: 1730102869151 - 1730102943123
   ECG range: -200 - 150

🔄 Processing 6 K-values × 5 time windows = 30 combinations
================================================================================

📦 Combination: K=2, TimeWindow=5.0s (5000ms)

  🔒 Applying k=2, window=5000ms...
     Created 15 time window partitions
     ✅ Anonymized 2451 records in 245.67ms
     Records/ms: 9.98
     💾 Saved to: .../results/k2_5000ms_anonymized.csv

📦 Combination: K=2, TimeWindow=10.0s (10000ms)
...
(28 more combinations)
...

================================================================================
📊 SUMMARY - All Combinations Completed
================================================================================

K-Value    Window      Partitions   Records    Duration(ms)    Rec/ms
--------------------------------------------------------------------------------
2          5.0         15           2451       245.67          9.98
2          10.0        8            2451       198.23          12.36
2          15.0        5            2451       167.45          14.64
...
20         30.0        3            2451       523.89          4.68

💾 Summary saved to: .../results/anonymization_summary.json

📈 Statistics:
   Total combinations processed: 30
   Average duration: 287.45ms
   Min duration: 167.45ms (K=2, Window=15.0s)
   Max duration: 523.89ms (K=20, Window=30.0s)
   Average records/ms: 9.87

✅ All combinations processed successfully!
================================================================================
```

## Output Data Format

### Anonymized CSV Files

Each output CSV contains:

| Column | Description |
|--------|-------------|
| `timestamp` | Original timestamp (milliseconds) |
| `ecg` | Anonymized ECG value (after mean imputation) |
| `range_value` | The range/level used for anonymization (e.g., "-100;-99", "*") |

**Example**:
```csv
timestamp,ecg,range_value
1730102869151,-99.5,-100;-99
1730102869158,-50.0,-51;-49
1730102869165,25.0,*
...
```

## Analysis

After running the script, you can compare:

### 1. Effect of K-value (Same Time Window)

Compare files with same time window but different K-values:
```
k2_5000ms_anonymized.csv   (K=2, 5s window)
k5_5000ms_anonymized.csv   (K=5, 5s window)
k10_5000ms_anonymized.csv  (K=10, 5s window)
```

**What to observe**:
- Higher K → more suppression (*) → more data loss
- Lower K → more fine-grained ranges → better utility

### 2. Effect of Time Window (Same K-value)

Compare files with same K-value but different windows:
```
k5_5000ms_anonymized.csv   (K=5, 5s)
k5_10000ms_anonymized.csv  (K=5, 10s)
k5_15000ms_anonymized.csv  (K=5, 15s)
```

**What to observe**:
- Larger window → more records per buffer → easier to satisfy k-anonymity
- Smaller window → fewer records per buffer → more suppression

### 3. Performance vs Privacy Trade-off

From `anonymization_summary.json`:
- `duration_ms`: Processing time (efficiency)
- `k_value`: Privacy level (higher = more private)
- `num_partitions`: Number of time windows

## Customization

### Change Input Data

Edit line 32:
```python
ORIGINAL_DATA_PATH = r"path/to/your/data.csv"
```

### Change Combinations

Edit lines 38-39:
```python
K_VALUES = [2, 5, 10, 20]  # Fewer K-values
TIME_WINDOWS_MS = [5000, 10000]  # Only 2 windows
```

### Change Output Directory

Edit line 34:
```python
OUTPUT_DIR = r"C:\path\to\output"
```

## Verification

To verify the anonymization is correct:

### 1. Check Partition Count
Number of partitions should match:
```
num_partitions ≈ (total_duration_ms / time_window_ms)
```

### 2. Check Record Count
All output files should have same number of records as input (no data loss):
```python
import pandas as pd

original = pd.read_csv("k3_5s_original.csv")
anonymized = pd.read_csv("results/k2_5000ms_anonymized.csv")

print(f"Original: {len(original)} records")
print(f"Anonymized: {len(anonymized)} records")
# Should be close (after filtering invalid ECG values)
```

### 3. Check K-Anonymity
Within each time window, each range value should appear at least K times (except for * suppression):

```python
# Load anonymized data
data = pd.read_csv("results/k5_10000ms_anonymized.csv")

# Group by time window and check
window_size = 10000  # ms
data['window'] = data['timestamp'] // window_size

for window_id, window_data in data.groupby('window'):
    range_counts = window_data['range_value'].value_counts()

    # Check all non-* ranges have count >= 5
    for range_val, count in range_counts.items():
        if range_val != '*':
            assert count >= 5, f"K-anonymity violated: {range_val} has count {count}"
```

## Troubleshooting

### Issue: "Failed to load hierarchy"

**Cause**: Hierarchy CSV file not found

**Solution**: Verify the path in line 33:
```python
HIERARCHY_CSV_PATH = r"C:\...\smarko_hierarchy_ecg.csv"
```

### Issue: "Failed to load original data"

**Cause**: Original CSV file not found or invalid format

**Solution**:
1. Check path in line 32
2. Ensure CSV has `timestamp` and `ecg` columns

### Issue: Very slow processing

**Cause**: Large dataset or many combinations

**Solution**: Reduce combinations first to test:
```python
K_VALUES = [2, 5]  # Only 2 K-values
TIME_WINDOWS_MS = [10000]  # Only 1 window
```

### Issue: Output directory not created

**Cause**: Permission issue or invalid path

**Solution**: Create directory manually:
```bash
mkdir results
```

## Next Steps

After generating all combinations:

1. **Visualize**: Use the visualization scripts to compare anonymized vs original
2. **Analyze quality**: Calculate utility metrics (e.g., MAE, RMSE)
3. **Select best**: Choose optimal K-value and time window for your use case

## Related Scripts

- `ecg_anonymization_comparison.py` - Visualize existing anonymized data
- `ecg_anonymization_comparison_publication.py` - Publication-ready visualizations

## Technical Details

### Hierarchy Structure

The hierarchy CSV has 8 levels:
- **Level 1**: Finest (e.g., "-100;-99")
- **Level 2-7**: Progressively coarser
- **Level 8**: Root (*) for suppression

### Mean Imputation

Converts ranges to single values:
- Range `"-100;-99"` → Mean `(-100 + -99) / 2 = -99.5`
- Suppression `"*"` → Buffer mean (e.g., `25.3`)

### Time Complexity

- **Per buffer**: O(n log n) for sorting + O(n × L × k) for level checking
  - n = records in buffer
  - L = max levels (8)
  - k = k-anonymity parameter
- **Total**: O(P × n log n) where P = number of partitions

## Contact

For questions or issues, refer to the project documentation.
