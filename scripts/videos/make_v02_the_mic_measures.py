"""v02 - The microphone takes measurements: one wiggle of a 440 Hz beep becomes a list of numbers."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,F403
import numpy as np

NAME = "v02_the_mic_measures"
DUR = 23.0

SR, PITCH, VOL = 16000, 440, 8000
N = 36
VALS = (VOL * np.sin(2 * np.pi * PITCH * np.arange(N) / SR)).astype(np.int16).astype(int)
assert VALS[1] == 1375  # measurement #2

X0, DX = 1.75, 0.225          # x of measurement #1 and spacing
YC, YA = 3.35, 2.15           # zero line and height of +8000
PX1 = X0 + (N - 1) * DX       # last measurement x

# landing time of each dot: first three slowly, then faster
LAND = [3.6, 4.6, 5.6] + list(np.linspace(6.4, 15.6, N - 3))
LAND = np.array(LAND)
T_FADE = 17.0                 # the smooth wave fades away


def xn(n):
    return X0 + n * DX


def yv(v):
    return YC + YA * v / VOL


def draw(fig, t):
    ax = stage(fig, "The microphone takes measurements")
    a0 = fade(t, 0, 0.5)

    # ---- axes ------------------------------------------------------------------------------
    ax.plot([X0 - 0.15, PX1 + 0.3], [YC, YC], color=GRID, lw=1.5, alpha=a0)
    for v, lab in [(VOL, "+8000"), (0, "0"), (-VOL, "-8000")]:
        ax.text(X0 - 0.35, yv(v), lab, ha="right", va="center", fontsize=14, color=MUTED, alpha=a0)
        ax.plot([X0 - 0.22, X0 - 0.1], [yv(v), yv(v)], color=MUTED, lw=1.2, alpha=a0)
    ax.plot([X0 - 0.15, X0 - 0.15], [yv(-VOL), yv(VOL)], color=GRID, lw=1.2, alpha=a0)

    # ---- smooth wave draws itself, later fades ---------------------------------------------
    pw = prog(t, 0.3, 3.0)
    aw = 1 - prog(t, T_FADE, T_FADE + 1.2)
    if pw > 0 and aw > 0:
        nn = np.linspace(0, (N - 1) + 0.36, 500)   # one full wiggle = 36.36 measurements
        nn = nn[: max(2, int(len(nn) * pw))]
        ax.plot(xn(nn), yv(VOL * np.sin(2 * np.pi * PITCH * nn / SR)), color=GRID if t > 3.2 else TEAL,
                lw=3.5, alpha=aw, solid_capstyle="round", zorder=2)
    if t < 3.4:
        ax.text((X0 + PX1) / 2, yv(VOL) + 0.75, "one wiggle of a 440 wiggles/second beep", ha="center",
                va="center", fontsize=16, color=TEAL, fontweight="bold", alpha=fade(t, 0.8) * (1 - prog(t, 3.0, 3.4)))

    # ---- measuring cursor + dots ------------------------------------------------------------
    done = int(np.sum(t >= LAND))
    if 3.2 <= t <= LAND[-1] + 0.4:
        k = min(done, N - 1)
        if done < N:
            prev_t = LAND[done - 1] if done > 0 else 3.2
            prev_x = xn(done - 1) if done > 0 else X0 - 0.4
            cx = lerp(prev_x, xn(done), prog(t, prev_t, LAND[done]))
        else:
            cx = xn(N - 1)
        ca = fade(t, 3.2) * (1 - prog(t, LAND[-1], LAND[-1] + 0.4))
        ax.plot([cx, cx], [yv(-VOL) - 0.25, yv(VOL) + 0.25], color=TEAL, lw=1.6, ls=(0, (4, 3)), alpha=ca)
    for n in range(done):
        a = fade(t, LAND[n], 0.2)
        ax.plot([xn(n), xn(n)], [YC, yv(VALS[n])], color=TEAL, lw=1.0, alpha=0.35 * a, zorder=3)
        ax.scatter([xn(n)], [yv(VALS[n])], s=48, color=TEAL, zorder=4, alpha=a, lw=0)

    # value label next to the newest dot
    if 0 < done and t < LAND[-1] + 0.6:
        n = done - 1
        la = fade(t, LAND[n], 0.15) * (1 - prog(t, LAND[-1] + 0.2, LAND[-1] + 0.6))
        v = VALS[n]
        off = 0.42 if v >= 0 else -0.42
        ax.text(xn(n), yv(v) + off, f"{v}", ha="center", va="center", fontsize=14, fontweight="bold",
                color=INK, alpha=la, bbox=dict(boxstyle="round,pad=0.2", fc=CARD, ec="none", alpha=0.85 * la),
                zorder=6)

    # counter (top left of the plot)
    if 3.4 <= t < T_FADE:
        n = max(done, 1)
        ax.text(X0 - 0.15, 6.35, f"measurement #{n}", ha="left", va="center", fontsize=18, fontweight="bold",
                color=TEAL, alpha=fade(t, 3.4) * (1 - prog(t, T_FADE - 0.4, T_FADE)))

    # "16,000 checks per second" note below the plot
    an = fade(t, 8.6) * (1 - prog(t, T_FADE - 0.4, T_FADE))
    if an > 0:
        ax.text((X0 + PX1) / 2, 0.38, "one check every 0.0625 ms  =  16,000 checks every second",
                ha="center", va="center", fontsize=14, color=MUTED, alpha=an)

    # push / pull / rest annotations
    ap = fade(t, 12.6) * (1 - prog(t, T_FADE - 0.4, T_FADE))
    if ap > 0:
        ax.text(xn(14), yv(VOL) + 0.15, "push in = positive", ha="left", va="center", fontsize=15,
                fontweight="bold", color=TEAL, alpha=ap)
        ax.text(xn(22), yv(-VOL) - 0.05, "pull out = negative", ha="right", va="center", fontsize=15,
                fontweight="bold", color=AMBER, alpha=ap)
        ax.text(PX1 + 0.35, YC + 0.35, "rest = 0", ha="center", va="center", fontsize=15,
                fontweight="bold", color=MUTED, alpha=ap)

    # final message
    af = fade(t, T_FADE + 1.0, 0.6)
    if af > 0:
        ax.text((X0 + PX1) / 2, 6.35, "This list of numbers IS the recording", ha="center", va="center",
                fontsize=19, fontweight="bold", color=PINK, alpha=af)

    # ---- the growing list (right panel) ------------------------------------------------------
    LX, LW = 10.95, 4.75
    box(ax, LX, 0.3, LW, 6.1, "", fc=SLATE_BG, ec=GRID, lw=1.5, alpha=a0)
    ax.text(LX + LW / 2, 5.95, "the recording", ha="center", va="center", fontsize=16, fontweight="bold",
            color=INK, alpha=a0)
    ax.plot([LX + 0.3, LX + LW - 0.3], [5.6, 5.6], color=GRID, lw=1.2, alpha=a0)
    per_line, line_h = 4, 0.52
    for n in range(done):
        r, c = divmod(n, per_line)
        txt = f"{VALS[n]}" + ("," if n < N - 1 else "")
        newest = (n == done - 1) and t < LAND[-1] + 0.6
        ax.text(LX + 0.32 + c * 1.1, 5.15 - r * line_h, txt, ha="left", va="center", fontsize=14,
                family=MONO, fontweight="bold" if newest else "normal",
                color=TEAL if newest else INK, alpha=fade(t, LAND[n], 0.2))

    captions(fig, t, [
        (0.0, "The computer checks the sheet's position again and again"),
        (4.2, "Each check is written down as one number"),
        (8.6, "16,000 checks every second"),
        (12.6, "Push in = positive, pull out = negative, rest = 0"),
        (17.6, "The list of numbers IS the sound"),
    ])


if __name__ == "__main__":
    render(NAME, DUR, draw, title="The microphone takes measurements", subtitle="Sound becomes a list of numbers",
           accent=TEAL)
