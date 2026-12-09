"""Render the saved js2 schedules without running or modifying a simulation."""

import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

INK = "#152b40"
BLUE = "#1768a5"
ORANGE = "#b74916"


def point(path, expected_ids):
    header, *rows = path.read_text(encoding="utf-8").splitlines()
    label, cost = header.split()
    if label != "cost:":
        raise ValueError(f"Missing cost in {path}")
    delays = {}
    for row in rows:
        job, delay = row.split(",")
        if job in delays:
            raise ValueError(f"Duplicate job {job} in {path}")
        delays[job] = int(delay)
    if delays.keys() != expected_ids:
        raise ValueError(f"Workload mismatch in {path}")
    return int(cost), max(delays.values())


def render(output):
    jobs = Path("job_sets/js2.txt").read_text(encoding="utf-8").splitlines()
    ids = {line.split(",")[0] for line in jobs}
    if len(ids) != len(jobs):
        raise ValueError("Duplicate job ID in js2")

    def saved(config):
        return point(Path("result_data") / f"{config}_js2.txt", ids)

    fifo = saved("FIFO_c10")
    mpl.rcParams.update({
        "svg.hashsalt": "js2", "svg.fonttype": "none", "font.family": "DejaVu Sans",
        "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    })
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.25), sharey=True)
    fig.subplots_adjust(left=.08, right=.975, top=.71, bottom=.23, wspace=.10)
    fig.text(.035, .90, "Container cost and maximum queue delay", size=20, weight="bold")
    fig.text(.035, .83, f"Archived workload js2   /   {len(ids)} jobs   /   Lower values are better on both axes", size=11)

    for ax, prefix, title in zip(axes, ("KJD", "UJD"), ("Known job durations", "Unknown job durations")):
        ax.set_title(title, loc="left", fontsize=13, weight="bold", pad=10, color=INK)
        ax.set(xlim=(1050, 2450), ylim=(-1, 45), xticks=[1200, 1500, 1800, 2100, 2400],
               yticks=range(0, 41, 10), xlabel="Total active container time")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dce3e9")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=5)
        for number, marker, color in [(1, "o", BLUE), (2, "^", ORANGE)]:
            name = prefix + str(number)
            points = [saved(f"{name}_e0.{i}") for i in range(1, 10)]
            xs, ys = zip(*points)
            ax.scatter(xs, ys, marker=marker, color=color, s=65, edgecolors="white",
                       linewidths=.6, label=name)
        ax.scatter(*fifo, marker="D", color=INK, s=48, label="FIFO")
        ax.legend(loc="upper right", frameon=False, handletextpad=.25)
    axes[0].set_ylabel("Maximum queue delay (time units)", labelpad=9)
    fig.text(.035, .045, "KJD and UJD each use nine settings of ε from 0.1 to 0.9. Some points overlap. Both panels show the same FIFO run.", size=10)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, metadata={"Date": None})
    plt.close(fig)
    if output.suffix.lower() == ".svg":
        lines = output.read_text(encoding="utf-8").splitlines()
        output.write_text("".join(line.rstrip() + "\n" for line in lines), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runs/comparison.svg"))
    render(parser.parse_args().output)
