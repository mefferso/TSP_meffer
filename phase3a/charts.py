"""Aggregate diagnostics only. Read the sealed round without refitting."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter

from .data import OUT, PRIVATE


def render():
    f = pd.read_pickle(PRIVATE / "predictions.pkl").query(
        "setting=='core' and era=='confirmation' and h==20"
    )
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6))
    for ax, k, title in zip(
        axes,
        ["event", "positive", "dist"],
        ["5% downside risk", "Positive excess return", "Conditional excess return"],
        strict=True,
    ):
        a = f[f.kind == k]
        group = pd.qcut(a["full1" if k == "dist" else "full"], 5, labels=False)
        g = a.groupby(group)
        if k == "dist":
            for i, q in enumerate([0.1, 0.5, 0.9]):
                ax.plot(
                    g["full" + str(i)].mean(),
                    color="#176b86",
                    marker="o",
                    label="Forecast" if i == 0 else None,
                )
                ax.plot(
                    g.target.quantile(q),
                    color="#c15322",
                    ls="--",
                    marker=".",
                    label="Observed" if i == 0 else None,
                )
            ax.set_xticks(range(5), range(1, 6))
            ax.set_xlabel("Forecast median quintile")
            ax.set_ylabel("10th, 50th and 90th percentiles")
            ax.legend(
                frameon=False,
                fontsize=8,
                loc="lower center",
                ncol=2,
                bbox_to_anchor=(0.5, -0.38),
            )
        else:
            x = g.full.mean()
            y = g.target.mean()
            low = min(x.min(), y.min()) - 0.02
            high = max(x.max(), y.max()) + 0.02
            ax.plot([low, high], [low, high], ls="--", color="#81949e")
            ax.plot(x, y, "o-", color="#176b86")
            ax.set_xlabel("Mean forecast")
            ax.set_ylabel("Observed frequency")
            ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
        ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
        ax.set_title(title, loc="left", fontsize=12)
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(
        "French US market   /   1990–2002   /   20 sessions   /   622 weekly forecasts",
        x=0.06,
        ha="left",
        weight="bold",
        color="#163549",
    )
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.25, top=0.82, wspace=0.45)
    fig.savefig(OUT / "diagnostics.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    render()
