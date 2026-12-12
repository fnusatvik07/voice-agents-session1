"""Video v07: there is no Enter key in voice, so the agent times the silence."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E702,F403
import wave

import numpy as np
from matplotlib.patches import Rectangle

NAME = "v07_no_enter_key"
DUR = 24.0

w = wave.open(str(AUDIO / "turn1_greeting.wav"))
X = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
STEP = 1600                                          # 100 ms packets
NP = int(math.ceil(len(X) / STEP))                   # 70
LOUDNESS = np.array([np.abs(X[i * STEP:(i + 1) * STEP]).mean() for i in range(NP)])
LOUD = LOUDNESS > 300
MAXL = LOUDNESS.max()
THRESH = 0.9                                         # seconds of silence = end of turn

# silence timer after each packet (seconds)
SIL = []
run = 0
for i in range(NP):
    run = 0 if LOUD[i] else run + 1
    SIL.append(run * 0.1)
END_I = next(i for i in range(NP) if SIL[i] >= THRESH - 1e-9 and i > 40)       # packet 61
PAUSE = [i for i in range(15) if not LOUD[i]]                                  # the mid-sentence pause


def arrive(i):
    """Second at which packet i shows up: slow at first, faster later."""
    return 3.2 + 0.3 * i if i <= 13 else 3.2 + 0.3 * 13 + 0.17 * (i - 13)


T_END = arrive(END_I)
SIDE = 18.0

# layout
BX0, BX1, BASE, BMAX = 0.5, 15.5, 3.55, 2.3
SLOT = (BX1 - BX0) / NP
TX0, TX1, TY, TH = 3.3, 13.3, 1.65, 0.62            # timer track
TSCALE = (TX1 - TX0) / 1.2                           # 1.2 s fills the track

CAPS = [(0.0, "Typing ends with Enter. Talking has no Enter key"),
        (3.0, "The agent listens to the silence"),
        (6.0, "A short pause is not the end"),
        (14.0, "Enough silence = the customer is done"),
        (SIDE, "Too short cuts people off. Too long feels slow")]


def intro(ax, t):
    a = fade(t, 0.1, 0.5)
    ax.text(1.0, 4.6, "Typing", fontsize=20, color=INK, fontweight="bold", va="center", alpha=a)
    box(ax, 3.6, 4.15, 6.6, 0.9, "Can I get a sandwich?", fc=SLATE_BG, ec=GRID, color=INK, size=18, bold=False,
        alpha=a, lw=1.4)
    ka = fade(t, 0.7, 0.4)
    box(ax, 10.8, 4.15, 2.0, 0.9, "Enter", fc=CARD, ec=INK, size=18, alpha=ka, lw=2.4)
    ax.text(13.2, 4.6, "= done", fontsize=18, color=INK, va="center", alpha=ka)
    b = fade(t, 1.3, 0.5)
    ax.text(1.0, 2.2, "Talking", fontsize=20, color=TEAL, fontweight="bold", va="center", alpha=b)
    k = len(X) // 400
    env = np.abs(X[: 400 * k]).reshape(400, k).max(1)
    env = env / env.max()
    xs = np.linspace(3.6, 10.2, 400)
    ax.fill_between(xs, 2.2 - 0.5 * env, 2.2 + 0.5 * env, color=TEAL, lw=0.4, alpha=b)
    ka2 = fade(t, 1.9, 0.4)
    box(ax, 10.8, 1.75, 2.0, 0.9, "?", fc=CARD, ec=MUTED, color=MUTED, size=22, alpha=ka2, lw=2)
    ax.text(13.2, 2.2, "no key", fontsize=18, color=MUTED, va="center", alpha=ka2)


def main(ax, t):
    a = fade(t, 3.0, 0.4)
    n = sum(1 for i in range(NP) if t >= arrive(i))            # packets seen so far
    ax.text(BX0, 6.35, "Loudness of each 100 ms packet", fontsize=15, color=MUTED, va="center", alpha=a)
    ax.plot([BX0, BX1], [BASE, BASE], color=GRID, lw=1.2, alpha=a)
    # shade the current run of silence
    if n:
        j = n - 1
        if not LOUD[j]:
            k = j
            while k > 0 and not LOUD[k - 1]:
                k -= 1
            ax.add_patch(Rectangle((BX0 + k * SLOT, BASE + 0.05), (j - k + 1) * SLOT, BMAX + 0.15, fc=RED,
                                   ec="none", alpha=0.08))
    for i in range(n):
        x = BX0 + (i + 0.5) * SLOT
        g = clamp((t - arrive(i)) / 0.12)
        if LOUD[i]:
            h = max(0.08, LOUDNESS[i] / MAXL * BMAX) * g
            ax.add_patch(Rectangle((x - SLOT * 0.36, BASE), SLOT * 0.72, h, fc=TEAL, ec="none"))
        else:
            ax.plot([x], [BASE + 0.1], "o", ms=4.5, color=MUTED, alpha=g)

    # short-pause pointer
    pa = fade(t, arrive(PAUSE[-1]) + 0.3, 0.4)
    if pa > 0:
        xm = BX0 + (PAUSE[0] + PAUSE[-1] + 1) / 2 * SLOT
        arrow(ax, xm, 2.95, xm, BASE - 0.08, color=INK, alpha=pa, lw=1.8, head=11)
        ax.text(xm - 0.6, 2.75, "short pause: not done yet", fontsize=15, color=INK, va="center", alpha=pa)

    # ---- silence timer
    ta = fade(t, 3.0, 0.4)
    ax.text(TX0 - 0.25, TY + TH / 2, "silence timer", fontsize=16, color=RED, fontweight="bold", ha="right",
            va="center", alpha=ta)
    ax.add_patch(FancyBboxPatch((TX0, TY), TX1 - TX0, TH, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=SLATE_BG, ec=GRID, lw=1.4, alpha=ta))
    sil = 0.0
    if n:
        j = n - 1
        # grow smoothly between packets while it is silent
        sil = SIL[j]
        if not LOUD[j] and j + 1 < NP and not LOUD[j + 1]:
            sil += 0.1 * clamp((t - arrive(j)) / (arrive(j + 1) - arrive(j)))
        if j + 1 >= NP:
            sil = SIL[j]
    sil = min(sil, 1.2)
    if sil > 0:
        over = sil >= THRESH - 1e-9
        ax.add_patch(FancyBboxPatch((TX0, TY), sil * TSCALE, TH, boxstyle="round,pad=0,rounding_size=0.1",
                                    fc=RED, ec="none", alpha=1.0 if over else 0.8))
    ax.text(TX1 + 0.25, TY + TH / 2, f"{sil:.1f} s", fontsize=18, color=RED, fontweight="bold", va="center",
            alpha=ta)
    xt = TX0 + THRESH * TSCALE
    ax.plot([xt, xt], [TY - 0.18, TY + TH + 0.18], color=INK, lw=2, ls=(0, (3, 2)), alpha=ta)
    ax.text(xt, TY + TH + 0.42, "wait ~0.9 s to be sure", fontsize=15, color=INK, ha="center", va="center",
            alpha=ta)

    # ---- end of turn
    ea = fade(t, T_END + 0.1, 0.3)
    if ea > 0:
        s = 0.9 + 0.1 * prog(t, T_END + 0.1, T_END + 0.5)
        wd, ht = 8.4 * s, 0.9 * s
        box(ax, 8 - wd / 2, 0.75 - ht / 2, wd, ht, "END OF TURN → agent answers", fc=RED, ec=RED, color="white",
            size=19 * s, alpha=ea)


def side(ax, t):
    for k, (x0, col, bg, head, sub) in enumerate([
            (0.3, RED, PAPER, "Wait too short", "cuts the customer off"),
            (8.2, AMBER, PAPER, "Wait too long", "the agent feels slow")]):
        a = fade(t, SIDE + 0.2 + 1.2 * k, 0.5)
        ax.add_patch(FancyBboxPatch((x0, 0.4), 7.5, 5.9, boxstyle="round,pad=0,rounding_size=0.2", fc=bg, ec=col,
                                    lw=2, alpha=a))
        ax.text(x0 + 3.75, 5.6, head, fontsize=24, color=col, fontweight="bold", ha="center", va="center",
                alpha=a)
        ax.text(x0 + 3.75, 4.9, sub, fontsize=19, color=INK, ha="center", va="center", alpha=a)
        ia = fade(t, SIDE + 0.7 + 1.2 * k, 0.5)
        cx = x0 + 0.5
        if k == 0:
            box(ax, cx, 2.75, 2.5, 0.75, "customer", fc=SLATE_BG, ec=INK, size=15, alpha=ia, lw=1.6)
            box(ax, cx + 3.6, 2.75, 2.9, 0.75, "...still talking", fc=SLATE_BG, ec=INK, size=15, alpha=ia, lw=1.6)
            box(ax, cx + 2.7, 1.45, 2.6, 0.75, "agent", fc=AMBER_BG, ec=AMBER, size=15, alpha=ia, lw=1.6)
            ax.text(cx + 3.05, 3.85, "tiny pause", fontsize=15, color=MUTED, ha="center", va="center", alpha=ia)
            ax.text(x0 + 3.75, 0.85, "they talk over each other", fontsize=16, color=RED, fontweight="bold",
                    ha="center", va="center", alpha=ia)
        else:
            box(ax, cx, 2.75, 2.6, 0.75, "customer", fc=SLATE_BG, ec=INK, size=15, alpha=ia, lw=1.6)
            box(ax, cx + 4.6, 1.45, 1.9, 0.75, "agent", fc=AMBER_BG, ec=AMBER, size=15, alpha=ia, lw=1.6)
            x1, x2, y = cx + 2.7, cx + 4.5, 3.8
            ax.plot([x1, x1, x2, x2], [y - 0.2, y, y, y - 0.2], color=RED, lw=2.2, alpha=ia)
            ax.text((x1 + x2) / 2, y + 0.25, "long wait", fontsize=15, color=RED, fontweight="bold", ha="center",
                    va="center", alpha=ia)
            ax.text(x0 + 3.75, 0.85, "\"Hello? Are you there?\"", fontsize=16, color=AMBER, fontweight="bold",
                    ha="center", va="center", alpha=ia)


def draw(fig, t):
    ax = stage(fig, "There is no Enter key in voice", "Voice Agents Cohort · Session 1")
    if t < 3.0:
        intro(ax, t)
    elif t < SIDE:
        main(ax, t)
    else:
        side(ax, t)
    captions(fig, t, CAPS)


if __name__ == "__main__":
    render(NAME, DUR, draw, title="There is no Enter key in voice",
           subtitle="How the agent guesses you have finished", accent=RED)
