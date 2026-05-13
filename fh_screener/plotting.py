"""Simple optional plotting helpers."""

from __future__ import annotations

import pandas as pd


def plot_detection_rate(results: pd.DataFrame):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(results["year"], results["detection_rate"], marker="o")
    ax.set_xlabel("Year")
    ax.set_ylabel("FH detection rate")
    ax.set_ylim(0, 1)
    ax.grid(True, alpha=0.3)
    return fig
