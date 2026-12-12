"""Video v05: the same sentence as text (77 bytes) and as voice (222,400 bytes)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E702,F403
import wave

import numpy as np
from matplotlib.patches import Rectangle

NAME = "v05_voice_vs_text"
DUR = 24.0

SENT = "Hi there! Can I get a turkey sandwich with swiss cheese, lettuce and mustard?"
NT = len(SENT.encode())                      # 77 bytes (what the notebook prints)
assert NT == 77
LINE1, LINE2 = SENT[:38], SENT[38:]          # "Hi there! Can I get a turkey sandwich " / "with ..."

w = wave.open(str(AUDIO / "turn1_greeting.wav"))
X = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
N = len(X)                                    # 111,200 measurements
assert N * 2 == 222400
NB = 900
env = X[: NB * (N // NB)].reshape(NB, -1)
LO, HI = env.min(1), env.max(1)
PEAK = max(abs(LO.min()), HI.max())
RATIO = 222400 / NT                           # 2888.3...

T0, T1 = 0.6, 7.6                             # typing / drawing window
CAPS = [(0.0, "Text is stored as numbers too: one per letter"),
        (3.6, "Voice is stored as measurements"),
        (8.2, f"The same sentence: {NT} bytes vs 222,400 bytes"),
        (13.6, "Text bytes are letters. Voice bytes are air pressure"),
        (19.4, "An AI model is needed to find the words in voice")]


def scene_lanes(ax, t):
    p = clamp((t - T0) / (T1 - T0))
    # ---- TEXT lane
    a = fade(t, 0, 0.5)
    ax.add_patch(FancyBboxPatch((0.3, 3.6), 15.4, 2.9, boxstyle="round,pad=0,rounding_size=0.2",
                                fc=SLATE_BG, ec=GRID, lw=1.5, alpha=a))
    ax.text(0.65, 6.1, "TEXT", fontsize=17, color=INK, fontweight="bold", va="center", alpha=a)
    nch = int(round(NT * p))
    ax.text(15.35, 6.1, f"{nch} bytes", fontsize=19, color=INK, fontweight="bold", ha="right", va="center", alpha=a)
    typed = SENT[:nch]
    l1, l2 = typed[:38], typed[38:]
    cursor = "|" if (int(t * 2.5) % 2 == 0 or 0 < p < 1) else " "
    ax.text(0.65, 5.45, l1 + (cursor if nch < 38 else ""), fontsize=21, family=MONO,
            color=INK, va="center", alpha=a)
    if nch >= 38:
        ax.text(0.65, 4.85, l2 + cursor, fontsize=21, family=MONO, color=INK, va="center", alpha=a)
    # letter codes
    chips = [("H", 72), ("i", 105), ("space", 32), ("t", 116), ("h", 104)]
    x = 0.65
    for k, (ch, code) in enumerate(chips):
        ca = clamp((nch - k) / 1.0) * a
        if ca <= 0:
            break
        wdt = 2.05 if ch == "space" else 1.55
        box(ax, x, 3.78, wdt, 0.58, f"{ch} = {code}", fc=CARD, ec=INK, size=14, alpha=ca, lw=1.4, r=0.12)
        x += wdt + 0.2
    if nch >= 6:
        ax.text(x + 0.1, 4.07, "...one number for every letter", fontsize=15, color=MUTED, va="center",
                alpha=fade(t, T0 + 6 / NT * (T1 - T0)) * a)

    # ---- VOICE lane
    a2 = fade(t, 0.2, 0.5)
    ax.add_patch(FancyBboxPatch((0.3, 0.25), 15.4, 3.05, boxstyle="round,pad=0,rounding_size=0.2",
                                fc=TEAL_BG, ec=TEAL, lw=1.5, alpha=a2 * 0.9))
    ax.text(0.65, 2.9, "VOICE", fontsize=17, color=TEAL, fontweight="bold", va="center", alpha=a2)
    nbytes = int(round(N * p)) * 2
    ax.text(15.35, 2.9, f"{nbytes:,} bytes", fontsize=19, color=TEAL, fontweight="bold", ha="right",
            va="center", alpha=a2)
    x0, x1, yc, amp = 0.65, 15.35, 1.45, 0.9
    xs = np.linspace(x0, x1, NB)
    k = int(NB * p)
    ax.plot([x0, x1], [yc, yc], color=TEAL, lw=0.8, alpha=0.35 * a2)
    if k > 1:
        ax.fill_between(xs[:k], yc + LO[:k] / PEAK * amp, yc + HI[:k] / PEAK * amp, color=TEAL, lw=0.6,
                        alpha=a2)
        if p < 1:
            ax.plot([xs[k - 1]] * 2, [yc - 1.0, yc + 1.0], color=INK, lw=1.5, alpha=0.6)
    if t > T1:
        ax.text(2.45, 2.9, "111,200 measurements × 2 bytes each", fontsize=15, color=MUTED, va="center",
                alpha=fade(t, T1 + 0.2))


def scene_chart(ax, t, s):
    a = fade(t, s, 0.5)
    ax.text(8, 6.15, "The same sentence, stored two ways", fontsize=21, color=INK, fontweight="bold",
            ha="center", va="center", alpha=a)
    bx, full = 3.0, 12.4
    # text bar (true scale: a sliver)
    ax.text(bx - 0.3, 4.55, "TEXT", fontsize=18, color=INK, fontweight="bold", ha="right", va="center", alpha=a)
    ax.add_patch(Rectangle((bx, 4.15), max(full / RATIO, 0.06), 0.8, color=INK, alpha=a))
    ax.text(bx + 0.35, 4.55, f"{NT} bytes", fontsize=18, color=INK, fontweight="bold", va="center", alpha=a)
    # voice bar grows
    g = prog(t, s + 0.8, s + 3.0)
    ax.text(bx - 0.3, 2.65, "VOICE", fontsize=18, color=TEAL, fontweight="bold", ha="right", va="center",
            alpha=fade(t, s + 0.5))
    if g > 0:
        ax.add_patch(Rectangle((bx, 2.25), full * g, 0.8, color=TEAL, alpha=0.9))
        val = int(round(222400 * g))
        if full * g > 3.4:
            ax.text(bx + full * g - 0.25, 2.65, f"{val:,} bytes", fontsize=18, color="white",
                    fontweight="bold", ha="right", va="center")
    ra = fade(t, s + 3.2, 0.5)
    ax.text(8, 0.95, f"Voice is about {RATIO:,.0f}× bigger", fontsize=26, color=TEAL, fontweight="bold",
            ha="center", va="center", alpha=ra)


def scene_table(ax, t, s):
    a = fade(t, s, 0.5)
    cols = [(0.3, 5.0), (5.5, 4.6), (10.3, 5.4)]   # (x, width)
    hy, hh = 5.75, 0.7
    for (x, wd), txt, c, bg in zip(cols, ["", "TEXT", "VOICE"], [INK, INK, TEAL], [PAPER, SLATE_BG, TEAL_BG]):
        if txt:
            box(ax, x, hy, wd, hh, txt, fc=bg, ec=c, size=18, alpha=a, lw=1.6, r=0.12)
    rows = [("What a byte means", "a letter", "a measurement of air"),
            ("When does it end?", "user presses Enter", "nobody tells you"),
            ("Tone & emotion", "no", "yes")]
    starts = [s + 0.8, s + 2.6, s + 4.4]
    rh, gap = 0.95, 0.18
    for i, ((q, tx, vo), st) in enumerate(zip(rows, starts)):
        ra = fade(t, st, 0.5)
        if ra <= 0:
            continue
        y = hy - (i + 1) * (rh + gap)
        ax.add_patch(FancyBboxPatch((0.3, y), 15.4, rh, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc=PAPER, ec=GRID, lw=1.2, alpha=ra))
        ax.text(0.6, y + rh / 2, q, fontsize=17, color=MUTED, fontweight="bold", va="center", alpha=ra)
        ax.text(cols[1][0] + cols[1][1] / 2, y + rh / 2, tx, fontsize=18, color=INK, ha="center", va="center",
                alpha=ra)
        ax.text(cols[2][0] + cols[2][1] / 2, y + rh / 2, vo, fontsize=18, color=TEAL, fontweight="bold",
                ha="center", va="center", alpha=ra)
    # mini flow: voice bytes -> AI model -> words
    fa = fade(t, s + 6.0, 0.5)
    if fa > 0:
        y, h = 0.3, 1.0
        box(ax, 1.6, y, 3.6, h, "voice bytes", fc=TEAL_BG, ec=TEAL, size=17, alpha=fa)
        arrow(ax, 5.35, y + h / 2, 6.15, y + h / 2, color=MUTED, alpha=fade(t, s + 6.4))
        box(ax, 6.3, y, 3.6, h, "AI model", fc=VIOLET_BG, ec=VIOLET, size=17, alpha=fade(t, s + 6.4))
        arrow(ax, 10.05, y + h / 2, 10.85, y + h / 2, color=MUTED, alpha=fade(t, s + 6.8))
        box(ax, 11.0, y, 3.6, h, "the words", fc=SLATE_BG, ec=INK, size=17, alpha=fade(t, s + 6.8))


def draw(fig, t):
    ax = stage(fig, "Voice vs text", "Voice Agents Cohort · Session 1")
    if t < 8.0:
        scene_lanes(ax, t)
    elif t < 13.4:
        scene_chart(ax, t, 8.0)
    else:
        scene_table(ax, t, 13.4)
    captions(fig, t, CAPS)


if __name__ == "__main__":
    render(NAME, DUR, draw, title="Voice vs text", subtitle="Same words, very different data", accent=TEAL)
