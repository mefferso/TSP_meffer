"""Aggregate figures only. No NAVs or daily ledgers exported."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK = "#142c43"
TEAL = "#00796e"
RED = "#bb4b2c"


def render(ledger, performance, windows, out):
    with mpl.rc_context(
        {
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "xtick.color": INK,
            "ytick.color": INK,
            "font.size": 10,
        }
    ):
        a = ledger[ledger.decision != "skipped"].iloc[::-1]
        fig, ax = plt.subplots(figsize=(10, 7))
        ax.axvline(0, color=INK, lw=1)
        ax.axvline(0.5, color="#94661e", ls="--", lw=1, label="+0.50 pp hurdle")
        for i, row in enumerate(a.itertuples()):
            color = TEAL if row.family == "C" else RED
            ax.plot(
                [row.low * 100, row.high * 100], [i, i], color=color, alpha=0.65, lw=2
            )
            ax.scatter(row.edge * 100, i, c=color, s=32, zorder=3)
        ax.set_yticks(range(len(a)), a.name)
        ax.grid(axis="x", alpha=0.15)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("Annualized growth difference (percentage points)")
        fig.text(
            0.16,
            0.945,
            "Did the rules improve compounded growth?",
            fontsize=18,
            weight="bold",
        )
        fig.text(
            0.16,
            0.90,
            "2008–2021   /   Paired 95% block-bootstrap intervals   /   Dashed line marks +0.50 pp",
        )
        fig.text(0.16, 0.853, "Rotation vs 34/33/33", color=TEAL, weight="bold")
        fig.text(0.44, 0.853, "Timing and sizing vs C", color=RED, weight="bold")
        fig.subplots_adjust(left=0.16, right=0.96, bottom=0.11, top=0.825)
        fig.savefig(out / "intervals.png", dpi=150)
        plt.close(fig)

        names = [
            "winnerMix",
            "tiltMix",
            "vol21",
            "band",
            "grad",
            "gradDaily",
            "scale21",
            "scale63",
            "binary",
            "budget",
        ]
        data = (
            windows[windows.kind == "rolling"]
            .pivot(index="name", columns="end", values="edge")
            .loc[names]
            * 100
        )
        fig, ax = plt.subplots(figsize=(11, 6))
        bound = max(abs(data.to_numpy()).max(), 1)
        cmap = mpl.colors.LinearSegmentedColormap.from_list(
            "edge", [RED, "#f6f6ef", TEAL]
        )
        ax.imshow(data, cmap=cmap, vmin=-bound, vmax=bound, aspect="auto")
        for i, j in np.ndindex(data.shape):
            value = data.iloc[i, j]
            ax.text(
                j,
                i,
                f"{value:+.1f}",
                ha="center",
                va="center",
                color="white" if abs(value) > 0.65 * bound else INK,
            )
        ax.set_xticks(range(len(data.columns)), data.columns)
        ax.set_yticks(range(len(names)), names)
        ax.tick_params(length=0)
        ax.set_xlabel("Final year of each overlapping five-year window", labelpad=12)
        fig.text(
            0.15,
            0.925,
            "How persistent was the growth advantage?",
            fontsize=18,
            weight="bold",
        )
        fig.text(
            0.15,
            0.87,
            "Annualized difference in pp vs 34/33/33 for the first two rows and vs C for all others",
        )
        ax.axhline(1.5, lw=2, color="white")
        fig.subplots_adjust(left=0.15, right=0.97, bottom=0.13, top=0.82)
        fig.savefig(out / "rolling.png", dpi=150)
        plt.close(fig)
