"""v03 - Pitch vs sample rate: two different 'per second' numbers, side by side."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,F403
import numpy as np

NAME = "v03_pitch_vs_sample_rate"
DUR = 30.0

PW = 7.45                     # panel width
LP, RP = 0.3, 8.25            # panel left edges
PY0, PY1 = 0.25, 6.5          # panel bottom/top
YC, YA = 3.55, 1.0            # plot centre line / amplitude
LEFT_ACTIVE = (0.0, 13.0)
RIGHT_START = 13.0
BOTH = 23.0                   # from here both panels are fully visible

# pitch schedule (left): (time, Hz)
PITCH_KEYS = [(0.0, 440), (3.5, 440), (4.3, 220), (6.6, 220), (7.4, 440), (9.6, 440), (10.4, 880),
              (12.6, 880), (13.4, 440)]
# sample-rate schedule (right): (start time, rate)
RATES = [(0.0, 16000), (16.0, 4000), (19.5, 2000), (25.5, 16000)]


def pitch_at(t):
    for (t0, f0), (t1, f1) in zip(PITCH_KEYS, PITCH_KEYS[1:]):
        if t < t1:
            return lerp(f0, f1, prog(t, t0, t1))
    return PITCH_KEYS[-1][1]


def panel(ax, x0, head, color, bg, alpha):
    box(ax, x0, PY0, PW, PY1 - PY0, "", fc=CARD, ec=color, lw=2.0, alpha=alpha)
    box(ax, x0, PY1 - 0.62, PW, 0.62, "", fc=bg, ec=color, lw=2.0, alpha=alpha, r=0.18)
    ax.text(x0 + PW / 2, PY1 - 0.31, head, ha="center", va="center", fontsize=17, fontweight="bold",
            color=color, alpha=alpha)


def time_axis(ax, x0, x1, ms, alpha):
    ax.plot([x0, x1], [YC, YC], color=GRID, lw=1.3, alpha=alpha)
    yb = YC - YA - 0.45
    ax.plot([x0, x1], [yb, yb], color=MUTED, lw=1.2, alpha=alpha)
    for i in range(ms + 1):
        xx = lerp(x0, x1, i / ms)
        ax.plot([xx, xx], [yb, yb - 0.1], color=MUTED, lw=1.2, alpha=alpha)
    ax.text(x0, yb - 0.32, "0", ha="center", va="center", fontsize=13, color=MUTED, alpha=alpha)
    ax.text(x1, yb - 0.32, f"{ms} ms", ha="center", va="center", fontsize=13, color=MUTED, alpha=alpha)
    ax.text((x0 + x1) / 2, yb - 0.32, "time", ha="center", va="center", fontsize=13, color=MUTED, alpha=alpha)


def draw(fig, t):
    ax = stage(fig, "Pitch vs sample rate")
    a0 = fade(t, 0, 0.5)
    left_a = a0 * (1.0 if t < RIGHT_START else lerp(1.0, 0.35, prog(t, RIGHT_START, RIGHT_START + 0.6)))
    left_a = max(left_a, a0 * prog(t, BOTH, BOTH + 0.8)) if t >= BOTH else left_a
    right_a = a0 * (0.35 if t < RIGHT_START else lerp(0.35, 1.0, prog(t, RIGHT_START, RIGHT_START + 0.6)))

    # ================= LEFT: PITCH =========================================================
    panel(ax, LP, "PITCH  =  the sound", TEAL, TEAL_BG, left_a)
    x0, x1, ms = LP + 0.55, LP + PW - 0.55, 5
    time_axis(ax, x0, x1, ms, left_a)
    f = pitch_at(t)
    tt = np.linspace(0, ms / 1000, 600)
    ax.plot(lerp(x0, x1, tt / tt[-1]), YC + YA * np.sin(2 * np.pi * f * tt), color=TEAL, lw=2.6, alpha=0.6 * left_a)
    ts = np.arange(0, ms / 1000 + 1e-9, 1 / 16000)          # 16,000 measurements per second -> fixed spacing
    ax.scatter(lerp(x0, x1, ts / (ms / 1000)), YC + YA * np.sin(2 * np.pi * f * ts), s=15, color=INK,
               alpha=left_a, lw=0, zorder=4)
    ax.text(LP + PW / 2, 5.35, f"PITCH: {int(round(f / 10) * 10)} wiggles / second", ha="center", va="center",
            fontsize=20, fontweight="bold", color=INK, alpha=left_a)
    ax.text(LP + PW / 2, 1.2, "measurements per second: 16,000 (unchanged)", ha="center", va="center",
            fontsize=13, color=MUTED, alpha=left_a)
    # high / low hint
    if 3.5 < t < 13.4:
        hint = "low sound" if f < 330 else ("high sound" if f > 660 else "middle")
        ha_ = fade(t, 4.0) * (1 - prog(t, 12.8, 13.4))
        ax.text(LP + PW / 2, 4.85, hint, ha="center", va="center", fontsize=15, color=TEAL, fontweight="bold",
                alpha=ha_ * left_a)

    # ================= RIGHT: SAMPLE RATE ==================================================
    panel(ax, RP, "SAMPLE RATE  =  the recording", AMBER, AMBER_BG, right_a)
    x0, x1, ms = RP + 0.55, RP + PW - 0.55, 4
    time_axis(ax, x0, x1, ms, right_a)
    tt = np.linspace(0, ms / 1000, 600)
    ax.plot(lerp(x0, x1, tt / tt[-1]), YC + YA * np.sin(2 * np.pi * 440 * tt), color=GRID, lw=7,
            alpha=right_a, solid_capstyle="round", zorder=2)
    # current / previous rate (cross-fade between them)
    cur_i = 0
    for i, (st, _) in enumerate(RATES):
        if t >= st:
            cur_i = i
    xf = prog(t, RATES[cur_i][0], RATES[cur_i][0] + 0.6) if cur_i > 0 else 1.0
    show = [(RATES[cur_i][1], xf)]
    if cur_i > 0 and xf < 1:
        show.append((RATES[cur_i - 1][1], 1 - xf))
    for rate, w in show:
        ts = np.arange(0, ms / 1000 + 1e-9, 1 / rate)
        xs = lerp(x0, x1, ts / (ms / 1000))
        ys = YC + YA * np.sin(2 * np.pi * 440 * ts)
        ax.plot(xs, ys, color=AMBER, lw=2.2, alpha=right_a * w, zorder=3)
        ax.scatter(xs, ys, s=16 if rate >= 16000 else 55, color=AMBER, alpha=right_a * w, lw=0, zorder=4)
    rate_now = RATES[cur_i][1]
    ax.text(RP + PW / 2, 5.35, f"SAMPLE RATE: {rate_now:,} / second", ha="center", va="center",
            fontsize=20, fontweight="bold", color=INK, alpha=right_a)
    ax.text(RP + PW / 2, 1.2, "pitch: 440 wiggles / second (unchanged)", ha="center", va="center",
            fontsize=13, color=MUTED, alpha=right_a)
    if 19.5 <= t < 25.5:
        al = fade(t, 20.2) * (1 - prog(t, 25.0, 25.5))
        ax.text(RP + PW / 2, 4.85, "the shape gets lost", ha="center", va="center", fontsize=15,
                color=RED, fontweight="bold", alpha=al)

    # ================= summaries ===========================================================
    asum = fade(t, BOTH + 0.4, 0.6)
    if asum > 0:
        ax.text(LP + PW / 2, 0.62, "who decides: the speaker", ha="center", va="center", fontsize=16,
                fontweight="bold", color=TEAL, alpha=asum)
        ax.text(RP + PW / 2, 0.62, "who decides: the microphone settings", ha="center", va="center",
                fontsize=16, fontweight="bold", color=AMBER, alpha=asum)

    captions(fig, t, [
        (0.0, "Two different numbers are 'per second'"),
        (3.5, "PITCH: how often the AIR wiggles. It sets high or low"),
        (13.0, "SAMPLE RATE: how often the COMPUTER measures"),
        (18.6, "Fewer measurements = the shape gets lost"),
        (23.0, "Like a swing (pitch) filmed by a camera (sample rate)"),
        (26.5, "Voice agents measure 16,000 times per second"),
    ])


if __name__ == "__main__":
    render(NAME, DUR, draw, title="Pitch vs sample rate", subtitle="Two different 'per second' numbers", accent=TEAL)
