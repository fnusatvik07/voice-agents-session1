"""Big, readable diagrams for notebooks 3 and 4 ("build it step by step").

Every diagram uses large text that fills its boxes, so it stays readable when the
notebook shrinks the picture. Run:  uv run python scripts/make_build_diagrams.py
Writes assets/diagrams/b_*.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "assets" / "diagrams"
INK, MUTED, OFF, OFF_TXT = "#15151A", "#6B6B76", "#E9E9EE", "#A3A3AD"
LISTEN, THINK, SPEAK, S2S = "#1F78C8", "#4C8A00", "#E0561B", "#7A4FD0"
FILL = {LISTEN: "#E3F0FB", THINK: "#EAF4DC", SPEAK: "#FCE8DE", INK: "#F1F1F4", S2S: "#EEE7FB"}
BG, PANEL, BELT, SUFFIX = "white", "#F7F7F9", "#C9C9D1", ""
plt.rcParams.update({"font.family": ["Poppins", "DejaVu Sans"]})
MONO = "Menlo"
K = 1.4   # text scale: big text that fills the boxes


def canvas(w, h):
    fig = plt.figure(figsize=(w, h), dpi=110, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def node(ax, x, y, w, h, title, sub="", note="", color=None, on=True, title_size=26):
    color = color or INK
    ec, fc, tc = (color, FILL.get(color, "#F1F1F4"), color) if on else (OFF_TXT, OFF, OFF_TXT)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.18",
                                fc=fc, ec=ec, lw=3.2 if on else 1.6))
    lines = [(title, title_size, "bold", None)]
    if sub:
        lines.append((sub, 17, "normal", MONO))
    if note:
        lines.append((note, 16, "normal", None))
    gap = {26: 0.46 * K, 17: 0.36 * K, 16: 0.34 * K}
    total = sum(gap.get(s, K * s / 56) for _, s, _, _ in lines)
    cy = y + h / 2 + total / 2
    for text, size, weight, fam in lines:
        step = gap.get(size, K * size / 56)
        cy -= step / 2
        ax.text(x + w / 2, cy, text, ha="center", va="center", fontsize=K * size, fontweight=weight,
                color=tc if (weight == "bold" or fam) else (INK if on else OFF_TXT),
                family=fam or plt.rcParams["font.family"])
        cy -= step / 2


def arrow(ax, x1, y1, x2, y2, label="", on=True, color=None, both=False, label_dy=0.32):
    color = color or INK
    c = color if on else OFF_TXT
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<|-|>" if both else "-|>",
                                 mutation_scale=30, lw=3, color=c))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + label_dy, label, ha="center", va="bottom",
                fontsize=K * 15, color=c if on else OFF_TXT, family=MONO)


def save(fig, name):
    fig.savefig(OUT / (name.replace(".png", SUFFIX + ".png")), dpi=110, facecolor=BG)
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------------------- the map
STAGES = [("LISTEN", "_stt_stream", "AssemblyAI", LISTEN),
          ("THINK", "_agent_stream", "LLM + tools", THINK),
          ("SPEAK", "_tts_stream", "Cartesia", SPEAK)]


def project_map_clean(name, lit=("LISTEN", "THINK", "SPEAK"), bracket=False, caption=""):
    """Customer → LISTEN → THINK → SPEAK → Speaker, with the parts in `lit` highlighted."""
    W = 19
    H = 5.6 if bracket else 4.7
    fig, ax = canvas(W, H)
    y, h, bw = 1.0, 2.6, 3.4
    mid = y + h / 2
    on = {k: k in lit for k in ("LISTEN", "THINK", "SPEAK")}
    node(ax, 0.2, y + 0.4, 2.3, h - 0.8, "Caller", note="talks", on=on["LISTEN"], title_size=22)
    xs = [3.6, 8.1, 12.6]
    for (title, fn, svc, col), x in zip(STAGES, xs):
        node(ax, x, y, bw, h, title, fn, svc, col, on=on[title])
    node(ax, 16.6, y + 0.4, 2.3, h - 0.8, "Speaker", note="plays", on=on["SPEAK"], title_size=20)
    links = [(2.4, 3.6, "audio", LISTEN, on["LISTEN"]), (7.0, 8.1, "text", THINK, on["THINK"]),
             (11.5, 12.6, "text", SPEAK, on["SPEAK"]), (16.0, 16.6, "", SPEAK, on["SPEAK"])]
    for x1, x2, lab, col, o in links:
        arrow(ax, x1 + 0.05, mid, x2 - 0.05, mid, "", o, col)
        ax.text((x1 + x2) / 2, mid - 0.32, lab, ha="center", va="top", fontsize=K * 15, family=MONO,
                color=col if o else OFF_TXT)
    if bracket:
        ax.plot([3.6, 3.6, 16.0, 16.0], [y + h + 0.25, y + h + 0.55, y + h + 0.55, y + h + 0.25], color=INK, lw=2.2)
        ax.text(9.8, y + h + 0.7, "pipeline  =  LISTEN  |  THINK  |  SPEAK", ha="center", va="bottom",
                fontsize=K * 20, fontweight="bold", color=INK, family=MONO)
    if caption:
        ax.text(W / 2, 0.42, caption, ha="center", va="center", fontsize=K * 18, color=MUTED)
    save(fig, name)


# ---------------------------------------------------------------------------- one stage
def stage_rules():
    W, H = 18, 6.2
    fig, ax = canvas(W, H)
    node(ax, 0.3, 2.2, 3.6, 1.8, "events in", "from the left", color=INK, title_size=22)
    node(ax, 14.1, 2.2, 3.6, 1.8, "events out", "to the right", color=INK, title_size=22)
    ax.add_patch(FancyBboxPatch((5.0, 0.6), 8.0, 5.0, boxstyle="round,pad=0,rounding_size=0.2",
                                fc=PANEL, ec=INK, lw=3))
    ax.text(9.0, 5.05, "one stage  (an async generator)", ha="center", fontsize=K * 22, fontweight="bold", color=INK)
    rules = [("1", "pass every event on", "yield event", LISTEN),
             ("2", "react to the one you care about", 'if event.type == "stt_output":', THINK),
             ("3", "add the new events you make", "yield AgentChunkEvent(...)", SPEAK)]
    for i, (n, text, code, col) in enumerate(rules):
        yy = 3.95 - i * 1.15
        ax.text(5.5, yy, n, fontsize=K * 30, fontweight="bold", color=col, va="center")
        ax.text(6.2, yy + 0.18, text, fontsize=K * 20, color=INK, va="center")
        ax.text(6.2, yy - 0.3, code, fontsize=K * 16, color=col, va="center", family=MONO)
    arrow(ax, 3.95, 3.1, 4.95, 3.1)
    arrow(ax, 13.05, 3.1, 14.05, 3.1)
    save(fig, "b_stage_rules.png")


# ---------------------------------------------------------------------------- what moves on the belt
def belt_events():
    W, H = 18, 4.4
    fig, ax = canvas(W, H)
    evs = [("stt_chunk", "'Can I get a'", LISTEN), ("stt_output", "'...turkey sandwich?'", LISTEN),
           ("tool_call", "add_to_order(...)", THINK), ("agent_chunk", "'Got it.'", THINK),
           ("agent_end", "", THINK), ("tts_chunk", "0.1 s of audio", SPEAK)]
    x = 0.3
    ax.plot([0.2, W - 0.2], [1.25, 1.25], color=BELT, lw=6, solid_capstyle="round")
    for name, ex, col in evs:
        w = 2.85
        node(ax, x, 1.55, w, 1.75, name, note="", color=col, title_size=16)
        if ex:
            ax.text(x + w / 2, 2.05, ex, ha="center", va="center", fontsize=K * 12.5, color=INK, family=MONO)
        x += w + 0.08
    ax.text(W / 2, 3.75, "Each message has a label (its type) that says what it is", ha="center", fontsize=K * 20,
            fontweight="bold", color=INK)
    ax.text(W / 2, 0.55, "blue = made by LISTEN     green = made by THINK     orange = made by SPEAK",
            ha="center", fontsize=K * 17, color=MUTED)
    save(fig, "b_belt_events.png")


# ---------------------------------------------------------------------------- server (notebook 4)
def server_map(name="b_server_map.png", lit_server=True):
    W, H = 18, 5.6
    fig, ax = canvas(W, H)
    node(ax, 0.3, 1.3, 3.6, 3.0, "Browser", note="mic + speaker", color=INK, title_size=24)
    ax.add_patch(FancyBboxPatch((7.4, 0.6), 10.3, 4.4, boxstyle="round,pad=0,rounding_size=0.2",
                                fc=PANEL, ec=INK, lw=3))
    ax.text(12.55, 4.45, "The server   (agent_studio/server.py)", ha="center", fontsize=K * 20, fontweight="bold", color=INK)
    for (title, fn, svc, col), x in zip(STAGES, [7.8, 11.15, 14.5]):
        node(ax, x, 1.2, 2.9, 2.6, title, fn, "", col, title_size=22)
    for x in (10.7, 14.05):
        arrow(ax, x, 2.5, x + 0.45, 2.5)
    arrow(ax, 3.95, 3.35, 7.35, 3.35, "audio packets", color=LISTEN)
    arrow(ax, 7.35, 2.0, 3.95, 2.0, "", color=SPEAK)
    ax.text(5.65, 1.68, "events (JSON)", ha="center", va="top", fontsize=K * 15, family=MONO, color=SPEAK)
    ax.text(5.65, 4.85, "WebSocket", ha="center", fontsize=K * 20, fontweight="bold", color=INK)
    ax.text(5.65, 4.4, "the line stays open", ha="center", fontsize=K * 15, color=MUTED)
    save(fig, name)


def server_steps():
    W, H = 18, 3.4
    fig, ax = canvas(W, H)
    steps = [("Step 1 · Echo", "text in → text out", "step1_echo.py", LISTEN),
             ("Step 2 · Audio", "bytes in → count", "step2_audio.py", THINK),
             ("Step 3 · Agent", "bytes in → pipeline → events", "step3_agent.py", SPEAK)]
    for i, (t, sub, f, col) in enumerate(steps):
        x = 0.3 + i * 6.0
        node(ax, x, 0.5, 5.4, 2.4, t, f, sub, col, title_size=24)
        if i < 2:
            arrow(ax, x + 5.45, 1.7, x + 5.95, 1.7)
    save(fig, "b_server_steps.png")


def all_diagrams():
    project_map_clean("b_map_all.png", caption="Every voice agent: three stages on one belt")
    project_map_clean("b_map_listen.png", ("LISTEN",), caption="We are building LISTEN: audio in, text out")
    project_map_clean("b_map_think.png", ("THINK",), caption="We are building THINK: text in, reply text and tool calls out")
    project_map_clean("b_map_speak.png", ("SPEAK",), caption="We are building SPEAK: reply text in, audio out")
    project_map_clean("b_map_pipe.png", bracket=True, caption="Now we join the three stages into one pipeline")
    stage_rules()
    belt_events()
    server_map()
    server_steps()


def dark():
    """The same diagrams for the dark slides: *_dark.png"""
    global INK, MUTED, OFF, OFF_TXT, LISTEN, THINK, SPEAK, BG, PANEL, BELT, SUFFIX
    INK, MUTED, OFF, OFF_TXT = "#F2F0EA", "#9A9AA6", "#1C1C22", "#55555F"
    LISTEN, THINK, SPEAK = "#3DA5FF", "#A6E22E", "#FF6B2C"
    BG, PANEL, BELT, SUFFIX = "#0E0E11", "#15151A", "#2E2E36", "_dark"
    FILL.clear()
    FILL.update({LISTEN: "#0F2538", THINK: "#1E2810", SPEAK: "#36190C", INK: "#1A1A20"})
    STAGES[:] = [(t, f, s, {0: LISTEN, 1: THINK, 2: SPEAK}[i]) for i, (t, f, s, _) in enumerate(STAGES)]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    all_diagrams()
    dark()
    all_diagrams()
