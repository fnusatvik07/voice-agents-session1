"""Explanatory figures for notebook 1 (pitch vs sample rate). Run: uv run python scripts/make_nb1_diagrams.py"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import ConnectionPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "assets" / "diagrams"
TEAL, VIOLET, AMBER, SLATE, GREY = "#0F766E", "#6D28D9", "#B45309", "#0F172A", "#CBD5E1"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})

PITCH, RATE = 440, 16000


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


# ---------------------------------------------------------------- 11: the two numbers
def two_numbers():
    fig = plt.figure(figsize=(14, 6.2))
    fig.suptitle("Two different “per second” numbers", fontsize=20, fontweight="bold", x=0.03, ha="left", color=SLATE)

    # left: the sound
    ax = fig.add_axes([0.085, 0.25, 0.39, 0.48])
    t = np.linspace(0, 0.01, 4000)
    ax.plot(t * 1000, np.sin(2 * np.pi * PITCH * t), color=VIOLET, lw=3)
    period = 1000 / PITCH
    for k in range(4):
        ax.annotate("", xy=((k + 1) * period, 1.25), xytext=(k * period, 1.25),
                    arrowprops=dict(arrowstyle="<->", color=VIOLET, lw=1.5))
        ax.text((k + 0.5) * period, 1.38, f"wiggle {k+1}", ha="center", color=VIOLET, fontsize=10, fontweight="bold")
    ax.set_ylim(-1.3, 1.6); ax.set_yticks([-1, 0, 1], ["pulled", "rest", "pushed"])
    ax.set_xlabel("time (milliseconds)"); clean(ax)
    fig.text(0.04, 0.84, "① THE SOUND  ·  PITCH = 440", fontsize=15, fontweight="bold", color=VIOLET)
    fig.text(0.04, 0.795, "The AIR goes back and forth 440 times every second.\nThis is decided by the singer / the speaker. It's what makes a note high or low.",
             fontsize=10.5, color=SLATE, va="top")

    # right: the recording
    ax2 = fig.add_axes([0.585, 0.25, 0.39, 0.48])
    t1 = np.linspace(0, 1 / PITCH, 1000)
    ax2.plot(t1 * 1000, np.sin(2 * np.pi * PITCH * t1), color=GREY, lw=3, label="the real air (smooth)")
    ts = np.arange(0, 1 / PITCH, 1 / RATE)
    ax2.plot(ts * 1000, np.sin(2 * np.pi * PITCH * ts), "o", color=TEAL, markersize=6, label="each dot = one measurement")
    for i in [0, 9, 18, 27]:
        ax2.annotate(f"#{i+1}", (ts[i] * 1000, np.sin(2 * np.pi * PITCH * ts[i])), textcoords="offset points",
                     xytext=(6, 8), fontsize=9, color=TEAL, fontweight="bold")
    ax2.set_ylim(-1.3, 1.6); ax2.set_yticks([-1, 0, 1], ["pulled", "rest", "pushed"])
    ax2.set_xlabel("time (milliseconds), zoomed into ONE wiggle"); ax2.legend(loc="upper right", fontsize=9, frameon=False); clean(ax2)
    fig.text(0.55, 0.84, "② THE RECORDING  ·  SAMPLE RATE = 16,000", fontsize=15, fontweight="bold", color=TEAL)
    fig.text(0.55, 0.795, "The COMPUTER measures the air 16,000 times every second.\nThis is decided by the microphone settings. More measurements = more detail.",
             fontsize=10.5, color=SLATE, va="top")

    box = FancyBboxPatch((0.18, 0.015), 0.64, 0.075, boxstyle="round,pad=0.01", transform=fig.transFigure,
                         facecolor="#FEF3C7", edgecolor=AMBER, lw=1.5)
    fig.patches.append(box)
    fig.text(0.5, 0.052, f"16,000 measurements ÷ 440 wiggles  ≈  {RATE/PITCH:.0f} measurements (dots) for every wiggle",
             ha="center", va="center", fontsize=13, fontweight="bold", color=AMBER)
    fig.savefig(OUT / "11_pitch_vs_sample_rate.png", dpi=170, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- 12: zooming in
def zoom():
    fig, axes = plt.subplots(3, 1, figsize=(13, 7.4), gridspec_kw={"hspace": 0.95})
    fig.suptitle("Zooming into ONE second of a 440 beep", fontsize=18, fontweight="bold", x=0.03, ha="left", color=SLATE)
    rows = [
        (1.0, "1 whole second", "440 wiggles, too many to see one by one (it looks like a solid block)", False),
        (0.01, "the first 10 milliseconds", "now you can count them: about 4½ wiggles", False),
        (1 / PITCH, "ONE wiggle (2.3 milliseconds)", "the computer took 36 measurements (dots) during this one wiggle", True),
    ]
    for ax, (dur, title, note, dots) in zip(axes, rows):
        t = np.linspace(0, dur, 20000)
        ax.plot(t * 1000, np.sin(2 * np.pi * PITCH * t), color=VIOLET if not dots else GREY, lw=1 if dur == 1 else 2.5)
        if dots:
            ts = np.arange(0, dur, 1 / RATE)
            ax.plot(ts * 1000, np.sin(2 * np.pi * PITCH * ts), "o", color=TEAL, markersize=6)
        ax.set_title(f"{title}:  {note}", loc="left", fontsize=11.5, fontweight="bold", color=SLATE)
        ax.set_yticks([]); ax.set_xlabel("milliseconds"); ax.set_xlim(0, dur * 1000); clean(ax); ax.spines["left"].set_visible(False)
    for a, b, frac in [(axes[0], axes[1], 0.01), (axes[1], axes[2], (1 / PITCH) / 0.01)]:
        x1 = a.get_xlim()[1] * frac
        for xa, xb in [(0, b.get_xlim()[0]), (x1, b.get_xlim()[1])]:
            fig.add_artist(ConnectionPatch((xa, -1.1), (xb, 1.1), "data", "data", axesA=a, axesB=b, color=AMBER, lw=1.2, ls="--"))
        a.axvspan(0, x1, color="#FEF3C7", zorder=0)
    fig.savefig(OUT / "12_zoom_one_second.png", dpi=170, facecolor="white", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- 13: one measurement -> number -> bytes
def pipeline():
    fig = plt.figure(figsize=(14, 3.2)); ax = fig.add_axes([0.0, 0.0, 1.0, 0.86])
    ax.set_xlim(0, 14); ax.set_ylim(0, 3.2); ax.axis("off")
    steps = [
        ("1 · WHEN?", "measurement #2\nat 0.0625 ms", "time = 1 ÷ 16,000 s", "#E2E8F0", SLATE),
        ("2 · WHERE is the air?", "0.17\n(a little pushed)", "between -1 and +1", "#EDE9FE", VIOLET),
        ("3 · × VOLUME", "0.17 × 8,000\n= 1,375", "a whole number", "#CCFBF1", TEAL),
        ("4 · STORE IT", "1,375 → 2 bytes\n[95, 5]", "16 bits", "#FEF3C7", AMBER),
    ]
    for i, (head, big, small, fc, ec) in enumerate(steps):
        x = 0.2 + i * 3.5
        ax.add_patch(FancyBboxPatch((x, 0.35), 2.9, 2.3, boxstyle="round,pad=0.05", facecolor=fc, edgecolor=ec, lw=2))
        ax.text(x + 1.45, 2.3, head, ha="center", fontsize=12, fontweight="bold", color=ec)
        ax.text(x + 1.45, 1.45, big, ha="center", va="center", fontsize=14, fontweight="bold", color=SLATE)
        ax.text(x + 1.45, 0.6, small, ha="center", fontsize=10, color="#475569")
        if i < 3:
            ax.annotate("", xy=(x + 3.45, 1.5), xytext=(x + 2.95, 1.5), arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=2))
    fig.text(0.01, 0.95, "What happens for EVERY single measurement (16,000 times a second)", fontsize=14, fontweight="bold", color=SLATE)
    fig.savefig(OUT / "13_one_measurement.png", dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    two_numbers(); zoom(); pipeline()
    print("written to", OUT)
