"""v10 · Inside the Sandwich project: events moving through three stages on one belt.

Names match sandwich_agent/main.py (_stt_stream, _agent_stream, _tts_stream) and the event
types in sandwich_agent/events.py (stt_chunk, stt_output, tool_call, tool_result, agent_chunk,
agent_end, tts_chunk).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E402,F403

NAME = "v10_the_pipeline_events"
DUR = 30.0
MONO = "Menlo"

# ---- layout ---------------------------------------------------------------------------------
BELT_Y = 4.8                 # centre line of the belt
BELT_H = 0.7
BOX_W, BOX_H = 2.3, 1.5
STAGES = [  # x-left, code name, role, colour, light fill
    (1.5, "_stt_stream", "LISTEN", TEAL, TEAL_BG),
    (6.35, "_agent_stream", "THINK", VIOLET, VIOLET_BG),
    (11.2, "_tts_stream", "SPEAK", AMBER, AMBER_BG),
]
X_END = 15.2                 # chips drop into the browser here
V = 2.2                      # belt speed (units per second)
CW, CH = 2.0, 0.5            # chip size on the belt

# chip styles: (edge/text colour, fill, text colour)
STYLE = {
    "bytes": (TEAL, PAPER, TEAL),
    "stt_chunk": (TEAL, TEAL_BG, TEAL),
    "stt_output": (TEAL, TEAL, PAPER),
    "tool_call": (VIOLET, PAPER, VIOLET),
    "tool_result": (VIOLET, PAPER, VIOLET),
    "agent_chunk": (VIOLET, VIOLET_BG, VIOLET),
    "agent_end": (VIOLET, VIOLET, PAPER),
    "tts_chunk": (AMBER, AMBER_BG, AMBER),
}

# (event type, payload shown in the browser log, stage index that creates it, emit time)
EVENTS = [
    ("stt_chunk", "'Can I get'", 0, 5.0),
    ("stt_chunk", "'Can I get a turkey'", 0, 6.1),
    ("stt_output", "'Can I get a turkey sandwich?'", 0, 7.2),
    ("tool_call", "add_to_order", 1, 10.5),
    ("tool_result", "'Added 1 x turkey...'", 1, 11.6),
    ("agent_chunk", "'Got it!'", 1, 12.7),
    ("tts_chunk", "(audio)", 2, 15.95),
    ("agent_chunk", "' Anything else?'", 1, 14.8),
    ("tts_chunk", "(audio)", 2, 18.05),
    ("agent_end", "", 1, 16.9),
    ("tts_chunk", "(audio)", 2, 20.15),
]
BYTES_TIMES = [2.4 + 0.95 * i for i in range(5)]


def emit_x(stage):
    return STAGES[stage][0] + BOX_W


def arrive_time(ev):
    _, _, st, t0 = ev
    return t0 + (X_END - emit_x(st) - CW / 2) / V


ARRIVALS = sorted(EVENTS, key=arrive_time)


def chip(ax, cx, cy, kind, alpha=1.0, w=CW, h=CH, z=3):
    if alpha <= 0:
        return
    ec, fc, tc = STYLE[kind]
    box(ax, cx - w / 2, cy - h / 2, w, h, "", fc=fc, ec=ec, alpha=alpha, lw=1.6, r=0.14).set_zorder(z)
    ax.text(cx, cy, kind, ha="center", va="center", fontsize=13, color=tc, alpha=alpha,
            fontweight="bold", family=MONO, zorder=z + 0.1)


def draw(fig, t):
    ax = stage(fig, "Inside the Sandwich project")

    # ---- rule / legend ----
    ra = fade(t, 9.5, 0.6)
    if ra > 0:
        ax.text(8.0, 6.35, "Rule: every stage passes every event on, and adds its own", ha="center",
                va="center", fontsize=16, color=INK, alpha=ra, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.4", fc=PINK_BG, ec=PINK, lw=1.4, alpha=ra))

    # ---- belt ----
    ba = fade(t, 0.0, 0.5)
    ax.add_patch(plt.Rectangle((0.4, BELT_Y - BELT_H / 2), X_END - 0.4, BELT_H, fc=SLATE_BG, ec=GRID,
                               lw=1.2, alpha=ba, zorder=1))
    off = (t * V) % 0.8
    for i in range(22):
        x = 0.4 + off + i * 0.8
        if x < X_END - 0.05:
            ax.plot([x, x], [BELT_Y - BELT_H / 2 + 0.06, BELT_Y - BELT_H / 2 + 0.16], color=GRID, lw=1.5,
                    alpha=ba, zorder=1.5)
            ax.plot([x, x], [BELT_Y + BELT_H / 2 - 0.16, BELT_Y + BELT_H / 2 - 0.06], color=GRID, lw=1.5,
                    alpha=ba, zorder=1.5)
    ax.text(0.4, BELT_Y + 0.98, "audio in", ha="left", va="center", fontsize=13, color=TEAL,
            alpha=fade(t, 2.2), fontweight="bold")

    # ---- stage boxes (drawn above chips, so chips pass "through" them) ----
    for i, (x, code, role, col, bg) in enumerate(STAGES):
        a = fade(t, 0.3 + 0.35 * i)
        if a <= 0:
            continue
        # flash when this stage emits an event
        fl = 0.0
        for kind, _, st, t0 in EVENTS:
            if st == i:
                fl = max(fl, prog(t, t0 - 0.35, t0 - 0.1) * (1 - prog(t, t0 + 0.2, t0 + 0.6)))
        if fl > 0:
            box(ax, x - 0.12, BELT_Y - BOX_H / 2 - 0.12, BOX_W + 0.24, BOX_H + 0.24, "", fc="none", ec=col, lw=5,
                alpha=0.35 * fl * a).set_zorder(4)
        box(ax, x, BELT_Y - BOX_H / 2, BOX_W, BOX_H, "", fc=bg, ec=col, alpha=a, lw=2.2).set_zorder(5)
        ax.text(x + BOX_W / 2, BELT_Y + 0.25, code, ha="center", va="center", fontsize=14, color=col,
                fontweight="bold", family=MONO, alpha=a, zorder=6)
        ax.text(x + BOX_W / 2, BELT_Y - 0.3, role, ha="center", va="center", fontsize=14, color=INK,
                alpha=a, zorder=6)

    # ---- audio bytes into _stt_stream ----
    for tb in BYTES_TIMES:
        if t >= tb:
            x = 0.9 + 1.1 * (t - tb)
            if x < STAGES[0][0] + 0.6:
                chip(ax, x, BELT_Y, "bytes", alpha=fade(t, tb, 0.3), w=0.95)

    # ---- event chips riding the belt ----
    for ev in EVENTS:
        kind, _, st, t0 = ev
        if t < t0:
            continue
        x = emit_x(st) - CW / 2 + 0.1 + V * (t - t0)       # starts just inside the stage box
        if x > X_END + 0.2:
            continue
        a = fade(t, t0, 0.15) * (1 - prog(x, X_END - CW / 2 - 0.1, X_END + 0.1))
        chip(ax, x, BELT_Y, kind, alpha=a)

    # ---- browser log ----
    pa = fade(t, 0.9)
    if pa > 0:
        box(ax, 0.4, 0.25, 15.2, 3.25, "", fc=PAPER, ec=INK, alpha=pa, lw=1.8, r=0.2)
        ax.text(0.75, 3.13, "browser", ha="left", va="center", fontsize=16, color=INK, fontweight="bold", alpha=pa)
        ax.text(2.45, 3.13, "(receives every event, in order)", ha="left", va="center", fontsize=13,
                color=MUTED, alpha=pa)
        arrow(ax, X_END - 0.1, BELT_Y - BELT_H / 2 - 0.05, X_END - 0.1, 3.5, color=INK, alpha=pa, lw=2)
    for n, ev in enumerate(ARRIVALS):
        ta = arrive_time(ev)
        if t < ta:
            continue
        kind, payload, _, _ = ev
        col, row = divmod(n, 6)
        x0 = 0.75 + col * 7.5
        y = 2.65 - row * 0.4
        a = fade(t, ta, 0.3)
        chip(ax, x0 + 1.0, y, kind, alpha=a, h=0.36)
        if payload:
            ax.text(x0 + 2.2, y, payload, ha="left", va="center", fontsize=13, color=INK, alpha=a)

    captions(fig, t, [
        (0.0, "The whole project is three stages on one belt"),
        (3.5, "LISTEN turns audio bytes into text events"),
        (9.0, "THINK calls tools and writes the reply, piece by piece"),
        (15.0, "SPEAK turns reply text into audio events"),
        (21.5, "Every stage passes all events along, so the browser sees everything"),
    ])


if __name__ == "__main__":
    for e in ARRIVALS:
        print(f"{e[0]:12s} emit {e[3]:5.2f}  arrive {arrive_time(e):5.2f}")
    render(NAME, DUR, draw, title="Inside the Sandwich project",
           subtitle="Events moving through three stages", accent=VIOLET)
