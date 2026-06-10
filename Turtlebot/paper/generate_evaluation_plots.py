#!/usr/bin/env python3
"""Generate IEEE-style evaluation plots from TensorBoard logs."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf


LOG_DIR = Path("/home/nathan/IsaacLab/logs/stage2")
OUTPUT_DIR = Path("/home/nathan/IsaacLab/Turtlebot/paper/results_plots")

TAG_MAP = {
    "reward": "Train/mean_reward",
    "success": "Episode_Termination/goal_reached",
    "collision": "Episode_Termination/collision",
    "progress": "Episode_Reward/distance_progress",
}

YLABELS = {
    "reward": "Mean episodic reward",
    "success": "Success rate (%)",
    "collision": "Collision rate (%)",
    "progress": "Distance progress (mm/step)",
}

TITLES = {
    "reward": "Average Episode Return",
    "success": "Success Rate",
    "collision": "Collision Rate",
    "progress": "Goal Distance Progress",
}

SCALES = {
    "reward": 1.0,
    "success": 100.0,
    "collision": 100.0,
    "progress": 1000.0,
}

COLORS = {
    "reward": "#1f77b4",
    "success": "#2a9d8f",
    "collision": "#d62728",
    "progress": "#7b2cbf",
}

PHASE_BREAKS = (10000, 22000)


def configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.size": 8,
            "axes.labelsize": 8,
            "axes.titlesize": 8,
            "legend.fontsize": 7,
            "xtick.labelsize": 7,
            "ytick.labelsize": 7,
            "lines.linewidth": 1.2,
            "axes.linewidth": 0.8,
            "grid.linewidth": 0.4,
            "grid.alpha": 0.25,
            "savefig.dpi": 300,
        }
    )


def moving_average(values: np.ndarray, window: int = 151) -> np.ndarray:
    if len(values) < 5:
        return values.copy()
    window = min(window, len(values) if len(values) % 2 == 1 else len(values) - 1)
    window = max(window, 5)
    pad = window // 2
    padded = np.pad(values, (pad, pad), mode="edge")
    kernel = np.ones(window, dtype=float) / window
    return np.convolve(padded, kernel, mode="valid")


def load_scalar(tag: str, scale: float) -> tuple[np.ndarray, np.ndarray]:
    by_step: dict[int, list[float]] = defaultdict(list)
    for event_file in sorted(LOG_DIR.glob("events.out.tfevents.*")):
        for event in tf.compat.v1.train.summary_iterator(str(event_file)):
            for value in event.summary.value:
                if value.tag == tag and value.HasField("simple_value"):
                    by_step[event.step].append(value.simple_value)

    steps = np.array(sorted(by_step), dtype=float)
    values = np.array([np.mean(by_step[int(step)]) for step in steps], dtype=float) * scale
    return steps, values


def plot_phase_background(ax: plt.Axes) -> None:
    ymin, ymax = ax.get_ylim()
    ax.axvspan(0, PHASE_BREAKS[0], color="#dbeafe", alpha=0.35, lw=0)
    ax.axvspan(PHASE_BREAKS[0], PHASE_BREAKS[1], color="#ffedd5", alpha=0.35, lw=0)
    ax.axvspan(PHASE_BREAKS[1], 32052, color="#dcfce7", alpha=0.35, lw=0)
    for x in PHASE_BREAKS:
        ax.axvline(x, color="0.35", linestyle="--", linewidth=0.8)
    ax.set_ylim(ymin, ymax)


def finalize_axis(ax: plt.Axes, ylabel: str, title: str) -> None:
    ax.set_xlim(0, 32052)
    ax.set_xlabel("Training iteration")
    ax.set_ylabel(ylabel)
    ax.set_title(title, pad=4)
    ax.grid(True)
    plot_phase_background(ax)


def save_single_metric(name: str, steps: np.ndarray, raw: np.ndarray, smooth: np.ndarray) -> None:
    fig, ax = plt.subplots(figsize=(3.5, 2.45))
    ax.plot(steps, raw, color=COLORS[name], alpha=0.18, linewidth=0.8)
    ax.plot(steps, smooth, color=COLORS[name], alpha=0.98, linewidth=1.35)
    finalize_axis(ax, YLABELS[name], TITLES[name])
    fig.tight_layout(pad=0.5)
    fig.savefig(OUTPUT_DIR / f"{name}.png", bbox_inches="tight")
    fig.savefig(OUTPUT_DIR / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def save_dashboard(series: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]]) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 5.0))
    layout = ["reward", "success", "collision", "progress"]
    for ax, name in zip(axes.flatten(), layout, strict=True):
        steps, raw, smooth = series[name]
        ax.plot(steps, raw, color=COLORS[name], alpha=0.16, linewidth=0.7)
        ax.plot(steps, smooth, color=COLORS[name], alpha=0.98, linewidth=1.2)
        finalize_axis(ax, YLABELS[name], TITLES[name])
    fig.tight_layout(pad=0.8)
    fig.savefig(OUTPUT_DIR / "evaluation_dashboard.png", bbox_inches="tight")
    fig.savefig(OUTPUT_DIR / "evaluation_dashboard.pdf", bbox_inches="tight")
    plt.close(fig)


def save_summary(metrics: dict[str, float]) -> None:
    summary_lines = [
        "Evaluation metrics estimated from the mean of the last 200 logged steps.",
        f"Success rate (%): {metrics['success']:.2f}",
        f"Collision rate (%): {metrics['collision']:.2f}",
        f"Average episode return: {metrics['reward']:.3f}",
        f"Goal distance progress (mm/step): {metrics['progress']:.3f}",
    ]
    (OUTPUT_DIR / "metrics_summary.txt").write_text("\n".join(summary_lines) + "\n")


def main() -> None:
    configure_style()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rename_map = {
        "reward": "episode_return",
        "success": "success_rate",
        "collision": "collision_rate",
        "progress": "goal_distance_progress",
    }

    series: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    summary: dict[str, float] = {}

    for name, tag in TAG_MAP.items():
        steps, raw = load_scalar(tag, SCALES[name])
        smooth = moving_average(raw)
        series[name] = (steps, raw, smooth)
        window = raw[-200:] if len(raw) >= 200 else raw
        summary[name] = float(np.mean(window))

        save_single_metric(name, steps, raw, smooth)
        png_src = OUTPUT_DIR / f"{name}.png"
        png_dst = OUTPUT_DIR / f"{rename_map[name]}.png"
        if png_src != png_dst:
            png_dst.write_bytes(png_src.read_bytes())
        pdf_src = OUTPUT_DIR / f"{name}.pdf"
        pdf_dst = OUTPUT_DIR / f"{rename_map[name]}.pdf"
        if pdf_src != pdf_dst:
            pdf_dst.write_bytes(pdf_src.read_bytes())

    save_dashboard(series)
    save_summary(summary)

    print("Generated IEEE-style plots from TensorBoard logs.")
    print(f"Success rate: {summary['success']:.2f}%")
    print(f"Collision rate: {summary['collision']:.2f}%")
    print(f"Average episode return: {summary['reward']:.3f}")
    print(f"Goal distance progress: {summary['progress']:.3f} mm/step")


if __name__ == "__main__":
    main()
