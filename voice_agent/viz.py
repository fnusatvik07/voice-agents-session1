"""Notebook helpers: play audio, draw waveforms, print event streams, latency charts."""

from __future__ import annotations

import numpy as np

COLORS = {
    "stt": "#0F766E", "llm": "#6D28D9", "tts": "#B45309", "user": "#334155", "s2s": "#BE185D",
    "stt_bg": "#CCFBF1", "llm_bg": "#EDE9FE", "tts_bg": "#FEF3C7", "s2s_bg": "#FCE7F3",
}

EVENT_STYLE = {
    "stt_chunk": ("👂", "#0F766E"), "stt_output": ("📝", "#0F766E"),
    "agent_chunk": ("🧠", "#6D28D9"), "tool_call": ("🔧", "#6D28D9"), "tool_result": ("✅", "#6D28D9"),
    "agent_end": ("🏁", "#6D28D9"), "tts_chunk": ("🔊", "#B45309"),
}


def play(pcm: bytes, rate: int, autoplay: bool = False):
    from IPython.display import Audio

    # normalize=False: keep real loudness (quiet stays quiet) and allow pure silence
    return Audio(np.frombuffer(bytes(pcm), dtype=np.int16).astype(np.float32) / 32768, rate=rate, autoplay=autoplay, normalize=False)


def plot_wave(pcm: bytes, rate: int, title: str = "", color: str = COLORS["stt"], ax=None, frame_ms: int | None = 100):
    import matplotlib.pyplot as plt

    x = np.frombuffer(bytes(pcm), dtype=np.int16) / 32768
    t = np.arange(len(x)) / rate
    if ax is None:
        _, ax = plt.subplots(figsize=(11, 2.4))
    ax.plot(t, x, color=color, lw=0.6)
    if frame_ms:
        for s in np.arange(0, t[-1], frame_ms / 1000):
            ax.axvline(s, color="#CBD5E1", lw=0.4, zorder=0)
    ax.set_xlim(0, t[-1])
    ax.set_ylim(-1, 1)
    ax.set_xlabel("seconds")
    ax.set_yticks([])
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    return ax


class EventPrinter:
    """Pretty, compact live log of pipeline events (tts_chunks are counted, not printed)."""

    def __init__(self, show_partials: bool = False):
        self.show_partials = show_partials
        self.audio_chunks = 0
        self._line_open = False

    def __call__(self, ev):
        from IPython.display import HTML, display

        if ev.type == "tts_chunk":
            self.audio_chunks += 1
            return
        if ev.type == "stt_chunk" and not self.show_partials:
            return
        if ev.type == "agent_chunk":           # collect tokens, print the reply once
            self._reply = getattr(self, "_reply", "") + ev.text
            return
        if ev.type in ("tool_call", "agent_end") and getattr(self, "_reply", "").strip():
            self._emit("agent_chunk", "🧠", "#6D28D9", f"“{self._reply.strip()}”  <span style='color:#94A3B8'>(streamed token by token)</span>")
            self._reply = ""
        icon, color = EVENT_STYLE.get(ev.type, ("•", "#334155"))
        body = getattr(ev, "transcript", None) or getattr(ev, "text", None) or ""
        if ev.type == "tool_call":
            body = f"{ev.name}({', '.join(f'{k}={v!r}' for k, v in ev.args.items())})"
        elif ev.type == "tool_result":
            body = ev.result
        elif ev.type == "agent_end":
            body = "the reply text is complete (its audio keeps streaming)"
        self._emit(ev.type, icon, color, body)

    def _emit(self, kind, icon, color, body):
        from IPython.display import HTML, display

        display(HTML(
            f"<div style='font-family:Menlo,monospace;font-size:12.5px;margin:1px 0'>"
            f"<span style='color:{color};font-weight:700;display:inline-block;width:130px'>{icon} {kind}</span>"
            f"<span>{body}</span></div>"
        ))


def latency_waterfall(turns, title: str = "Where does the time go?", ax=None, label_prefix: str = ""):
    """One horizontal bar per turn, split into the three stages, measured from end of user speech."""
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=(11, 0.9 + 0.75 * len(turns)))
    for i, t in enumerate(turns):
        L = t.latency()
        stt, llm, audio = L["stt_final_ms"] or 0, L["llm_first_token_ms"] or 0, L["first_audio_ms"] or 0
        y = len(turns) - 1 - i
        segs = [
            (0, stt, COLORS["stt_bg"], COLORS["stt"], "end-of-turn + STT"),
            (stt, max(llm - stt, 0), COLORS["llm_bg"], COLORS["llm"], "LLM → first token"),
            (llm, max(audio - llm, 0), COLORS["tts_bg"], COLORS["tts"], "TTS → first audio"),
        ]
        for x0, w, fc, ec, lab in segs:
            ax.barh(y, w, left=x0, color=fc, edgecolor=ec, lw=1.5, height=0.55, label=lab if i == 0 else None)
            if w > 250:
                ax.text(x0 + w / 2, y, f"{w:.0f}", ha="center", va="center", fontsize=9, color=ec, fontweight="bold")
        ax.text(audio + 60, y, f"{audio/1000:.2f}s", va="center", fontsize=10, fontweight="bold", color="#0F172A")
    ax.set_yticks(range(len(turns)))
    ax.set_yticklabels([f"{label_prefix}turn {i+1}" + (" [tool]" if t.tools else "") for i, t in reversed(list(enumerate(turns)))])
    ax.axvline(0, color="#0F172A", lw=1)
    ax.axvline(800, color="#16A34A", lw=1, ls="--")
    ax.text(810, -0.62, "~800 ms feels natural", color="#16A34A", fontsize=8.5, va="bottom")
    ax.set_xlabel("milliseconds after the user stopped speaking")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=24)
    worst = max((t.latency()["first_audio_ms"] or 0) for t in turns)
    ax.set_xlim(0, max(ax.get_xlim()[1] if ax.get_xlim()[1] > 1 else 0, worst * 1.15, 1200))  # never shrink a shared axis
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, fontsize=9, frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    return ax


def turns_table(turns):
    import pandas as pd

    rows = []
    for i, t in enumerate(turns, 1):
        rows.append({"turn": i, "user said": t.transcript, "agent said": t.reply,
                     "tools": ", ".join(x["name"] for x in t.tools), **t.latency()})
    return pd.DataFrame(rows).set_index("turn")
