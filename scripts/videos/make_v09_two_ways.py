"""v09 · Two ways to build a voice agent: the Sandwich vs Speech-to-Speech."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E402,F403
import numpy as np  # noqa: E402

NAME = "v09_two_ways"
DUR = 26.0

# ---- layout ---------------------------------------------------------------------------------
BW, BY, BH = 2.55, 3.85, 1.7          # sandwich boxes: width, bottom, height
XL, XT, XS = 1.25, 6.55, 11.85         # left x of LISTEN / THINK / SPEAK
G1 = (XL + BW + XT) / 2              # centre of gap LISTEN->THINK
G2 = (XT + BW + XS) / 2              # centre of gap THINK->SPEAK
MID = BY + BH / 2

PX, PY, PW, PH = 4.6, 0.85, 6.8, 1.6  # the big speech-to-speech box


def wave(ax, cx, cy, w=1.1, h=0.55, color=TEAL, alpha=1.0, phase=0.0, lw=2.6):
    """A little sound-wave token centred at (cx, cy)."""
    if alpha <= 0:
        return
    xs = np.linspace(-0.5, 0.5, 120)
    env = np.cos(xs * math.pi) ** 1.5
    ys = env * np.sin(xs * 6 * math.pi * 2 + phase) * 0.5
    ax.plot(cx + xs * w, cy + ys * h, color=color, lw=lw, alpha=alpha, solid_capstyle="round")


def pill(ax, cx, cy, text, color, fc, alpha=1.0, size=13, w=2.55, h=0.8):
    if alpha <= 0:
        return
    box(ax, cx - w / 2, cy - h / 2, w, h, "", fc=fc, ec=color, alpha=alpha, lw=1.8, r=0.2)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=size, color=color, alpha=alpha,
            fontweight="bold", linespacing=1.15)


def stage_box(ax, x, name, sub, tool, color, bg, alpha, glow=0.0):
    if alpha <= 0:
        return
    if glow > 0:
        box(ax, x - 0.12, BY - 0.12, BW + 0.24, BH + 0.24, "", fc="none", ec=color, lw=5, alpha=glow * 0.35, r=0.28)
    box(ax, x, BY, BW, BH, "", fc=bg, ec=color, alpha=alpha, lw=2.2)
    cx = x + BW / 2
    ax.text(cx, BY + BH - 0.42, name, ha="center", va="center", fontsize=18, color=color, fontweight="bold", alpha=alpha)
    ax.text(cx, BY + BH / 2 - 0.08, sub, ha="center", va="center", fontsize=13, color=INK, alpha=alpha)
    ax.text(cx, BY + 0.33, tool, ha="center", va="center", fontsize=13, color=MUTED, alpha=alpha, style="italic")


def draw(fig, t):
    ax = stage(fig, "Two ways to build a voice agent")

    # final comparison dims everything else
    cmp_a = prog(t, 18.35, 19.0)
    dim = 1.0 - prog(t, 18.0, 18.6)

    # ================= Way 1: the Sandwich =================
    a = fade(t, 0.0) * dim
    ax.text(0.4, 6.4, "Way 1 · The Sandwich", fontsize=17, color=INK, fontweight="bold", va="center", alpha=a)
    stage_box(ax, XL, "LISTEN", "speech-to-text", "AssemblyAI", TEAL, TEAL_BG, fade(t, 0.3) * dim)
    glow = prog(t, 6.0, 6.6) * (1 - prog(t, 9.4, 10.0)) * dim
    stage_box(ax, XT, "THINK", "LLM agent + tools", "gpt-5.4-mini", VIOLET, VIOLET_BG, fade(t, 0.6) * dim, glow)
    stage_box(ax, XS, "SPEAK", "text-to-speech", "Cartesia", AMBER, AMBER_BG, fade(t, 0.9) * dim)

    # "filling" labels (caption 2)
    la = fade(t, 6.2, 0.5) * dim
    ax.text(XL + BW / 2, 5.85, "audio in", ha="center", va="center", fontsize=13, color=TEAL, alpha=la, fontweight="bold")
    ax.text(XT + BW / 2, 5.85, "the filling", ha="center", va="center", fontsize=13, color=VIOLET, alpha=la, fontweight="bold")
    ax.text(XS + BW / 2, 5.85, "audio out", ha="center", va="center", fontsize=13, color=AMBER, alpha=la, fontweight="bold")

    # wave enters LISTEN
    p = prog(t, 1.6, 3.0)
    if 1.6 <= t < 3.2:
        wa = fade(t, 1.6, 0.3) * (1 - prog(t, 2.7, 3.0))
        wave(ax, lerp(0.8, XL - 0.25, p), MID, w=0.9, color=TEAL, alpha=wa * dim, phase=t * 8)
    # text token 1
    p = prog(t, 3.0, 4.4)
    if t >= 3.0:
        pill(ax, lerp(XL + BW, G1, p), MID + 0.25, "turkey sandwich,\nplease", INK, PAPER, fade(t, 3.0, 0.5) * dim)
        ax.text(G1, BY + 0.25, "text you\ncan read", ha="center", va="center", fontsize=13, color=MUTED,
                alpha=fade(t, 4.2, 0.5) * dim, linespacing=1.1)
    # text token 2
    p = prog(t, 4.8, 6.2)
    if t >= 4.8:
        pill(ax, lerp(XT + BW, G2, p), MID + 0.25, "Got it!\nAnything else?", INK, PAPER, fade(t, 4.8, 0.5) * dim)
        ax.text(G2, BY + 0.25, "text you\ncan read", ha="center", va="center", fontsize=13, color=MUTED,
                alpha=fade(t, 6.0, 0.5) * dim, linespacing=1.1)
    # wave leaves SPEAK
    p = prog(t, 6.5, 7.8)
    if t >= 6.5:
        wave(ax, lerp(XS + BW + 0.1, 15.0, p), MID, w=0.9, color=AMBER, alpha=fade(t, 6.5, 0.4) * dim, phase=t * 8)

    # divider
    ax.plot([0.4, 15.6], [3.4, 3.4], color=GRID, lw=1.2, alpha=fade(t, 9.6) * dim)

    # ================= Way 2: Speech-to-Speech =================
    a = fade(t, 10.0) * dim
    ax.text(0.4, 3.0, "Way 2 · Speech-to-Speech", fontsize=17, color=INK, fontweight="bold", va="center", alpha=a)
    ba = fade(t, 10.4) * dim
    if ba > 0:
        box(ax, PX, PY, PW, PH, "", fc=PINK_BG, ec=PINK, alpha=ba, lw=2.4)
        ax.text(PX + PW / 2, PY + PH / 2 + 0.28, "one audio model", ha="center", va="center", fontsize=18,
                color=PINK, fontweight="bold", alpha=ba)
        ax.text(PX + PW / 2, PY + PH / 2 - 0.32, "(gpt-realtime)", ha="center", va="center", fontsize=14,
                color=INK, alpha=ba)
    cy2 = PY + PH / 2
    # wave in
    if 11.2 <= t < 12.9:
        p = prog(t, 11.2, 12.6)
        wa = fade(t, 11.2, 0.3) * (1 - prog(t, 12.3, 12.6))
        wave(ax, lerp(1.4, PX - 0.3, p), cy2, w=1.0, color=TEAL, alpha=wa * dim, phase=t * 8)
    # wave out
    if t >= 12.8:
        p = prog(t, 12.8, 14.3)
        wave(ax, lerp(PX + PW + 0.2, 13.8, p), cy2, w=1.0, color=AMBER, alpha=fade(t, 12.8, 0.4) * dim, phase=t * 8)
    ax.text(PX + PW / 2, 0.4, "audio in, audio out: no text in between", ha="center", va="center", fontsize=14,
            color=PINK, alpha=fade(t, 14.0, 0.5) * dim, style="italic")

    # ================= comparison =================
    if cmp_a > 0:
        box(ax, 2.2, 0.85, 11.6, 5.2, "", fc=PAPER, ec=GRID, alpha=cmp_a, lw=1.6, r=0.25).set_zorder(10)
        ax.text(8.0, 5.45, "Which way wins?", ha="center", va="center", fontsize=20, color=INK,
                fontweight="bold", alpha=cmp_a, zorder=11)
        rows = [("Control & choice of parts", "Sandwich", VIOLET, VIOLET_BG),
                ("Speed & natural tone", "Speech-to-Speech", PINK, PINK_BG),
                ("Easy to debug (readable text)", "Sandwich", VIOLET, VIOLET_BG)]
        for i, (q, win, col, bg) in enumerate(rows):
            ra = fade(t, 19.4 + i * 0.9, 0.5)
            y = 4.25 - i * 1.25
            ax.text(2.8, y, q, ha="left", va="center", fontsize=18, color=INK, alpha=ra, zorder=11)
            box(ax, 9.4, y - 0.38, 3.9, 0.76, "", fc=bg, ec=col, alpha=ra, lw=1.8).set_zorder(11)
            ax.text(11.35, y, win, ha="center", va="center", fontsize=16, color=col, fontweight="bold", alpha=ra, zorder=12)
            if i < 2:
                ax.plot([2.8, 13.3], [y - 0.62, y - 0.62], color=GRID, lw=1, alpha=ra, zorder=11)

    captions(fig, t, [
        (0.0, "Way 1: three separate parts joined by text"),
        (6.0, "The AI brain is the filling between two audio layers"),
        (10.0, "Way 2: one model hears and speaks directly"),
        (18.0, "Sandwich = control. Speech-to-Speech = speed"),
    ])


if __name__ == "__main__":
    render(NAME, DUR, draw, title="Two ways to build a voice agent",
           subtitle="The Sandwich vs Speech-to-Speech", accent=VIOLET)
