"""All explanatory diagrams for notebooks 2-4, in one consistent style.

    uv run python scripts/make_diagrams.py
Colours: LISTEN = teal, THINK = violet, SPEAK = amber, one-model = pink, people/browser = slate.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "assets" / "diagrams"
plt.rcParams.update({"font.family": "DejaVu Sans"})

SLATE, MUTED = "#0F172A", "#475569"
C = {  # (fill, edge)
    "listen": ("#CCFBF1", "#0F766E"),
    "think": ("#EDE9FE", "#6D28D9"),
    "speak": ("#FEF3C7", "#B45309"),
    "s2s": ("#FCE7F3", "#BE185D"),
    "person": ("#E2E8F0", "#334155"),
    "plain": ("#FFFFFF", "#334155"),
    "note": ("#F8FAFC", "#CBD5E1"),
}


def canvas(w, h, title, subtitle=None):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.text(0.35, h - 0.45, title, fontsize=19, fontweight="bold", color=SLATE, va="top")
    if subtitle:
        ax.text(0.35, h - 0.98, subtitle, fontsize=11.5, color=MUTED, va="top")
    return fig, ax


def card(ax, x, y, w, h, title, body="", kind="plain", ts=13, bs=10.5, lw=2, dashed=False, align="center"):
    fc, ec = C[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=lw,
                                ls="--" if dashed else "-"))
    tx = x + w / 2 if align == "center" else x + 0.18
    if body:
        ax.text(tx, y + h - 0.28, title, ha=align, va="top", fontsize=ts, fontweight="bold", color=ec if kind not in ("plain", "note") else SLATE)
        ax.text(tx, y + h - 0.28 - ts / 38, body, ha=align, va="top", fontsize=bs, color=SLATE, linespacing=1.45)
    else:
        ax.text(tx, y + h / 2, title, ha=align, va="center", fontsize=ts, fontweight="bold", color=ec if kind not in ("plain", "note") else SLATE)


def arrow(ax, x1, y1, x2, y2, label="", color=SLATE, lw=2.2, ls="-", lx=None, ly=None, fs=10.5, rad=0.0, both=False):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<|-|>" if both else "-|>", mutation_scale=18,
                                 color=color, lw=lw, ls=ls, connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2 + 0.22, label,
                ha="center", va="bottom", fontsize=fs, color=color, fontweight="bold")


def save(fig, name):
    fig.savefig(OUT / name, dpi=170, facecolor="white")
    plt.close(fig)
    print("wrote", name)


# =========================================================== NOTEBOOK 2
def d20_what_is_agent():
    fig, ax = canvas(15, 7.6, "What is a voice agent?",
                     "A program you TALK to. It listens, thinks (and can take actions), then talks back.")
    card(ax, 0.4, 3.0, 2.3, 2.2, "CUSTOMER", "speaks into a\nmicrophone and\nlistens to a speaker", "person", bs=10)
    ax.add_patch(FancyBboxPatch((3.6, 1.75), 11.0, 4.45, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#FAFAFA", ec="#94A3B8", lw=1.5, ls="--"))
    ax.text(3.85, 5.85, "THE VOICE AGENT", fontsize=12, fontweight="bold", color=MUTED)
    card(ax, 4.0, 3.25, 2.9, 2.2, "1  LISTEN", "turns voice into words\n\nin:  audio\nout: text", "listen")
    card(ax, 7.85, 3.25, 2.9, 2.2, "2  THINK", "decides what to do\nand what to say\n\nin:  text\nout: text (+ actions)", "think")
    card(ax, 11.7, 3.25, 2.6, 2.2, "3  SPEAK", "turns words into voice\n\nin:  text\nout: audio", "speak")
    arrow(ax, 6.9, 4.35, 7.85, 4.35)
    arrow(ax, 10.75, 4.35, 11.7, 4.35)
    card(ax, 7.85, 2.0, 2.9, 0.8, "TOOLS: add_to_order, ...", kind="note", ts=10)
    arrow(ax, 9.3, 3.25, 9.3, 2.82, both=True, lw=1.6)
    arrow(ax, 2.7, 4.6, 4.0, 4.6, "voice in", color="#0F766E", ly=4.7)
    # voice out: from SPEAK, down under the agent box, back to the customer
    ax.plot([13.0, 13.0, 1.55], [3.25, 1.35, 1.35], color="#B45309", lw=2.2)
    arrow(ax, 1.55, 1.35, 1.55, 3.0, color="#B45309")
    ax.text(7.3, 1.45, "voice out", ha="center", fontsize=10.5, color="#B45309", fontweight="bold")
    ax.text(0.4, 0.55, "Example:", fontsize=11, fontweight="bold", color=SLATE)
    ax.text(1.55, 0.55, 'customer says "Can I get a turkey sandwich?"  →  LISTEN writes it down  →  THINK calls add_to_order and decides to say "Got it! Anything else?"  →  SPEAK says it',
            fontsize=10, color=MUTED)
    save(fig, "20_what_is_a_voice_agent.png")


def d21_turn_timeline():
    fig, ax = canvas(15, 5.6, "One turn of a conversation, over time",
                     "Example timings. The gap between the customer stopping and the agent starting is what the customer feels.")
    x0, s = 2.4, 1.95  # x of t=0, inches per second
    def X(t): return x0 + t * s
    ax.text(0.4, 3.55, "CUSTOMER", fontsize=12, fontweight="bold", color=SLATE, va="center")
    ax.text(0.4, 2.15, "AGENT", fontsize=12, fontweight="bold", color=SLATE, va="center")
    ax.add_patch(Rectangle((X(0), 3.25), 2.6 * s, 0.6, fc=C["person"][0], ec=C["person"][1], lw=1.5))
    ax.text(X(1.3), 3.55, 'speaking: "Can I get a turkey sandwich?"', ha="center", va="center", fontsize=10.5, color=SLATE)
    ax.text(X(4.6), 3.55, "(quiet, waiting...)", ha="center", va="center", fontsize=10.5, color=MUTED, style="italic")
    segs = [(0, 2.6, "listen", "listening"), (2.6, 3.2, "listen", "sure you\nfinished?"), (3.2, 4.1, "think", "thinking"), (4.1, 6.3, "speak", 'speaking: "Got it! Anything else?"')]
    for a, b, k, lab in segs:
        ax.add_patch(Rectangle((X(a), 1.85), (b - a) * s, 0.6, fc=C[k][0], ec=C[k][1], lw=1.5, hatch="//" if lab.startswith("sure") else None))
        ax.text(X((a + b) / 2), 2.15, lab, ha="center", va="center", fontsize=9.5 if "\n" in lab else 10.5, color=C[k][1], fontweight="bold")
    # latency bracket
    ax.plot([X(2.6), X(2.6)], [1.6, 4.0], color="#DC2626", lw=1.2, ls=":")
    ax.plot([X(4.1), X(4.1)], [1.6, 4.0], color="#DC2626", lw=1.2, ls=":")
    arrow(ax, X(2.6), 1.35, X(4.1), 1.35, both=True, color="#DC2626", lw=1.8)
    ax.text(X(3.35), 0.75, "the customer WAITS here (latency)\nunder ~1 second feels natural", ha="center", fontsize=10.5, color="#DC2626", fontweight="bold")
    # axis
    for t in range(7):
        ax.plot([X(t), X(t)], [4.15, 4.25], color=MUTED); ax.text(X(t), 4.33, f"{t}s", ha="center", fontsize=9, color=MUTED)
    ax.plot([X(0), X(6.5)], [4.2, 4.2], color=MUTED, lw=1)
    save(fig, "21_turn_timeline.png")


def d22_two_ways():
    fig, ax = canvas(15, 7.0, "Two ways to build a voice agent", "Same job (audio in, audio out), wired differently.")
    ax.text(0.4, 5.4, "WAY 1   ·   THE SANDWICH   (three separate services)", fontsize=13, fontweight="bold", color=SLATE)
    card(ax, 0.4, 3.85, 1.6, 1.3, "audio", "customer's\nvoice", "person", ts=12, bs=9.5)
    card(ax, 2.6, 3.85, 2.5, 1.3, "LISTEN", "speech-to-text\nservice", "listen")
    card(ax, 6.9, 3.85, 2.5, 1.3, "THINK", "AI model (LLM)\n+ tools", "think")
    card(ax, 11.2, 3.85, 2.5, 1.3, "SPEAK", "text-to-speech\nservice", "speak")
    arrow(ax, 2.0, 4.5, 2.6, 4.5)
    arrow(ax, 5.1, 4.5, 6.9, 4.5); ax.text(6.0, 4.62, "TEXT", ha="center", fontsize=10, fontweight="bold", color=MUTED)
    ax.text(6.0, 4.05, '"Can I get a\nturkey sandwich?"', ha="center", fontsize=8.8, color=MUTED, style="italic")
    arrow(ax, 9.4, 4.5, 11.2, 4.5); ax.text(10.3, 4.62, "TEXT", ha="center", fontsize=10, fontweight="bold", color=MUTED)
    ax.text(10.3, 4.05, '"Got it!\nAnything else?"', ha="center", fontsize=8.8, color=MUTED, style="italic")
    arrow(ax, 13.7, 4.5, 14.25, 4.5); ax.text(14.35, 4.5, "audio", va="center", fontsize=11, fontweight="bold", color=SLATE)

    ax.plot([0.4, 14.6], [3.35, 3.35], color="#E2E8F0", lw=1.5)
    ax.text(0.4, 2.85, "WAY 2   ·   SPEECH-TO-SPEECH   (one model)", fontsize=13, fontweight="bold", color=SLATE)
    card(ax, 0.4, 1.0, 1.6, 1.3, "audio", "customer's\nvoice", "person", ts=12, bs=9.5)
    card(ax, 2.6, 1.0, 11.1, 1.3, "ONE AUDIO MODEL", "listens, thinks and speaks by itself, with no text in between. It can hear tone and emotion.", "s2s")
    arrow(ax, 2.0, 1.65, 2.6, 1.65)
    arrow(ax, 13.7, 1.65, 14.25, 1.65); ax.text(14.35, 1.65, "audio", va="center", fontsize=11, fontweight="bold", color=SLATE)
    save(fig, "22_two_ways.png")


def d23_wait_vs_stream():
    fig, ax = canvas(15, 6.8, "Waiting vs. streaming", "Same three jobs. The only difference is WHEN each one starts.")
    x0, s = 3.4, 2.6
    def X(t): return x0 + t * s
    blocks = [
        (5.25, "ONE AFTER ANOTHER", "each job waits for the\nprevious one to finish",
         {"listen": (0, 1.0), "think": (1.0, 1.8), "speak": (1.8, 3.2)}, 3.2),
        (2.85, "STREAMING", "SPEAK starts on the first\nsentence, THINK keeps going",
         {"listen": (0, 1.0), "think": (1.0, 2.0), "speak": (1.3, 3.5)}, 1.55),
    ]
    for top, title, sub, segs, first in blocks:
        ax.text(0.4, top + 0.05, title, fontsize=12.5, fontweight="bold", color=SLATE, va="top")
        ax.text(0.4, top - 0.45, sub, fontsize=10, color=MUTED, va="top")
        for i, k in enumerate(["listen", "think", "speak"]):
            a, b = segs[k]; y = top - 0.15 - i * 0.62
            ax.add_patch(Rectangle((X(a), y - 0.45), (b - a) * s, 0.45, fc=C[k][0], ec=C[k][1], lw=1.5))
            ax.text(X(a) + 0.12, y - 0.225, k, va="center", fontsize=10.5, color=C[k][1], fontweight="bold")
        ax.plot([X(first), X(first)], [top - 1.85, top + 0.15], color="#DC2626", lw=2)
        ax.text(X(first) + 0.1, top + 0.05, f"first sound  ({first:.1f}s)", fontsize=10.5, color="#DC2626", fontweight="bold", va="top")
    for t in range(4):
        ax.text(X(t), 0.35, f"{t}s", ha="center", fontsize=9.5, color=MUTED)
    ax.plot([X(0), X(3.6)], [0.6, 0.6], color=MUTED, lw=1)
    ax.text(X(3.75), 0.45, "(example timings)", fontsize=9.5, color=MUTED, style="italic")
    save(fig, "23_waiting_vs_streaming.png")


# =========================================================== NOTEBOOK 3
def d30_project_map():
    fig, ax = canvas(15, 7.8, "The sandwich shop project: what each file does", "Everything lives in the sandwich_agent/ folder.")
    card(ax, 0.4, 5.3, 4.4, 1.2, "events.py", "the messages the parts send each other", "plain", align="left")
    card(ax, 5.3, 5.3, 4.4, 1.2, "utils.py", "merge_async_iters: listen to 2 streams at once", "plain", align="left", bs=10)
    card(ax, 10.2, 5.3, 4.4, 1.2, "cartesia_prompts.py", "rules for writing text that SOUNDS good", "plain", align="left")
    ax.add_patch(FancyBboxPatch((0.4, 1.55), 14.2, 3.4, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#FAFAFA", ec=SLATE, lw=1.8))
    ax.text(0.65, 4.6, "main.py   the heart of the project", fontsize=12.5, fontweight="bold", color=SLATE)
    card(ax, 0.75, 2.35, 4.1, 1.85, "1  LISTEN   _stt_stream", "sends audio to AssemblyAI\nvia  assemblyai_stt.py", "listen", align="left")
    card(ax, 5.45, 2.35, 4.1, 1.85, "2  THINK   _agent_stream", "the AI agent (create_agent)\n+ tools add_to_order, confirm_order", "think", align="left", bs=10)
    card(ax, 10.15, 2.35, 4.1, 1.85, "3  SPEAK   _tts_stream", "sends text to Cartesia\nvia  cartesia_tts.py", "speak", align="left")
    arrow(ax, 4.85, 3.25, 5.45, 3.25); arrow(ax, 9.55, 3.25, 10.15, 3.25)
    ax.text(0.75, 1.8, "pipeline = LISTEN | THINK | SPEAK          @app.websocket(\"/ws\")  connects the pipeline to the browser",
            fontsize=10.5, color=SLATE, family="monospace")
    card(ax, 0.4, 0.25, 14.2, 0.95, "web/   the ready-made browser page (microphone, speaker, live transcript)", kind="note", ts=11, align="left")
    save(fig, "30_project_map.png")


def _event(ax, x, y, text, kind, w=None):
    fc, ec = C[kind]
    w = w or 0.12 * len(text) + 0.35
    ax.add_patch(FancyBboxPatch((x, y), w, 0.42, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + 0.21, text, ha="center", va="center", fontsize=8.6, color=SLATE, family="monospace")
    return w


def d31_conveyor():
    fig, ax = canvas(15, 6.2, "Events: little messages on a conveyor belt",
                     "Each part passes ALL events along and adds its own. Below each gap: only the NEW events added there.")
    ax.add_patch(Rectangle((0.3, 3.2), 14.4, 0.12, fc="#94A3B8", ec="none"))
    for x, lab, k in [(2.15, "LISTEN", "listen"), (6.65, "THINK", "think"), (11.15, "SPEAK", "speak")]:
        card(ax, x, 2.75, 1.5, 1.05, lab, kind=k, ts=12)
    groups = [
        (0.4, 1.55, "from the microphone", [("audio bytes", "person"), ("audio bytes", "person"), ("...", "person")]),
        (3.85, 2.6, "LISTEN added", [("stt_chunk  'Can I'", "listen"), ("stt_chunk  'Can I get a'", "listen"), ("stt_output 'Can I get a turkey...'", "listen")]),
        (8.35, 2.6, "THINK added", [("tool_call   add_to_order", "think"), ("tool_result 'Added 1 x ...'", "think"), ("agent_chunk 'Got it.'", "think"), ("agent_end", "think")]),
        (12.85, 1.8, "SPEAK added", [("tts_chunk (audio)", "speak"), ("tts_chunk (audio)", "speak"), ("...", "speak")]),
    ]
    for x, w, title, evs in groups:
        ax.text(x, 4.05, title, fontsize=10, fontweight="bold", color=MUTED)
        for j, (t, k) in enumerate(evs):
            _event(ax, x, 2.5 - j * 0.5, t, k, w=w)
    ax.text(0.4, 0.25, "Everything reaches the browser: the screen shows stt_* and agent_* as text, the speaker plays tts_chunk.",
            fontsize=10.5, color=SLATE)
    save(fig, "31_events_conveyor.png")


def d32_stage_rules():
    fig, ax = canvas(15, 5.4, "Every part follows the same 3 rules", "This is the whole trick. LISTEN, THINK and SPEAK are each written this way.")
    card(ax, 0.4, 0.9, 3.2, 2.6, "events IN", "stt_chunk\nstt_output\n...", "note", align="left", bs=11)
    card(ax, 4.6, 0.5, 5.6, 3.4, "ONE PART (e.g. THINK)",
         "1.  pass every event on, unchanged\n\n2.  is it an event I care about?\n     (THINK cares about stt_output)\n\n3.  if yes: do my job and add\n     NEW events to the belt", "think", align="left", bs=11.5)
    card(ax, 11.2, 0.9, 3.4, 2.6, "events OUT", "stt_chunk\nstt_output\n+ tool_call   (new)\n+ agent_chunk (new)\n+ agent_end   (new)", "note", align="left", bs=11)
    arrow(ax, 3.6, 2.2, 4.6, 2.2); arrow(ax, 10.2, 2.2, 11.2, 2.2)
    save(fig, "32_stage_rules.png")


def d33_events_timeline():
    fig, ax = canvas(15, 5.6, "One turn as events: the three parts work AT THE SAME TIME",
                     "Example timings. SPEAK starts as soon as the first sentence is ready, while THINK is still writing.")
    x0, s = 2.4, 2.0
    def X(t): return x0 + t * s
    lanes = [(3.4, "LISTEN", "listen"), (2.35, "THINK", "think"), (1.3, "SPEAK", "speak")]
    for y, lab, k in lanes:
        ax.text(0.4, y + 0.2, lab, fontsize=12, fontweight="bold", color=C[k][1], va="center")
        ax.plot([X(0), X(6)], [y + 0.2, y + 0.2], color="#E2E8F0", lw=6, solid_capstyle="round")
    def ev(t, y, lab, k, up=True):
        ax.plot(X(t), y + 0.2, "o", color=C[k][1], markersize=8)
        if lab:
            ax.text(X(t), y + (0.48 if up else -0.2), lab, ha="center", va="bottom" if up else "top", fontsize=8.8, color=C[k][1], family="monospace")
    for t in [0.4, 0.9, 1.4, 1.9]: ev(t, 3.4, "", "listen")
    ev(1.15, 3.4, "stt_chunk (partial words)", "listen")
    ev(2.6, 3.4, "stt_output", "listen")
    ev(3.1, 2.35, "tool_call", "think"); ev(3.3, 2.35, "tool_result", "think", up=False)
    for t in [3.8, 3.9, 4.0, 4.1, 4.4, 4.5, 4.6]: ev(t, 2.35, "", "think")
    ev(3.95, 2.35, "agent_chunk", "think"); ev(4.8, 2.35, "agent_end", "think", up=False)
    for t in [4.35, 4.6, 4.85, 5.1, 5.35, 5.6, 5.85]: ev(t, 1.3, "", "speak")
    ev(4.35, 1.3, "first tts_chunk", "speak", up=False)
    ax.plot([X(2.6), X(2.6)], [0.6, 4.2], color="#DC2626", ls=":", lw=1.2)
    ax.plot([X(4.35), X(4.35)], [0.6, 4.2], color="#DC2626", ls=":", lw=1.2)
    arrow(ax, X(2.6), 0.6, X(4.35), 0.6, both=True, color="#DC2626", lw=1.6)
    ax.text(X(3.47), 0.2, "customer waits", ha="center", fontsize=10.5, color="#DC2626", fontweight="bold")
    ax.text(X(0), 4.25, "customer speaking", fontsize=9.5, color=MUTED)
    ax.add_patch(Rectangle((X(0), 4.05), 2.4 * s, 0.12, fc="#94A3B8", ec="none"))
    save(fig, "33_events_timeline.png")


def d34_tool_call():
    fig, ax = canvas(15, 5.6, "How the AI uses a tool", "A turn with a tool needs TWO trips to the AI model. That's why those turns are slower.")
    y = 1.6
    card(ax, 0.3, y, 2.4, 2.2, "CUSTOMER SAID", '"Can I get a\nturkey sandwich\nwith swiss?"', "listen", bs=10.5)
    card(ax, 3.3, y, 2.5, 2.2, "AI MODEL  (trip 1)", "reads the request\n+ the tool list\n→ decides to\nuse a tool", "think", bs=10.5)
    card(ax, 6.4, y, 2.7, 2.2, "PYTHON RUNS IT", 'add_to_order(\n  item="turkey sandwich\n        with swiss",\n  quantity=1)', "plain", bs=9.8)
    card(ax, 9.7, y, 2.4, 2.2, "AI MODEL  (trip 2)", 'sees the result\n"Added 1 x turkey..."\n→ writes the reply', "think", bs=10.2)
    card(ax, 12.7, y, 2.0, 2.2, "REPLY", '"Got it!\nAnything\nelse?"', "speak", bs=10.5)
    for a, b in [(2.7, 3.3), (5.8, 6.4), (9.1, 9.7), (12.1, 12.7)]:
        arrow(ax, a, y + 1.1, b, y + 1.1)
    ax.text(7.75, 0.75, "The tool's docstring is the only manual the AI reads, so it must be clear.", ha="center", fontsize=11, color=MUTED)
    save(fig, "34_tool_call.png")


# =========================================================== NOTEBOOK 4
def d40_websocket():
    fig, ax = canvas(15, 5.8, "Why a WebSocket?", "Voice needs a line that stays open, with messages flowing both ways at any time.")
    for x, title, sub in [(0.4, "Normal web request (HTTP)", "like sending letters: ask, wait, get ONE answer, done"),
                          (7.9, "WebSocket", "like a phone call: the line stays open, both sides talk any time")]:
        ax.text(x, 4.1, title, fontsize=13.5, fontweight="bold", color=SLATE)
        ax.text(x, 3.72, sub, fontsize=10.5, color=MUTED)
        card(ax, x, 0.6, 1.8, 2.9, "BROWSER", kind="person", ts=11.5)
        card(ax, x + 4.7, 0.6, 1.8, 2.9, "SERVER", kind="plain", ts=11.5)
    for y, lab, right in [(3.0, "request", True), (2.55, "response", False), (1.55, "request", True), (1.1, "response", False)]:
        arrow(ax, 2.2 if right else 5.1, y, 5.1 if right else 2.2, y, lab, lw=1.6, fs=9, ly=y + 0.02)
    ax.text(3.65, 2.02, "(connection closes)", ha="center", fontsize=9, color=MUTED, style="italic")
    ax.add_patch(Rectangle((9.7, 0.7), 2.9, 2.7, fc="#F1F5F9", ec="#CBD5E1"))
    for i, y in enumerate([3.05, 2.62, 2.19, 1.76, 1.33, 0.9]):
        if i % 2 == 0:
            arrow(ax, 9.75, y, 12.55, y, "audio packet (100 ms)" if i == 0 else "audio packet", color=C["listen"][1], lw=1.5, fs=8.5, ly=y + 0.01)
        else:
            arrow(ax, 12.55, y, 9.75, y, "event: text / audio reply" if i == 1 else "event", color=C["speak"][1], lw=1.5, fs=8.5, ly=y + 0.01)
    save(fig, "40_http_vs_websocket.png")


def d41_server_steps():
    fig, ax = canvas(15, 5.4, "Building the server in 3 steps", "Each step adds one idea. Step 3 is a complete voice agent.")
    steps = [
        (0.4, "STEP 1 · ECHO", "plain", '"hello"', 'you said: "hello"', "learn the WebSocket"),
        (5.35, "STEP 2 · LISTEN", "listen", "audio packets\n(3,200 bytes each)", '{"seconds_heard": 1.1}', "receive voice as bytes"),
        (10.3, "STEP 3 · VOICE AGENT", "think", "audio packets", "transcript, tool calls,\nreply audio", "plug in LISTEN → THINK → SPEAK"),
    ]
    for x, title, k, inp, out, idea in steps:
        card(ax, x, 0.7, 4.3, 3.3, title, " ", k, ts=13)
        ax.text(x + 0.25, 3.15, "in:", fontsize=10.5, fontweight="bold", color=MUTED)
        ax.text(x + 0.9, 3.15, inp, fontsize=10.5, color=SLATE, va="top" if "\n" in inp else "baseline")
        ax.text(x + 0.25, 2.05, "out:", fontsize=10.5, fontweight="bold", color=MUTED)
        ax.text(x + 0.9, 2.05, out, fontsize=10.5, color=SLATE, va="top" if "\n" in out else "baseline")
        ax.text(x + 2.15, 0.95, idea, ha="center", fontsize=10.5, color=C[k][1], fontweight="bold")
    arrow(ax, 4.7, 2.35, 5.35, 2.35); arrow(ax, 9.65, 2.35, 10.3, 2.35)
    save(fig, "41_server_steps.png")


def d42_full_system():
    fig, ax = canvas(15, 7.0, "The finished system", "What happens when you talk to the agent from your browser.")
    ax.add_patch(FancyBboxPatch((0.4, 0.5), 3.4, 5.0, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#F1F5F9", ec="#334155", lw=1.5))
    ax.text(0.65, 5.15, "BROWSER", fontsize=12.5, fontweight="bold", color=SLATE)
    card(ax, 0.7, 3.55, 2.8, 1.2, "microphone", "1,600 measurements\nevery 100 ms", "person", ts=11.5, bs=9.5)
    card(ax, 0.7, 2.0, 2.8, 1.2, "speaker", "plays the reply audio", "person", ts=11.5, bs=9.5)
    card(ax, 0.7, 0.75, 2.8, 0.95, "screen: transcript", kind="person", ts=10.5)
    ax.add_patch(FancyBboxPatch((5.4, 0.5), 9.2, 5.0, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#FFFFFF", ec="#334155", lw=1.8))
    ax.text(5.65, 5.15, "SERVER   my_server/step3_agent.py", fontsize=12.5, fontweight="bold", color=SLATE)
    card(ax, 5.8, 2.6, 2.6, 1.6, "1  LISTEN", "audio → text", "listen")
    card(ax, 8.85, 2.6, 2.6, 1.6, "2  THINK", "text → reply\n+ tools", "think")
    card(ax, 11.9, 2.6, 2.4, 1.6, "3  SPEAK", "reply → audio", "speak")
    arrow(ax, 8.4, 3.4, 8.85, 3.4); arrow(ax, 11.45, 3.4, 11.9, 3.4)
    arrow(ax, 3.5, 4.15, 5.8, 3.75, "audio packets", color=C["listen"][1], lx=4.6, ly=4.15)
    arrow(ax, 13.1, 2.6, 3.5, 2.55, "reply audio + events", color=C["speak"][1], rad=-0.25, lx=8.6, ly=0.95)
    ax.text(4.6, 5.65, "one WebSocket per conversation", ha="center", fontsize=10, color=MUTED, style="italic")
    save(fig, "42_full_system.png")


if __name__ == "__main__":
    for f in [d20_what_is_agent, d21_turn_timeline, d22_two_ways, d23_wait_vs_stream, d30_project_map, d31_conveyor,
              d32_stage_rules, d33_events_timeline, d34_tool_call, d40_websocket, d41_server_steps, d42_full_system]:
        f()
