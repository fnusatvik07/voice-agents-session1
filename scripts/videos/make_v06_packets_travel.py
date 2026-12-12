"""Video v06: the browser cuts the voice into 100 ms packets and streams them to the server."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E702,F403
import wave

import numpy as np
from matplotlib.patches import Rectangle

NAME = "v06_packets_travel"
DUR = 26.0

w = wave.open(str(AUDIO / "turn1_greeting.wav"))
X = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
N = len(X)                                         # 111,200 measurements
STEP = 1600                                        # 100 ms at 16,000 per second
NP = int(math.ceil(N / STEP))                      # 70 packets (the last one is half full)
assert NP == 70
LOUD = [np.abs(X[i * STEP:(i + 1) * STEP]).mean() > 300 for i in range(NP)]

# waveform strip
WX0, WX1, WYC, WAMP = 0.5, 15.5, 5.25, 0.72
NB = 1390                                          # 80 measurements per bin -> 20 bins per packet
env = X[: NB * 80].reshape(NB, 80)
LO, HI = env.min(1), env.max(1)
PEAK = max(abs(LO.min()), HI.max())
XS = np.linspace(WX0, WX1, NB)
SLICE_W = (WX1 - WX0) * STEP / N                   # width of one 100 ms slice on screen

# pipe / boxes
BX0, BX1 = 0.3, 3.6                                # browser box
SX0, SX1 = 12.4, 15.7                              # server box
PY0, PY1 = 2.3, 3.2                                # pipe
PW, PH = 1.75, 0.6                                 # packet size


def emit(i):
    """Second at which packet i leaves the browser: first three slowly, then fast."""
    return 2.0 + 1.6 * i if i < 3 else 6.8 + (i - 3) * 0.22


REC_T = [0.4] + [emit(i) for i in range(NP)]      # when each slice has finished recording


def travel(i):
    return 1.4 if i < 3 else 0.75


CAPS = [(0.0, "The browser does not wait for you to finish"),
        (4.4, "Every 100 ms it sends the newest sound"),
        (10.0, "Each packet: 1,600 measurements = 3,200 bytes"),
        (17.0, "The server starts working while you are still talking")]


def draw(fig, t):
    ax = stage(fig, "How your voice travels to the agent", "Voice Agents Cohort · Session 1")
    a0 = fade(t, 0, 0.5)
    sent = sum(1 for i in range(NP) if t >= emit(i))           # packets that have left
    arrived = sum(1 for i in range(NP) if t >= emit(i) + travel(i))

    # ---- waveform, recorded up to the newest slice
    ax.text(WX0, 6.4, "Microphone sound, cut into 100 ms slices", fontsize=15, color=MUTED, va="center",
            alpha=a0)
    ax.plot([WX0, WX1], [WYC, WYC], color=GRID, lw=1, alpha=a0)
    # recorded so far: slice i is complete exactly when packet i leaves
    rec = int(np.interp(t, REC_T, np.arange(NP + 1)) * STEP)
    k = min(NB, rec // 80)
    if k > 1:
        ax.fill_between(XS[:k], WYC + LO[:k] / PEAK * WAMP, WYC + HI[:k] / PEAK * WAMP, color=TEAL, lw=0.5,
                        alpha=0.9 * a0)
    for i in range(1, sent + 1):                                # slice lines
        x = WX0 + i * SLICE_W
        if x < WX1:
            ax.plot([x, x], [WYC - 0.82, WYC + 0.82], color=INK, lw=0.7, alpha=0.35)
    if 0 < sent <= NP:                                          # highlight newest slice
        i = sent - 1
        ha = 1 - clamp((t - emit(i)) / 0.5) * 0.6
        ax.add_patch(Rectangle((WX0 + i * SLICE_W, WYC - 0.85), min(SLICE_W, WX1 - WX0 - i * SLICE_W), 1.7,
                               fc=AMBER_BG, ec=AMBER, lw=1.5, alpha=ha, zorder=0))

    # ---- browser, pipe, server
    box(ax, BX0, 1.55, BX1 - BX0, 2.35, "", fc=SLATE_BG, ec=INK, alpha=a0)
    ax.text((BX0 + BX1) / 2, 3.35, "Browser", fontsize=19, color=INK, fontweight="bold", ha="center",
            va="center", alpha=a0)
    ax.text((BX0 + BX1) / 2, 2.85, "(microphone)", fontsize=15, color=INK, ha="center", va="center", alpha=a0)
    ax.text((BX0 + BX1) / 2, 2.05, f"sent: {sent}", fontsize=15, color=MUTED, ha="center", va="center",
            alpha=a0)
    sa = fade(t, 0.3, 0.5)
    box(ax, SX0, 1.55, SX1 - SX0, 2.35, "", fc=SLATE_BG, ec=INK, alpha=sa)
    ax.text((SX0 + SX1) / 2, 3.35, "Server", fontsize=19, color=INK, fontweight="bold", ha="center",
            va="center", alpha=sa)
    ax.text((SX0 + SX1) / 2, 2.85, "(the agent)", fontsize=15, color=INK, ha="center", va="center", alpha=sa)
    ax.text((SX0 + SX1) / 2, 2.05, f"received: {arrived}", fontsize=15, color=MUTED, ha="center", va="center",
            alpha=sa)
    if t >= 17.0 and arrived < NP:
        ax.text((SX0 + SX1) / 2, 4.15, "already working...", fontsize=15, color=VIOLET, fontweight="bold",
                ha="center", va="center", alpha=fade(t, 17.0))
    pa = fade(t, 0.5, 0.5)
    ax.add_patch(Rectangle((BX1, PY0), SX0 - BX1, PY1 - PY0, fc=SLATE_BG, ec="none", alpha=pa, zorder=0))
    for y in (PY0, PY1):
        ax.plot([BX1, SX0], [y, y], color=GRID, lw=2, alpha=pa)
    ax.text((BX1 + SX0) / 2, 1.95, "internet (WebSocket)", fontsize=15, color=MUTED, ha="center", va="center",
            alpha=pa)

    # ---- packets in flight
    for i in range(NP):
        e = emit(i)
        if not (e <= t < e + travel(i)):
            continue
        p = (t - e) / travel(i)
        x = lerp(BX1 + 0.08, SX0 - PW - 0.08, p)
        alpha = min(clamp(p / 0.1), clamp((1 - p) / 0.08))
        loud = LOUD[i]
        box(ax, x, (PY0 + PY1) / 2 - PH / 2, PW, PH, "3,200 bytes", fc=TEAL if loud else SLATE_BG,
            ec=TEAL if loud else GRID, color="white" if loud else MUTED, size=13, alpha=alpha, lw=1.2, r=0.14)

    # ---- counters + note
    if sent:
        ax.text(0.4, 1.0, f"packet {sent} of {NP}", fontsize=20, color=INK, fontweight="bold", va="center")
        secs = min(sent * 0.1, N / 16000)
        ax.text(0.4, 0.45, f"time: {secs:.1f} s" if sent < NP else f"time: {secs:.2f} s", fontsize=17,
                color=MUTED, va="center")
    na = fade(t, 10.0, 0.5)
    if na > 0:
        box(ax, 5.4, 0.3, 10.3, 0.95, "1 packet = 100 ms = 1,600 measurements = 3,200 bytes", fc=TEAL_BG, ec=TEAL,
            size=15.5, alpha=na)
    # legend for packet colours
    la = fade(t, 7.5, 0.5)
    if la > 0:
        y = 4.15
        box(ax, 4.0, y - 0.22, 0.6, 0.44, "", fc=TEAL, ec=TEAL, alpha=la, lw=1, r=0.1)
        ax.text(4.75, y, "talking", fontsize=15, color=INK, va="center", alpha=la)
        box(ax, 6.6, y - 0.22, 0.6, 0.44, "", fc=SLATE_BG, ec=GRID, alpha=la, lw=1, r=0.1)
        ax.text(7.35, y, "silence", fontsize=15, color=INK, va="center", alpha=la)
    captions(fig, t, CAPS)


if __name__ == "__main__":
    render(NAME, DUR, draw, title="How your voice travels to the agent",
           subtitle="Small packets, every 100 milliseconds", accent=TEAL)
