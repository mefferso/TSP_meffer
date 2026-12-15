"""Private diagnostics. Do not publish without checking derived-output rights."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def render(out):
    bins = pd.read_csv(out / "bins.csv").query("setting=='primary'")
    ranking = pd.read_csv(out / "ranked.csv")
    fig, axes = plt.subplots(2, 2, figsize=(9, 8), layout="constrained")
    for ax in axes.flat:
        ax.set_visible(False)
    for ax, row in zip(axes.flat, ranking.itertuples(), strict=False):
        ax.set_visible(True)
        ax.plot([0, 1], [0, 1], "--", color="#999999")
        for model, c in [(row.reference, "#147468"), ("external", "#b84628")]:
            data = bins[(bins.family == row.family) & (bins.model == model)]
            ax.scatter(
                data["mean"],
                data.rate,
                s=data.n * 0.6 + 12,
                color=c,
                label=model,
                alpha=0.8,
            )
        ax.set(
            title=f"Family {row.family}",
            xlabel="Forecast probability",
            ylabel="Observed rate",
            xlim=(0, 1),
            ylim=(0, 1),
        )
        ax.legend()
    fig.suptitle("Matched calibration · minimum 20 issues per bin")
    fig.savefig(out / "calibration.png", dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    ax.axvline(0, color="#333333", ls="--")
    for i, row in enumerate(ranking.itertuples()):
        for k, offset, color in [(13, 0.10, "#147468"), (26, -0.10, "#b84628")]:
            ax.plot(
                [getattr(row, f"low{k}"), getattr(row, f"high{k}")],
                [i + offset] * 2,
                color=color,
                lw=2,
                label=f"{k} weeks" if i == 0 else None,
            )
            ax.scatter(row.gain, i + offset, color=color)
    ax.set_yticks(range(len(ranking)), ranking.family)
    ax.set(
        title="Paired 95% intervals · positive favors external information",
        xlabel="Reference minus challenger log loss",
    )
    ax.legend()
    fig.savefig(out / "uncertainty.png", dpi=150)
    plt.close(fig)
