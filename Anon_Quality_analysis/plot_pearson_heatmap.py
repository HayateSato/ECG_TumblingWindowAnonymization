"""
Generate a publication-quality heatmap of Pearson r values
(anonymized vs raw dataset) across K-anonymity values and time windows.

Output: SVG file with a monochrome (colorblind-friendly) palette.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

# ---------- data ----------
csv_path = "detailed_statistical_analysis.csv"
df = pd.read_csv(csv_path)

# Build pivot table: rows = K, columns = time window (seconds)
pivot = df.pivot_table(
    index="k_value",
    columns="time_window_s",
    values="pearson_r",
)

# Sort: K ascending (will be flipped on y-axis so largest K is on top)
pivot = pivot.sort_index(ascending=True)

# Column labels as integers
pivot.columns = [f"{int(c)}s" for c in pivot.columns]
# Row labels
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

# Monochrome sequential colormap – colorblind-friendly
cmap = plt.cm.Greys

# Normalise colour range to data
vmin, vmax = 0.60, 1.00
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)

data = pivot.values[::-1]          # flip so largest K is on top
y_labels = pivot.index[::-1]       # corresponding row labels

im = ax.imshow(data, cmap=cmap, norm=norm, aspect="auto")

# ---------- annotations ----------
for i in range(data.shape[0]):
    for j in range(data.shape[1]):
        val = data[i, j]
        # Use white text on dark cells, black on light cells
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
# ax.set_title(
#     "Pearson correlation coefficients between Original and Anonymized ECG signal",
#     fontsize=13, fontweight="bold", pad=12,
# )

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

# # ---------- save ----------
# out_path = "pearson_r_heatmap.png"
# fig.savefig(out_path, format="png", bbox_inches="tight", dpi=600)
out_path = "pearson_r_heatmap.pdf"
fig.savefig(out_path, format="pdf", bbox_inches="tight", dpi=300)
# out_path = "pearson_r_heatmap.svg"
# fig.savefig(out_path, format="svg", bbox_inches="tight", dpi=300)
print(f"Saved: {out_path}")
plt.close(fig)
