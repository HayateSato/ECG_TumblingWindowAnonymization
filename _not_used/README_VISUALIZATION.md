## Visualize Anonymization Results

This script creates publication-ready visualizations comparing original vs anonymized ECG data from the `results/` folder.

## Purpose

After running `apply_all_anonymization_combinations.py`, use this script to visualize the anonymization quality for all combinations.

## Features

- ✅ **Publication-ready**: Relative time axis, black original line, compact dimensions
- ✅ **A4 grid layout**: 3×2 subplots per page
- ✅ **Two comparison modes**: By K-value or by time window
- ✅ **Time filtering**: Show only N seconds from middle/start/end
- ✅ **Automatic discovery**: Finds all CSV files in results folder

## Input Files

### Original Data
```
C:\...\data\k3\k3_5s_original.csv
```

### Anonymized Results (from previous script)
```
results/
├── k2_5000ms_anonymized.csv
├── k2_10000ms_anonymized.csv
├── k2_15000ms_anonymized.csv
... (30 files total)
└── k20_30000ms_anonymized.csv
```

## Output

### Visualization PNGs
```
visualizations/
├── publication_comparison_5s_3s_middle.png
├── publication_comparison_10s_3s_middle.png
├── publication_comparison_15s_3s_middle.png
├── publication_comparison_20s_3s_middle.png
└── publication_comparison_30s_3s_middle.png
```

OR (if MODE = "by_time_window"):
```
visualizations/
├── publication_comparison_k2_3s_middle.png
├── publication_comparison_k3_3s_middle.png
├── publication_comparison_k5_3s_middle.png
├── publication_comparison_k10_3s_middle.png
├── publication_comparison_k15_3s_middle.png
└── publication_comparison_k20_3s_middle.png
```

## Usage

### Quick Start

```bash
cd "C:\Users\HayateSato\AndroidStudioProjects\Demonstrator\mcs-smart-data_c\.claude\my_prompts\anon_quality\oneData_comparison"

# Make sure you've run the anonymization script first
python apply_all_anonymization_combinations.py

# Then visualize the results
python visualize_anonymization_results.py
```

### Requirements

```bash
pip install pandas plotly kaleido
```

## Configuration

Edit lines 430-445 in the script:

```python
# ========================================================================
# USER CONFIGURATION
# ========================================================================

# Choose comparison mode
MODE = "by_k"  # or "by_time_window"

# Time filtering
TIME_FILTER_ENABLED = True
TIME_FILTER_DURATION_SECONDS = 3
TIME_FILTER_POSITION = "middle"  # "start", "middle", "end"

# Save PNG
SAVE_PNG = True
```

## Comparison Modes

### Mode 1: By K-value (`MODE = "by_k"`)

**Output**: One figure per time window, comparing all K-values

**Example** (5s time window):
```
┌──────────────────┬──────────────────┐
│ K=2              │ K=3              │
│ Red: Anon        │ Red: Anon        │
│ Black: Original  │ Black: Original  │
├──────────────────┼──────────────────┤
│ K=5              │ K=10             │
│ Red: Anon        │ Red: Anon        │
│ Black: Original  │ Black: Original  │
├──────────────────┼──────────────────┤
│ K=15             │ K=20             │
│ Red: Anon        │ Red: Anon        │
│ Black: Original  │ Black: Original  │
└──────────────────┴──────────────────┘

Filename: publication_comparison_5s_3s_middle.png
```

**Use case**: Compare how different K-values affect anonymization for the same time window

### Mode 2: By Time Window (`MODE = "by_time_window"`)

**Output**: One figure per K-value, comparing all time windows

**Example** (K=5):
```
┌──────────────────┬──────────────────┐
│ 5s               │ 10s              │
│ Blue: Anon       │ Blue: Anon       │
│ Black: Original  │ Black: Original  │
├──────────────────┼──────────────────┤
│ 15s              │ 20s              │
│ Blue: Anon       │ Blue: Anon       │
│ Black: Original  │ Black: Original  │
├──────────────────┼──────────────────┤
│ 30s              │ (empty)          │
│ Blue: Anon       │                  │
│ Black: Original  │                  │
└──────────────────┴──────────────────┘

Filename: publication_comparison_k5_3s_middle.png
```

**Use case**: Compare how different time windows affect anonymization for the same K-value

## Example Output

```
==============================================================================
Visualize Anonymization Results - Publication Version
==============================================================================

📥 Loading original data...
📥 Loading original data from: k3_5s_original.csv
✅ Loaded 2451 valid ECG samples (filtered 2027 invalid)

🔍 Discovering anonymized result files...

📁 Found results for 6 K-values:
  K=2: 5s, 10s, 15s, 20s, 30s
  K=3: 5s, 10s, 15s, 20s, 30s
  K=5: 5s, 10s, 15s, 20s, 30s
  K=10: 5s, 10s, 15s, 20s, 30s
  K=15: 5s, 10s, 15s, 20s, 30s
  K=20: 5s, 10s, 15s, 20s, 30s

==============================================================================
CONFIGURATION
==============================================================================
Comparison Mode: by_k
Time Filter: True
  Duration: 3 seconds
  Position: middle
Save PNG: True
Dimensions: 960x800
==============================================================================

📊 Creating comparison grid for time window: 5.0s (5000ms)
==============================================================================
  Loading K=2...
  Loading K=3...
  Loading K=5...
  Loading K=10...
  Loading K=15...
  Loading K=20...
💾 Saved to: visualizations/publication_comparison_5s_3s_middle.png
==============================================================================

(Repeats for 10s, 15s, 20s, 30s...)

✅ Visualization complete!
📁 Saved visualizations to: C:\...\visualizations
==============================================================================
```

## Visualization Details

### Relative Time Axis

X-axis shows time relative to the start:
- **Before**: `11:07:49.123, 11:07:50.456, 11:07:51.789`
- **After**: `0s, 1s, 2s, 3s`

Tick marks every 1 second (`dtick=1`)

### Colors

**By K-value mode**:
- Anonymized: Red (#e74c3c)
- Original: Black (#000000)

**By time window mode**:
- Anonymized: Blue (#3498db)
- Original: Black (#000000)

### Line Styles

- **Anonymized**: Solid line, width 1.5px
- **Original**: Dashed line, width 1.0px, opacity 0.7

### Subplot Titles

Include legend info for self-contained subplots:
- `K=2 (Red: Anonymized, Black: Original)`
- `10s (Blue: Anonymized, Black: Original)`

## Time Filtering Options

### Show Full Duration

```python
TIME_FILTER_ENABLED = False
```

Shows entire recording (e.g., ~60 seconds)

### Show 3 Seconds from Middle (Default)

```python
TIME_FILTER_ENABLED = True
TIME_FILTER_DURATION_SECONDS = 3
TIME_FILTER_POSITION = "middle"
```

Shows 3-second window from the center of data

### Show First 5 Seconds

```python
TIME_FILTER_ENABLED = True
TIME_FILTER_DURATION_SECONDS = 5
TIME_FILTER_POSITION = "start"
```

Shows first 5 seconds of recording

### Show Last 2 Seconds

```python
TIME_FILTER_ENABLED = True
TIME_FILTER_DURATION_SECONDS = 2
TIME_FILTER_POSITION = "end"
```

Shows last 2 seconds of recording

## Analysis Questions

Use this visualization to answer:

### 1. Quality vs K-value

**Question**: How does increasing K-value affect ECG waveform?

**How**: Use `MODE = "by_k"`, look at one time window figure
- **Low K (K=2)**: More detail preserved, closer to original
- **High K (K=20)**: More generalization, farther from original

### 2. Quality vs Time Window

**Question**: How does time window size affect anonymization?

**How**: Use `MODE = "by_time_window"`, look at one K-value figure
- **Small window (5s)**: Less data per buffer, more suppression
- **Large window (30s)**: More data per buffer, less suppression

### 3. Optimal Combination

**Question**: What's the best K-value and time window for my use case?

**How**: Compare multiple figures
- **Need privacy**: Higher K (e.g., K=10-20)
- **Need utility**: Lower K (e.g., K=2-5)
- **Balance**: Medium K (e.g., K=5) + Medium window (e.g., 15s)

## Troubleshooting

### Issue: No result files found

**Error**: `❌ No result files found. Have you run apply_all_anonymization_combinations.py?`

**Solution**: Run the anonymization script first:
```bash
python apply_all_anonymization_combinations.py
```

### Issue: Failed to load original data

**Cause**: Original CSV path is incorrect

**Solution**: Edit line 22:
```python
ORIGINAL_DATA_PATH = r"C:\path\to\your\k3_5s_original.csv"
```

### Issue: Plots are blank

**Cause**: Time filtering removed all data

**Solution**: Disable time filtering or increase duration:
```python
TIME_FILTER_ENABLED = False
# OR
TIME_FILTER_DURATION_SECONDS = 10  # Increase from 3 to 10
```

### Issue: PNG export fails

**Cause**: Missing kaleido package

**Solution**:
```bash
pip install kaleido
```

## Workflow Summary

```
Step 1: Anonymize
python apply_all_anonymization_combinations.py
  ↓
  Creates: results/*.csv (30 files)

Step 2: Visualize
python visualize_anonymization_results.py
  ↓
  Creates: visualizations/*.png (5-6 files)

Step 3: Analyze
  - Compare figures
  - Select optimal K-value and time window
  - Use for paper/presentation
```

## Advanced Usage

### Custom Color Scheme

Edit lines 194-195 (by K-value) or 358-359 (by time window):

```python
# Grayscale for B&W printing
anon_color = '#404040'  # Dark gray
original_color = '#000000'  # Black

# High contrast
anon_color = '#FF0000'  # Bright red
original_color = '#000000'  # Black
```

### Custom Subplot Grid

To show all combinations in one figure (not recommended for publication):

Edit lines 279-281:
```python
rows = 6  # Show 6 rows
cols = 5  # Show 5 cols
# Total: 30 subplots (all combinations)
```

**Warning**: This creates a very large figure (~5000px height)

### Export to Different Format

Change line 416 or 571:
```python
# SVG for vector graphics
fig.write_image(output_path, format='svg')

# PDF for LaTeX
fig.write_image(output_path, format='pdf')
```

## Relation to Other Scripts

1. **apply_all_anonymization_combinations.py**: Generates the CSV data
2. **visualize_anonymization_results.py** (this script): Visualizes the CSV data
3. **ecg_anonymization_comparison_publication.py**: Visualizes pre-existing folders (different data organization)

## Next Steps

After visualization:

1. **Select best combination**: Based on visual quality
2. **Calculate metrics**: MAE, RMSE, correlation
3. **Write paper**: Use publication PNGs in figures
4. **Present results**: Show grid comparisons

## Contact

For questions, refer to main project documentation.
