"""v11 · Waiting vs streaming: why the Sandwich can still be fast.

Waiting numbers are our measured ones: listen 0.99 s, think 0.97 s, speak 1.73 s -> first sound ~3.7 s.
Streaming: THINK writes word by word, SPEAK starts on the first sentence -> first sound ~1.2 s.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E402,F403

NAME = "v11_waiting_vs_streaming"
DUR = 24.0

X0, SC = 3.0, 2.44           # x of 0 s, units per second  (5 s -> 15.2)
LANE_H = 0.4
LANES = [("LISTEN", TEAL), ("THINK", VIOLET), ("SPEAK", AMBER), ("customer hears", INK)]
TOP_TITLE, TOP_LANES = 6.38, [5.82, 5.32, 4.82, 4.32]
BOT_TITLE, BOT_LANES = 3.68, [3.12, 2.62, 2.12, 1.62]
AXIS_Y = 1.05

L, T, S = 0.99, 0.97, 1.73
FIRST_WAIT = L + T + S        # 3.69 s

# (lane, start s, end s, fill, edge, text colour, label)
WAITING = [
    (0, 0.0, L, TEAL_BG, TEAL, TEAL, "0.99 s"),
    (1, L, L + T, VIOLET_BG, VIOLET, VIOLET, "0.97 s"),
    (2, L + T, FIRST_WAIT, AMBER_BG, AMBER, AMBER, "1.73 s (whole reply)"),
    (3, 0.0, FIRST_WAIT, RED, RED, PAPER, "silence 3.7 s"),
    (3, FIRST_WAIT, 5.0, AMBER, AMBER, PAPER, "reply plays"),
]
FIRST_STREAM = 1.2
WORDS = [(0.35, 0.52), (0.55, 0.72), (0.75, 1.02), (1.05, 1.32)]   # "Got" "it!" "Anything" "else?"
STREAMING = [
    (0, 0.0, 0.35, TEAL_BG, TEAL, TEAL, ""),
    *[(1, a, b, VIOLET_BG, VIOLET, VIOLET, "") for a, b in WORDS],
    (2, 0.72, 1.62, AMBER_BG, AMBER, AMBER, "Got it!"),
    (2, 1.65, 2.65, AMBER_BG, AMBER, AMBER, "Anything else?"),
    (3, 0.0, FIRST_STREAM, RED, RED, PAPER, "silence 1.2 s"),
    (3, FIRST_STREAM, 3.9, AMBER, AMBER, PAPER, "reply plays"),
]

TOP_SWEEP = (0.8, 7.8)        # playhead goes 0 -> 5 s
BOT_SWEEP = (10.0, 17.0)


def X(sec):
    return X0 + sec * SC


def sweep(t, rng):
    a, b = rng
    return 5.0 * clamp((t - a) / (b - a))


def panel(ax, t, title, title_y, lanes_y, blocks, rng, first, alpha):
    if alpha <= 0:
        return
    ax.text(0.4, title_y, title, fontsize=17, color=INK, fontweight="bold", va="center", alpha=alpha)
    for (name, col), y in zip(LANES, lanes_y):
        ax.text(0.4, y, name, fontsize=14, color=col, fontweight="bold", va="center", alpha=alpha)
        ax.plot([X0, X(5)], [y, y], color=GRID, lw=1, alpha=alpha * 0.8, zorder=1)
    ph = sweep(t, rng)
    for lane, a, b, fc, ec, tc, label in blocks:
        if ph <= a:
            continue
        e = min(b, ph)
        y = lanes_y[lane]
        box(ax, X(a), y - LANE_H / 2, X(e) - X(a), LANE_H, "", fc=fc, ec=ec, lw=1.6, alpha=alpha, r=0.08).set_zorder(3)
        if label and ph >= b:
            ax.text((X(a) + X(b)) / 2, y, label, ha="center", va="center", fontsize=13, color=tc,
                    fontweight="bold", alpha=alpha * fade(t, rng[0] + (b / 5.0) * (rng[1] - rng[0]), 0.3), zorder=7,
                    bbox=dict(boxstyle="square,pad=0.12", fc=fc, ec="none"))
    # playhead
    if rng[0] <= t <= rng[1] + 0.4:
        pa = alpha * (1 - prog(t, rng[1], rng[1] + 0.4))
        ax.plot([X(ph), X(ph)], [lanes_y[-1] - 0.3, lanes_y[0] + 0.3], color=INK, lw=2, alpha=pa, zorder=6)
        ax.add_patch(plt.Circle((X(ph), lanes_y[0] + 0.3), 0.08, color=INK, alpha=pa, zorder=6))
    # first-sound marker
    if ph >= first:
        ma = alpha * fade(t, rng[0] + first / 5.0 * (rng[1] - rng[0]), 0.4)
        ax.plot([X(first), X(first)], [lanes_y[-1] - 0.25, title_y - 0.05], color=PINK, lw=2.2, ls=(0, (4, 3)),
                alpha=ma, zorder=5)
        ax.text(X(first) + 0.15, title_y, f"first sound at {first:.1f} s", fontsize=15, color=PINK,
                fontweight="bold", va="center", alpha=ma)


def draw(fig, t):
    ax = stage(fig, "Waiting vs streaming")

    # time axis + faint second gridlines
    aa = fade(t, 0.0)
    ax.plot([X0, X(5)], [AXIS_Y, AXIS_Y], color=INK, lw=1.4, alpha=aa)
    for s in range(6):
        ax.plot([X(s), X(s)], [AXIS_Y, TOP_LANES[0] + 0.3], color=GRID, lw=0.8, alpha=aa * 0.6, zorder=0)
        ax.plot([X(s), X(s)], [AXIS_Y - 0.08, AXIS_Y + 0.08], color=INK, lw=1.4, alpha=aa)
        ax.text(X(s), AXIS_Y - 0.3, f"{s} s", ha="center", va="center", fontsize=13, color=MUTED, alpha=aa)
    ax.text(X(2.5), AXIS_Y - 0.66, "time after the customer stops talking", ha="center", va="center", fontsize=14,
            color=MUTED, alpha=aa, style="italic")

    panel(ax, t, "Waiting (one after another)", TOP_TITLE, TOP_LANES, WAITING, TOP_SWEEP, FIRST_WAIT, fade(t, 0.0))
    panel(ax, t, "Streaming (overlapping)", BOT_TITLE, BOT_LANES, STREAMING, BOT_SWEEP, FIRST_STREAM, fade(t, 9.6))
    # "word by word" hint next to the THINK words
    ha = fade(t, BOT_SWEEP[0] + 1.4 / 5 * 7, 0.4)
    if ha > 0:
        ax.text(X(1.42), BOT_LANES[1], "writes the reply word by word", fontsize=13, color=VIOLET, va="center",
                style="italic", alpha=ha)

    # final comparison badge
    ca = fade(t, 18.0, 0.5)
    if ca > 0:
        ax.text(13.3, (BOT_LANES[0] + BOT_LANES[1]) / 2, "3.7 s  →  1.2 s", ha="center", va="center", fontsize=22, color=PINK,
                fontweight="bold", alpha=ca, bbox=dict(boxstyle="round,pad=0.35", fc=PINK_BG, ec=PINK, alpha=ca))

    captions(fig, t, [
        (0.0, "Waiting: each part waits for the previous one to finish"),
        (5.5, "The customer hears nothing until the very end"),
        (9.6, "Streaming: start speaking the first sentence early"),
        (18.0, "Same parts, much shorter wait"),
    ])


if __name__ == "__main__":
    render(NAME, DUR, draw, title="Waiting vs streaming", subtitle="Why the Sandwich can still be fast", accent=AMBER)
