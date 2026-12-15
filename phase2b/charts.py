"""Render verification figures from published forecasts without fitting."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from phase2b.run import OUT

INK = "#142e47"
RED = "#b43e27"
TEAL = "#087771"


def render():
    scores = (
        pd.read_csv(OUT / "scores.csv").query("panel=='primary'").set_index("model")
    )
    bins = pd.read_csv(OUT / "bins.csv").query("panel=='primary'")
    paired = pd.read_csv(OUT / "paired.csv").query("reference=='C' and metric=='log'")
    episodes = pd.read_csv(OUT / "episodes.csv").query("panel=='primary'")
    frame = pd.read_csv(OUT / "forecasts.csv").query("panel=='primary'")
    plt.rcParams.update(
        {
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "xtick.color": INK,
            "ytick.color": INK,
            "font.size": 10,
            "axes.titleweight": "bold",
            "axes.titlecolor": INK,
        }
    )
    fig, axes = plt.subplots(2, 3, figsize=(11, 7))
    fig.text(
        0.07,
        0.938,
        "Forecast risk exceeded the observed loss rate",
        weight="bold",
        fontsize=19,
    )
    fig.text(
        0.07,
        0.89,
        "5% loss within 20 sessions   /   2012–2021   /   Each point pools at least 20 forecasts. Labels show counts.",
    )
    for ax, (name, label) in zip(
        axes.flat,
        zip(
            scores.index,
            [
                "A · Base rate",
                "B · Persistence",
                "V · Volatility",
                "C · Reference",
                "D · Augmented",
                "Blend · A and D",
            ],
            strict=True,
        ),
        strict=True,
    ):
        ax.set_title(label, loc="left", pad=5)
        ax.plot([0, 35], [0, 35], ls="--", color="#91a3b4")
        ax.axhline(scores.loc[name, "prevalence"] * 100, color="#d4b075", lw=1)
        for row in bins[bins.model == name].itertuples():
            x, y = 100 * row.mean_p, 100 * row.rate
            ax.scatter(
                x, y, s=26 + row.n * 0.3, c=RED if name == "D" else TEAL, zorder=3
            )
            ax.annotate(
                str(row.n),
                (x, y),
                xytext=(0, -16 if name == "D" and row.n == 116 else 10),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )
        ax.set(
            xticks=range(0, 36, 10),
            yticks=range(0, 36, 10),
            xlim=(-1, 36),
            ylim=(-1, 36),
        )
        ax.tick_params(length=0)
        ax.grid(alpha=0.12)
    fig.text(0.014, 0.47, "Observed frequency (%)", rotation=90, va="center")
    fig.text(0.5, 0.08, "Mean forecast probability (%)", ha="center")
    fig.text(
        0.07,
        0.027,
        "Dashed line = perfect calibration. Gold line = overall prevalence. Sparse bins limit interpretation.",
        fontsize=9,
    )
    fig.subplots_adjust(
        left=0.07, bottom=0.16, right=0.98, top=0.80, hspace=0.53, wspace=0.20
    )
    fig.savefig(OUT / "reliability.png", dpi=150)
    plt.close(fig)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.6))
    fig.text(
        0.065,
        0.91,
        "Adding trend and drawdown distance did not improve the point scores",
        weight="bold",
        fontsize=16,
    )
    fig.text(
        0.065,
        0.84,
        "Reference minus augmented log loss   /   Positive favors the augmented model   /   Intervals are paired 95% estimates.",
    )
    ax.set_title("Block length and execution delay", loc="left")
    for i, row in enumerate(
        paired[paired.panel.isin(["primary", "delay"])].itertuples()
    ):
        ax.plot([row.low, row.high], [2 - i] * 2, lw=3, c=TEAL)
        ax.scatter(row.gain, 2 - i, s=60, c=INK, zorder=3)
    ax.set_yticks([2, 1, 0], ["13 weeks", "26 weeks", "Extra delay"])
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlim(-0.033, 0.02)
    for axis in (ax, bx):
        axis.axvline(0, color=INK, ls="--", lw=1)
        axis.tick_params(length=0)
        axis.grid(axis="x", alpha=0.15)
    bx.set_title("Omit one adverse episode", loc="left")
    bx.scatter(episodes.remaining_gain, episodes.id, c=RED, s=38)
    bx.set_yticks([1, 4, 8, 12, 16])
    bx.set_ylabel("Episode in time order")
    bx.set_xlim(-0.018, 0.003)
    bx.set_xticks([-0.015, -0.01, -0.005, 0])
    fig.text(
        0.065,
        0.06,
        "Each deletion removes all forecasts overlapping the episode. The training history stays fixed.",
    )
    fig.subplots_adjust(left=0.11, right=0.97, bottom=0.18, top=0.70, wspace=0.29)
    fig.savefig(OUT / "uncertainty.png", dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 5))
    for name, color, label in [
        ("C", TEAL, "C · Reference"),
        ("D", RED, "D · Augmented"),
    ]:
        q = frame[name].clip(0.01, 0.99)
        group = (
            frame.groupby(q).y.agg(["sum", "size"]).sort_index(ascending=False).cumsum()
        )
        ax.step(
            group["sum"] / frame.y.sum(),
            group["sum"] / group["size"],
            where="pre",
            color=color,
            label=label,
        )
    ax.axhline(frame.y.mean(), ls="--", lw=1, color=INK, label="Prevalence")
    ax.legend(frameon=False)
    ax.set(xlabel="Recall", ylabel="Precision", xlim=(0, 1), ylim=(0, 1))
    ax.set_title("Precision at different levels of recall", loc="left")
    ax.grid(alpha=0.15)
    fig.tight_layout()
    fig.savefig(OUT / "precision.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    render()
