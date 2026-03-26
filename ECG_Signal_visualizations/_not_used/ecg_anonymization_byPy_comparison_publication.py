"""
ECG Anonymization Quality Visualization Tool - Publication Version

This script creates publication-ready visualizations optimized for academic papers.

PUBLICATION-SPECIFIC FEATURES:
- Relative time axis (0s, 1s, 2s, 3s) instead of absolute timestamps
- No legends - descriptions in subplot titles instead
- Compact dimensions (0.8x width, 0.5x height)
- Black dashed line for original data (better for print)
- Clean, minimal styling for publications

Inherited features:
- Time window filtering: Show only N seconds from the middle of the data
- A4 layout mode: Display subplots in 3x2 grid
- Configurable plot sizes
"""

import pandas as pd
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
import os
import math


# Configuration
DATA_DIR = r"C:\Users\hayat\OneDrive - MCS Data Labs GmbH\MCS-Datalabs - PrivacyUmbrella\4. Smarko inDevice Anonymization\anon_quality\data"
OUTPUT_DIR = r"C:\Users\hayat\Downloads\oneData_comparison\ECG_Siginal_visualizations"

# Comparison modes
MODE_COMPARE_K_VALUES = "k_values"
MODE_COMPARE_TIME_WINDOWS = "time_windows"

# Layout modes
LAYOUT_VERTICAL = "vertical"
LAYOUT_A4_GRID = "a4_grid"

# Plot configuration - PUBLICATION VERSION (0.8x width, 0.5x height)
SUBPLOT_HEIGHT_VERTICAL = 200  # 400 * 0.5 = 200
SUBPLOT_WIDTH_VERTICAL = 1120  # 1400 * 0.8 = 1120

A4_TOTAL_WIDTH = 960   # 1200 * 0.8 = 960
A4_TOTAL_HEIGHT = 800  # 1600 * 0.5 = 800

EXPORT_DPI = 300

# Time window filtering configuration
TIME_FILTER_ENABLED = False
TIME_FILTER_DURATION_SECONDS = 3
TIME_FILTER_POSITION = "middle"


def convert_to_relative_time(data):
    """
    Convert absolute timestamps to relative time in seconds from start.

    Args:
        data: DataFrame with 'timestamp' column (datetime objects)

    Returns:
        DataFrame with 'relative_time' column (float, seconds from start)
    """
    if data is None or len(data) == 0:
        return data

    # Calculate relative time from the first timestamp
    start_time = data['timestamp'].min()
    data['relative_time'] = (data['timestamp'] - start_time).dt.total_seconds()

    return data


def filter_time_window(data, duration_seconds, position="middle"):
    """
    Filter data to show only a specific time window.
    """
    if data is None or len(data) == 0:
        return data

    min_time = data['timestamp'].min()
    max_time = data['timestamp'].max()
    total_duration = (max_time - min_time).total_seconds()

    if total_duration <= duration_seconds:
        return data

    if position == "start":
        window_start = min_time
        window_end = min_time + timedelta(seconds=duration_seconds)
    elif position == "end":
        window_end = max_time
        window_start = max_time - timedelta(seconds=duration_seconds)
    else:  # middle
        middle_time = min_time + timedelta(seconds=total_duration / 2)
        window_start = middle_time - timedelta(seconds=duration_seconds / 2)
        window_end = middle_time + timedelta(seconds=duration_seconds / 2)

    filtered = data[(data['timestamp'] >= window_start) & (data['timestamp'] <= window_end)]

    print(f"  📊 Time filtered: {len(data)} → {len(filtered)} samples ({duration_seconds}s from {position})")

    return filtered


def load_and_preprocess_ecg_data(csv_path, apply_time_filter=False, filter_duration=3, filter_position="middle"):
    """
    Load CSV file and preprocess ECG data.
    Converts timestamps to relative time for publication.
    """
    try:
        data = pd.read_csv(csv_path)

        want = ['timestamp', 'ecg']
        cols = [c for c in data.columns if c in want]
        data = data.loc[:, cols].copy()

        data = data[(data['ecg'] != 0) & (data['ecg'] >= -2500) & (data['ecg'] <= 2500)]

        data["timestamp"] = data["timestamp"].apply(lambda x: datetime.fromtimestamp(x / 1000.0))

        print(f"✅ Loaded {len(data)} valid ECG samples from {Path(csv_path).name}")

        if apply_time_filter:
            data = filter_time_window(data, filter_duration, filter_position)

        # Convert to relative time for publication
        data = convert_to_relative_time(data)

        return data
    except Exception as e:
        print(f"❌ Error loading {csv_path}: {e}")
        return None


def discover_data_files():
    """
    Discover all CSV files in the data directory structure.
    """
    data_structure = {}
    data_path = Path(DATA_DIR)

    for k_folder in data_path.iterdir():
        if not k_folder.is_dir():
            continue

        k_value = k_folder.name
        data_structure[k_value] = {}

        for csv_file in k_folder.glob("*.csv"):
            filename = csv_file.name
            parts = filename.replace('.csv', '').split('_')

            if len(parts) >= 3:
                k_part = parts[0]
                time_part = parts[1]
                data_type = parts[2]

                if time_part not in data_structure[k_value]:
                    data_structure[k_value][time_part] = {}

                data_structure[k_value][time_part][data_type] = str(csv_file)

    return data_structure


def create_comparison_plot_k_values(data_structure, time_window, save_png=False,
                                    layout_mode=LAYOUT_VERTICAL,
                                    time_filter_enabled=False,
                                    time_filter_duration=3,
                                    time_filter_position="middle"):
    """
    Compare ECG data across different K-values - PUBLICATION VERSION.

    Changes for publication:
    - Relative time axis (0s, 1s, 2s...)
    - No legend (info in subplot titles)
    - Smaller dimensions (0.8x width, 0.5x height)
    - Black original line for print clarity
    """
    print(f"\n📊 Creating PUBLICATION subplot comparison for time window: {time_window}")
    print(f"   Layout: {layout_mode}, Time filter: {time_filter_enabled}")
    print("=" * 70)

    k_values = sorted(data_structure.keys(), key=lambda x: int(x.replace('k', '')))
    available_k_values = [k for k in k_values if time_window in data_structure[k]]

    if not available_k_values:
        print(f"⚠️  No K-values found for time window {time_window}")
        return

    n_subplots = len(available_k_values)

    # Determine layout
    if layout_mode == LAYOUT_A4_GRID:
        rows = 3
        cols = 2
        total_width = A4_TOTAL_WIDTH
        total_height = A4_TOTAL_HEIGHT
        vertical_spacing = 0.12
        horizontal_spacing = 0.12
    else:  # LAYOUT_VERTICAL
        rows = n_subplots
        cols = 1
        total_width = SUBPLOT_WIDTH_VERTICAL
        total_height = SUBPLOT_HEIGHT_VERTICAL * n_subplots
        vertical_spacing = 0.08
        horizontal_spacing = 0.1

    # Create subplot titles with legend info embedded
    subplot_titles = [
        f'K={k.replace("k", "")} (Red: Anonymized, Black: Original)'
        for k in available_k_values[:rows*cols]
    ]

    fig = make_subplots(
        rows=rows,
        cols=cols,
        subplot_titles=subplot_titles,
        vertical_spacing=vertical_spacing,
        horizontal_spacing=horizontal_spacing,
        shared_xaxes=False
    )

    # Colors for publication
    anon_color = '#e74c3c'  # Red
    original_color = '#000000'  # Black for print clarity

    for idx, k_value in enumerate(available_k_values[:rows*cols]):
        if layout_mode == LAYOUT_A4_GRID:
            row_num = (idx // cols) + 1
            col_num = (idx % cols) + 1
        else:
            row_num = idx + 1
            col_num = 1

        files = data_structure[k_value][time_window]

        # Load and plot anonymized data
        if 'anon' in files:
            anon_data = load_and_preprocess_ecg_data(
                files['anon'],
                apply_time_filter=time_filter_enabled,
                filter_duration=time_filter_duration,
                filter_position=time_filter_position
            )
            if anon_data is not None:
                fig.add_trace(go.Scatter(
                    x=anon_data["relative_time"],  # Use relative time
                    y=anon_data["ecg"],
                    mode='lines',
                    name='Anonymized',
                    line=dict(color=anon_color, width=1.5 if layout_mode == LAYOUT_A4_GRID else 2),
                    showlegend=False  # No legend for publication
                ), row=row_num, col=col_num)

        # Load and plot original data
        if 'original' in files:
            original_data = load_and_preprocess_ecg_data(
                files['original'],
                apply_time_filter=time_filter_enabled,
                filter_duration=time_filter_duration,
                filter_position=time_filter_position
            )
            if original_data is not None:
                fig.add_trace(go.Scatter(
                    x=original_data["relative_time"],  # Use relative time
                    y=original_data["ecg"],
                    mode='lines',
                    name='Original',
                    line=dict(color=original_color, dash='dash', width=1 if layout_mode == LAYOUT_A4_GRID else 1.5),
                    opacity=0.7,  # Keep same opacity
                    showlegend=False  # No legend for publication
                ), row=row_num, col=col_num)

    # Update layout
    title_suffix = f" ({time_filter_duration}s {time_filter_position})" if time_filter_enabled else ""
    fig.update_layout(
        title_text=f'ECG Anonymization Comparison - Time Window: {time_window}{title_suffix}',
        width=total_width,
        height=total_height,
        hovermode='closest',
        template='plotly_white',
        showlegend=False,  # No legend
        font=dict(size=9 if layout_mode == LAYOUT_A4_GRID else 11)
    )

    # Update all x-axes and y-axes
    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            fig.update_xaxes(
                title_text="Time (s)",
                row=i, col=j,
                title_font=dict(size=8 if layout_mode == LAYOUT_A4_GRID else 10),
                showticklabels=True,
                dtick=1  # Show tick every 1 second
            )
            fig.update_yaxes(
                title_text="ECG",
                row=i, col=j,
                title_font=dict(size=8 if layout_mode == LAYOUT_A4_GRID else 10)
            )

    # Show interactive plot
    fig.show()

    # Save as PNG if requested
    if save_png:
        layout_suffix = "_a4grid" if layout_mode == LAYOUT_A4_GRID else ""
        time_suffix = f"_{time_filter_duration}s_{time_filter_position}" if time_filter_enabled else ""
        output_filename = f"publication_k_values_{time_window}{layout_suffix}{time_suffix}.png"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        fig.write_image(output_path, width=total_width, height=total_height, scale=2)
        print(f"💾 Saved publication plot to: {output_path}")

    print("=" * 70)


def create_comparison_plot_time_windows(data_structure, k_value, save_png=False,
                                       layout_mode=LAYOUT_VERTICAL,
                                       time_filter_enabled=False,
                                       time_filter_duration=3,
                                       time_filter_position="middle"):
    """
    Compare ECG data across different time windows - PUBLICATION VERSION.
    """
    print(f"\n📊 Creating PUBLICATION subplot comparison for K-value: {k_value}")
    print(f"   Layout: {layout_mode}, Time filter: {time_filter_enabled}")
    print("=" * 70)

    if k_value not in data_structure:
        print(f"❌ K-value {k_value} not found in data")
        return

    time_windows = sorted(data_structure[k_value].keys(),
                         key=lambda x: int(x.replace('s', '')))

    n_subplots = len(time_windows)

    # Determine layout
    if layout_mode == LAYOUT_A4_GRID:
        rows = 3
        cols = 2
        total_width = A4_TOTAL_WIDTH
        total_height = A4_TOTAL_HEIGHT
        vertical_spacing = 0.12
        horizontal_spacing = 0.12
    else:  # LAYOUT_VERTICAL
        rows = n_subplots
        cols = 1
        total_width = SUBPLOT_WIDTH_VERTICAL
        total_height = SUBPLOT_HEIGHT_VERTICAL * n_subplots
        vertical_spacing = 0.08
        horizontal_spacing = 0.1

    # Create subplot titles with legend info embedded
    subplot_titles = [
        f'{tw} (Blue: Anonymized, Black: Original)'
        for tw in time_windows[:rows*cols]
    ]

    fig = make_subplots(
        rows=rows,
        cols=cols,
        subplot_titles=subplot_titles,
        vertical_spacing=vertical_spacing,
        horizontal_spacing=horizontal_spacing,
        shared_xaxes=False
    )

    # Colors for publication
    anon_color = '#3498db'  # Blue
    original_color = '#000000'  # Black

    for idx, time_window in enumerate(time_windows[:rows*cols]):
        if layout_mode == LAYOUT_A4_GRID:
            row_num = (idx // cols) + 1
            col_num = (idx % cols) + 1
        else:
            row_num = idx + 1
            col_num = 1

        files = data_structure[k_value][time_window]

        # Load and plot anonymized data
        if 'anon' in files:
            anon_data = load_and_preprocess_ecg_data(
                files['anon'],
                apply_time_filter=time_filter_enabled,
                filter_duration=time_filter_duration,
                filter_position=time_filter_position
            )
            if anon_data is not None:
                fig.add_trace(go.Scatter(
                    x=anon_data["relative_time"],  # Use relative time
                    y=anon_data["ecg"],
                    mode='lines',
                    name='Anonymized',
                    line=dict(color=anon_color, width=1.5 if layout_mode == LAYOUT_A4_GRID else 2),
                    showlegend=False  # No legend
                ), row=row_num, col=col_num)

        # Load and plot original data
        if 'original' in files:
            original_data = load_and_preprocess_ecg_data(
                files['original'],
                apply_time_filter=time_filter_enabled,
                filter_duration=time_filter_duration,
                filter_position=time_filter_position
            )
            if original_data is not None:
                fig.add_trace(go.Scatter(
                    x=original_data["relative_time"],  # Use relative time
                    y=original_data["ecg"],
                    mode='lines',
                    name='Original',
                    line=dict(color=original_color, dash='dash', width=1 if layout_mode == LAYOUT_A4_GRID else 1.5),
                    opacity=0.7,
                    showlegend=False  # No legend
                ), row=row_num, col=col_num)

    # Update layout
    title_suffix = f" ({time_filter_duration}s {time_filter_position})" if time_filter_enabled else ""
    fig.update_layout(
        title_text=f'ECG Anonymization Comparison - K-value: {k_value.upper()}{title_suffix}',
        width=total_width,
        height=total_height,
        hovermode='closest',
        template='plotly_white',
        showlegend=False,
        font=dict(size=9 if layout_mode == LAYOUT_A4_GRID else 11)
    )

    # Update all x-axes and y-axes
    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            fig.update_xaxes(
                title_text="Time (s)",
                row=i, col=j,
                title_font=dict(size=8 if layout_mode == LAYOUT_A4_GRID else 10),
                showticklabels=True,
                dtick=1  # Show tick every 1 second
            )
            fig.update_yaxes(
                title_text="ECG",
                row=i, col=j,
                title_font=dict(size=8 if layout_mode == LAYOUT_A4_GRID else 10)
            )

    # Show interactive plot
    fig.show()

    # Save as PNG if requested
    if save_png:
        layout_suffix = "_a4grid" if layout_mode == LAYOUT_A4_GRID else ""
        time_suffix = f"_{time_filter_duration}s_{time_filter_position}" if time_filter_enabled else ""
        output_filename = f"publication_time_windows_{k_value}{layout_suffix}{time_suffix}.png"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        fig.write_image(output_path, width=total_width, height=total_height, scale=2)
        print(f"💾 Saved publication plot to: {output_path}")

    print("=" * 70)


def main():
    """
    Main function - PUBLICATION VERSION
    """
    print("=" * 70)
    print("ECG Anonymization Visualization - PUBLICATION VERSION")
    print("Optimized for academic papers and journals")
    print("=" * 70)

    # Discover data files
    print("\n🔍 Discovering data files...")
    data_structure = discover_data_files()

    print(f"\n📁 Found data for K-values: {', '.join(sorted(data_structure.keys()))}")
    for k_value in sorted(data_structure.keys()):
        time_windows = sorted(data_structure[k_value].keys())
        print(f"  {k_value}: {', '.join(time_windows)}")

    # ========================================================================
    # USER CONFIGURATION - MODIFY THESE SETTINGS
    # ========================================================================
    print("\n" + "=" * 70)
    print("PUBLICATION CONFIGURATION")
    print("=" * 70)

    # Choose comparison mode
    COMPARISON_MODE = MODE_COMPARE_K_VALUES  # or MODE_COMPARE_TIME_WINDOWS

    # Choose layout mode
    LAYOUT_MODE = LAYOUT_A4_GRID  # or LAYOUT_VERTICAL

    # Time filtering configuration
    TIME_FILTER_ENABLED = True
    TIME_FILTER_DURATION_SECONDS = 3
    TIME_FILTER_POSITION = "middle"

    # Always save PNG for publication
    SAVE_PNG = True

    print(f"Comparison Mode: {COMPARISON_MODE}")
    print(f"Layout Mode: {LAYOUT_MODE}")
    print(f"Time Filter: {TIME_FILTER_ENABLED}")
    if TIME_FILTER_ENABLED:
        print(f"  Duration: {TIME_FILTER_DURATION_SECONDS} seconds")
        print(f"  Position: {TIME_FILTER_POSITION}")
    print(f"Save PNG: {SAVE_PNG}")
    print(f"Dimensions: {A4_TOTAL_WIDTH if LAYOUT_MODE == LAYOUT_A4_GRID else SUBPLOT_WIDTH_VERTICAL}x{A4_TOTAL_HEIGHT if LAYOUT_MODE == LAYOUT_A4_GRID else 'auto'}")
    print("=" * 70)

    # Generate plots based on mode
    if COMPARISON_MODE == MODE_COMPARE_K_VALUES:
        all_time_windows = set()
        for k_value in data_structure.values():
            all_time_windows.update(k_value.keys())

        for time_window in sorted(all_time_windows, key=lambda x: int(x.replace('s', ''))):
            create_comparison_plot_k_values(
                data_structure,
                time_window,
                save_png=SAVE_PNG,
                layout_mode=LAYOUT_MODE,
                time_filter_enabled=TIME_FILTER_ENABLED,
                time_filter_duration=TIME_FILTER_DURATION_SECONDS,
                time_filter_position=TIME_FILTER_POSITION
            )

    elif COMPARISON_MODE == MODE_COMPARE_TIME_WINDOWS:
        for k_value in sorted(data_structure.keys()):
            create_comparison_plot_time_windows(
                data_structure,
                k_value,
                save_png=SAVE_PNG,
                layout_mode=LAYOUT_MODE,
                time_filter_enabled=TIME_FILTER_ENABLED,
                time_filter_duration=TIME_FILTER_DURATION_SECONDS,
                time_filter_position=TIME_FILTER_POSITION
            )

    print("\n✅ PUBLICATION visualization complete!")
    print("📄 Images optimized for academic papers")
    print("=" * 70)


if __name__ == "__main__":
    main()
