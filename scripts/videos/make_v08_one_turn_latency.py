"""Video v08: one turn of a conversation on a time axis, and where the latency comes from."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E702,F403
import numpy as np

NAME = "v08_one_turn_latency"
DUR = 22.0

AX0, AX1, TMAX = 3.2, 15.5, 7.0                # time axis on screen
AXY = 1.65
SC = (AX1 - AX0) / TMAX


def X(sec):
    return AX0 + sec * SC


# (start s, end s) of each block
CUST = (0.0, 3.0)
SURE = (3.0, 3.9)
THINK = (3.9, 4.9)
SPEAK = (4.9, 7.0)
LANES = {"cust": 5.55, "sure": 4.55, "think": 3.55, "speak": 2.55}
BH = 0.7

# playhead: (video second, simulated second) keyframes
KEYS = [(0.6, 0.0), (4.6, 3.0), (7.6, 3.9), (8.6, 3.9), (11.2, 4.9), (12.1, 4.9), (14.6, 7.0)]
BRACKET_T = 15.6
NOTE_T = 18.6

CAPS = [(0.0, "One turn: the customer speaks, the agent answers"),
        (4.6, "First the agent must be sure they stopped"),
        (8.6, "Then it thinks about what to do and say"),
        (12.1, "Then it starts speaking"),
        (BRACKET_T, "The red gap is latency. Keeping it small is the main job")]


def sim(t):
    return float(np.interp(t, [k[0] for k in KEYS], [k[1] for k in KEYS]))


def lane_block(ax, s, span, y, fc, ec, text, tcolor, size=15, alpha=1.0):
    a, b = span
    if s <= a:
        return
    wdt = (min(s, b) - a) * SC
    box(ax, X(a), y - BH / 2, wdt, BH, "", fc=fc, ec=ec, alpha=alpha, lw=1.8, r=0.12)
    if s >= b and text:
        ax.text(X(a) + (b - a) * SC / 2, y, text, ha="center", va="center", fontsize=size, color=tcolor,
                fontweight="bold", alpha=alpha)


def draw(fig, t):
    ax = stage(fig, "One turn of a conversation", "Voice Agents Cohort · Session 1")
    s = sim(t)
    a0 = fade(t, 0, 0.5)

    # ---- axis
    ax.plot([AX0, AX1], [AXY, AXY], color=MUTED, lw=1.6, alpha=a0)
    for k in range(int(TMAX) + 1):
        ax.plot([X(k), X(k)], [AXY - 0.1, AXY + 0.1], color=MUTED, lw=1.4, alpha=a0)
        ax.text(X(k), AXY - 0.38, f"{k} s", ha="center", va="center", fontsize=14, color=MUTED, alpha=a0)
    ax.text(0.35, AXY, "time", fontsize=15, color=MUTED, va="center", alpha=a0)
    for xx in np.arange(0, TMAX + 0.01, 1.0):                    # faint grid
        ax.plot([X(xx)] * 2, [AXY + 0.15, 6.0], color=GRID, lw=0.8, alpha=0.5 * a0, zorder=0)

    # ---- lane labels (appear with their step)
    labels = [("cust", "Customer", INK, 0.0), ("sure", "Agent listens", TEAL, 4.4),
              ("think", "Agent thinks", VIOLET, 8.4), ("speak", "Agent speaks", AMBER, 11.9)]
    for key, txt, col, st in labels:
        ax.text(0.35, LANES[key], txt, fontsize=16, color=col, fontweight="bold", va="center", alpha=fade(t, st))

    # ---- blocks
    lane_block(ax, s, CUST, LANES["cust"], SLATE_BG, INK, "Can I get a turkey sandwich?", INK, size=15)
    lane_block(ax, s, SURE, LANES["sure"], TEAL_BG, TEAL, "", TEAL)
    if s >= SURE[0]:
        ax.text(X(SURE[0]) - 0.25, LANES["sure"], "be sure they stopped", fontsize=15, color=TEAL, va="center",
                ha="right",
                alpha=fade(t, 4.8))
    lane_block(ax, s, THINK, LANES["think"], VIOLET_BG, VIOLET, "THINK", VIOLET, size=15)
    if s >= THINK[0]:
        ax.text(X(THINK[0]) - 0.25, LANES["think"], "what to do and say", fontsize=15, color=VIOLET,
                va="center", ha="right", alpha=fade(t, 9.0))
    lane_block(ax, s, SPEAK, LANES["speak"], AMBER_BG, AMBER, "Got it! Anything else?", AMBER, size=14)

    # ---- stair connectors
    for (ka, kb, sp, col, st) in [("cust", "sure", SURE, TEAL, 4.6), ("sure", "think", THINK, VIOLET, 8.6),
                                  ("think", "speak", SPEAK, AMBER, 12.1)]:
        ca = fade(t, st - 0.2, 0.3)
        if ca > 0:
            ax.plot([X(sp[0])] * 2, [LANES[ka] - BH / 2, LANES[kb] + BH / 2], color=col, lw=1.6, ls=(0, (2, 2)),
                    alpha=ca)

    # ---- latency bracket
    ba = fade(t, BRACKET_T, 0.5)
    if ba > 0:
        x1, x2, y = X(CUST[1]), X(SPEAK[0]), 6.3
        ax.plot([x2, x2], [LANES["speak"] + BH / 2, y], color=RED, lw=1.6, ls=(0, (4, 3)), alpha=ba * 0.8)
        ax.plot([x1, x1, x2, x2], [y - 0.18, y, y, y - 0.18], color=RED, lw=3, alpha=ba)
        ax.text(x1 - 0.25, y, "latency = the customer waits", fontsize=17, color=RED, fontweight="bold",
                ha="right", va="center", alpha=ba)
        ax.text((x1 + x2) / 2, LANES["cust"], f"{SPEAK[0] - CUST[1]:.1f} s", fontsize=20, color=RED,
                fontweight="bold", ha="center", va="center", alpha=fade(t, BRACKET_T + 0.5))

    # ---- playhead
    if 0.6 <= t < BRACKET_T:
        pa = min(fade(t, 0.6, 0.3), 1 - prog(t, BRACKET_T - 0.6, BRACKET_T))
        ax.plot([X(s)] * 2, [AXY, 6.05], color=INK, lw=1.6, alpha=0.75 * pa)
        ax.plot([X(s)], [AXY], marker="v", ms=11, color=INK, alpha=pa)

    # ---- note
    na = fade(t, NOTE_T, 0.5)
    if na > 0:
        box(ax, 2.8, 0.2, 10.4, 0.66, "Human conversation: the gap is well under 1 second", fc=SLATE_BG, ec=INK,
            color=INK, size=16, alpha=na, lw=1.4)
    captions(fig, t, CAPS)


if __name__ == "__main__":
    render(NAME, DUR, draw, title="One turn of a conversation", subtitle="Where the waiting time comes from",
           accent=VIOLET)
