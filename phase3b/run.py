"""Execute the two frozen historical Phase 3B experiments once."""

import argparse
import json
import platform
import subprocess
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt

from artifact import CONTENT, load

from . import portfolio, predictive


PROTOCOL = "337aa69ae50a7a20be08300544f782bfa0e219f9"
PLANNING = "58d516ffe1ac00a29d83c15177913172a18621dc"
PLOT_STYLES = {
    "tilt": ("Monthly tilt", "#087f73", "-"),
    "monthly_50_50": ("Monthly 50/50", "#24364c", "--"),
    "exposure_match": ("Exposure match", "#8e4671", "-."),
    "c_buy_hold": ("C buy and hold", "#426ed0", ":"),
    "s_buy_hold": ("S buy and hold", "#b76b24", ":"),
}


def git(*command):
    return subprocess.check_output(["git", *command], text=True).strip()


def plot(curves, output):
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True, sharey=True, layout="constrained")
    for ax, (clock, curve) in zip(axes, curves.items(), strict=True):
        for name, (label, color, line) in PLOT_STYLES.items():
            ax.plot(curve.index, curve[name], label=label, color=color, linestyle=line)
        ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
        ax.set_title("Next posting close" if clock == "primary" else "One extra posting session", loc="left")
        ax.grid(axis="y", alpha=0.22)
    axes[0].legend(loc="upper left", ncols=2, fontsize=8)
    fig.suptitle("Phase 3B cumulative wealth  |  2008–21 TSP development history")
    fig.supylabel("Wealth on a rebased $10,000")
    fig.savefig(output, dpi=160)
    plt.close(fig)


def publish(nav, output, provenance):
    prediction = predictive.evaluate(nav)
    investment, curves = portfolio.evaluate(nav)
    both_pass = all(r["disposition"] == "pass" for r in (prediction, investment))
    results = {
        "provenance": provenance,
        "prediction": prediction,
        "portfolio": investment,
        "joint_development_screen": "pass" if both_pass else "does_not_pass",
    }
    (output / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    for clock, curve in curves.items():
        curve.to_csv(output / f"wealth_{clock}.csv", index_label="month_end")
    plot(curves, output / "wealth.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for the one-shot execution receipt")
    args = parser.parse_args()
    if git("status", "--porcelain"):
        raise ValueError("requires a clean committed checkout")
    git("merge-base", "--is-ancestor", PLANNING, "HEAD")
    if git("diff", "--name-only", PROTOCOL, "HEAD", "--", "phase3b/PROTOCOL.md"):
        raise ValueError("preregistered protocol changed")
    nav = load()
    if nav.index[-1].date().isoformat() != "2021-12-31":
        raise ValueError("unexpected development cutoff")
    provenance = {
        "protocol_commit": PROTOCOL,
        "planning_commit": PLANNING,
        "implementation_commit": git("rev-parse", "HEAD"),
        "development_sha256": CONTENT,
        "development_dates": [nav.index[0].date().isoformat(), nav.index[-1].date().isoformat()],
        "python": platform.python_version(),
        "platform": platform.platform(),
        "dependencies": {name: version(name) for name in ("numpy", "pandas", "scipy", "matplotlib")},
        "command": "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m phase3b.run <new-output-dir>",
    }
    args.output.mkdir()
    (args.output / "started.json").write_text(json.dumps(provenance, indent=2) + "\n")
    publish(nav, args.output, provenance)
    print("Phase 3B completed. Aggregate receipt written to", args.output)


if __name__ == "__main__":
    main()
