"""
Generate a publication-quality heatmap of Pearson r values
(anonymized vs original ECG) across K-anonymity values and time windows.

Computes Pearson r directly from the CSV files in Anonymized_ECG_csv/.

Output: PDF heatmap with a monochrome (colorblind-friendly) palette.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from scipy import stats
import os

# ---------- configuration ----------
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_CSV = os.path.join(DATA_DIR, "Original_dataset_for_ECG_Anon.csv")
INPUT_DIR = os.path.join(DATA_DIR, "All_combinations_output")
OUTPUT_DIR = INPUT_DIR  # save heatmap next to the data

K_VALUES = [2, 3, 5, 10, 15, 20, 30, 50, 100]
TIME_WINDOWS_S = [5, 10, 15, 20, 30, 40, 50]


# ---------- data loading ----------
def load_original():
    """Load the original ECG signal."""
    data = pd.read_csv(ORIGINAL_CSV, usecols=['timestamp', 'ecg'])
    data = data.dropna(subset=['ecg'])
    data = data[(data['ecg'] != 0) & (data['ecg'] >= -2500) & (data['ecg'] <= 2500)]
    return data


def load_anonymized(k_value, time_window_s):
    """Load an anonymized CSV file."""
    ms = time_window_s * 1000
    filename = f"k{k_value}_{ms}ms_anonymized.csv"
    path = os.path.join(INPUT_DIR, filename)
    data = pd.read_csv(path, usecols=['timestamp', 'ecg'])
    data = data[(data['ecg'] != 0) & (data['ecg'] >= -2500) & (data['ecg'] <= 2500)]
    return data


def compute_pearson_r(original, anonymized):
    """Compute Pearson's R between original and anonymized, aligned by timestamp."""
    merged = pd.merge(original[['timestamp', 'ecg']],
                      anonymized[['timestamp', 'ecg']],
                      on='timestamp', suffixes=('_orig', '_anon'))
    if len(merged) < 10:
        return np.nan
    r, _ = stats.pearsonr(merged['ecg_orig'], merged['ecg_anon'])
    return r


# ---------- compute all Pearson r values ----------
print("Loading original signal...")
original = load_original()
print(f"  {len(original)} samples")

results = []
for k in K_VALUES:
    for tw in TIME_WINDOWS_S:
        anon = load_anonymized(k, tw)
        r = compute_pearson_r(original, anon)
        results.append({'k_value': k, 'time_window_s': tw, 'pearson_r': r})
        print(f"  K={k:>2}, T={tw:>2}s -> Pearson r = {r:.4f}")

df = pd.DataFrame(results)

# Build pivot table
pivot = df.pivot_table(index="k_value", columns="time_window_s", values="pearson_r")
pivot = pivot.sort_index(ascending=True)
pivot.columns = [f"{int(c)}s" for c in pivot.columns]
pivot.index = [f"K={int(k)}" for k in pivot.index]


# ---------- plot ----------
mpl.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
})

fig, ax = plt.subplots(figsize=(7, 5))

cmap = plt.cm.Greys
vmin, vmax = 0.60, 1.00
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)

data = pivot.values[::-1]          # flip so largest K is on top
y_labels = pivot.index[::-1]

im = ax.imshow(data, cmap=cmap, norm=norm, aspect="auto")

# ---------- annotations ----------
for i in range(data.shape[0]):
    for j in range(data.shape[1]):
        val = data[i, j]
        color = "white" if val >= 0.85 else "black"
        ax.text(
            j, i, f"{val:.3f}",
            ha="center", va="center",
            fontsize=11, fontweight="bold",
            color=color,
        )

# ---------- axes ----------
ax.set_xticks(range(len(pivot.columns)))
ax.set_xticklabels(pivot.columns)
ax.set_yticks(range(len(y_labels)))
ax.set_yticklabels(y_labels)

ax.set_xlabel("T-Values: Size of Tumbling Window (in seconds)", fontsize=9, labelpad=8)
ax.set_ylabel("K-Values: Level of Privacy Guarantee", fontsize=9, labelpad=8)

# ---------- colour bar ----------
cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.set_label("Pearson correlation coefficients r", fontsize=9, labelpad=8)
cbar.ax.tick_params(labelsize=10)

# ---------- grid lines between cells ----------
for x in np.arange(-0.5, data.shape[1], 1):
    ax.axvline(x, color="white", linewidth=2)
for y in np.arange(-0.5, data.shape[0], 1):
    ax.axhline(y, color="white", linewidth=2)

plt.tight_layout()

# ---------- save ----------
out_path = os.path.join(OUTPUT_DIR, "pearson_r_heatmap.pdf")
fig.savefig(out_path, format="pdf", bbox_inches="tight", dpi=300)
print(f"Saved: {out_path}")
plt.close(fig)
