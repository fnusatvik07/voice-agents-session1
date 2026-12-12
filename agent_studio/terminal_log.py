"""A colourful live log in the terminal: everything that travels over the WebSocket.

server.py calls these functions; nothing here changes what the agent does.
Each line:   +time  BADGE  what  details
"""
import json
import time
from array import array

# ---- colours (ANSI): a coloured badge per stage, matching the slides and the web page
R = "\033[0m"; BOLD = "\033[1m"; DIM = "\033[2m"; GREY = "\033[90m"
def badge(bg, text, fg="30"): return f"\033[{fg};48;5;{bg}m{BOLD} {text:<6} {R}"
def fg(n): return f"\033[38;5;{n}m"
BLUE, GREEN, VIOLET, ORANGE, CYAN, YELLOW, WHITE = 75, 113, 141, 209, 80, 222, 255
B = {"call": badge(255, "CALL"), "http": badge(244, "HTTP"), "in": badge(CYAN, "IN"),
     "listen": badge(BLUE, "LISTEN"), "think": badge(GREEN, "THINK"), "tool": badge(VIOLET, "TOOL"),
     "db": badge(YELLOW, "DB"), "speak": badge(ORANGE, "SPEAK"), "cost": badge(240, "TURN", "97")}
BARS = " ▁▂▃▄▅▆▇█"
LINE = "━" * 92


class CallLog:
    """One phone call's log. Voice in/out is summed up once a second so the screen stays readable."""
    calls = 0

    def __init__(self, client):
        CallLog.calls += 1
        self.n, self.start = CallLog.calls, time.time()
        self.turn, self.heard_at, self.first_voice = 0, None, False
        self.in_pieces, self.in_bytes, self.in_levels, self.in_speech = 0, 0, [], False
        self.out_pieces, self.out_bytes = 0, 0
        self.reply, self.reply_chunks = "", 0
        print(f"\n{fg(WHITE)}{LINE}{R}")
        print(f" {B['call']}  {BOLD}Call #{self.n}{R}  WebSocket {fg(CYAN)}/ws{R}  opened by {client}"
              f"   {GREY}{time.strftime('%H:%M:%S')}{R}")
        print(f"{fg(WHITE)}{LINE}{R}")

    def _t(self): return f"{GREY}+{time.time() - self.start:5.1f}s{R}"
    def line(self, b, what, detail=""): print(f" {self._t()}  {B[b]}  {what}{('  ' + detail) if detail else ''}", flush=True)

    # ---- voice coming IN from the browser (binary, 3,200 bytes = 0.1 s each)
    def voice_in(self, piece):
        a = array("h", piece); level = max((abs(x) for x in a), default=0) / 32768
        self.in_pieces += 1; self.in_bytes += len(piece); self.in_levels.append(level)
        if level > 0.03: self.in_speech = True
        if len(self.in_levels) == 10:                    # once a second, if someone is talking
            if self.in_speech:
                meter = "".join(BARS[min(8, int(l * 12))] for l in self.in_levels)
                self.line("in", f"{fg(CYAN)}voice{R}  10 pieces · 32,000 bytes  {fg(CYAN)}{meter}{R}",
                          f"{GREY}browser → server · binary · {self.in_pieces} pieces so far{R}")
            self.in_levels, self.in_speech = [], False

    # ---- every message the pipeline produces
    def event(self, ev, model):
        t = ev.type
        if t == "stt_chunk":
            self.line("listen", f"{fg(BLUE)}stt_chunk {R}", f"{DIM}“{ev.transcript}”{R}")
        elif t == "stt_output":
            self.turn += 1; self.heard_at = time.time(); self.first_voice = False
            self.reply, self.reply_chunks, self.out_pieces, self.out_bytes = "", 0, 0, 0
            self.line("listen", f"{fg(BLUE)}{BOLD}stt_output{R}", f"{BOLD}“{ev.transcript}”{R}  {GREY}← the final sentence{R}")
            self.line("think", f"{fg(GREEN)}→ LLM{R}", f"{GREY}{model} reads the sentence and decides what to do…{R}")
        elif t == "tool_call":
            args = ", ".join(f"{k}={json.dumps(v)}" for k, v in ev.args.items())
            self.line("tool", f"{fg(VIOLET)}{BOLD}tool_call {R}", f"{fg(VIOLET)}{ev.name}{R}({args})")
        elif t == "tool_result":
            self.line("tool", f"{fg(VIOLET)}tool_result{R}", f"{ev.result}")
        elif t == "agent_chunk":
            self.reply += ev.text; self.reply_chunks += 1
        elif t == "agent_end":
            import re
            text = re.sub(r"<[^>]*>", "", self.reply).strip()
            self.line("think", f"{fg(GREEN)}{BOLD}reply     {R}", f"“{text}”  {GREY}({self.reply_chunks} agent_chunk messages){R}")
        elif t == "tts_chunk":
            self.out_pieces += 1; self.out_bytes += len(ev.audio)
            if not self.first_voice and self.heard_at:
                self.first_voice = True
                self.line("speak", f"{fg(ORANGE)}{BOLD}first voice{R}",
                          f"{fg(ORANGE)}{time.time() - self.heard_at:.1f} s{R} after the final sentence  {GREY}server → browser · tts_chunk{R}")
            elif self.out_pieces % 15 == 0:
                self.line("speak", f"{fg(ORANGE)}tts_chunk {R}",
                          f"{self.out_pieces} pieces · {self.out_bytes:,} bytes · {self.out_bytes / 48000:.1f} s of voice so far")

    def database(self, order):
        lines = ", ".join(f"{l['quantity']}× {l['item']}" for l in order["lines"]) or "empty"
        self.line("db", f"{fg(YELLOW)}order #{order['number']}{R}", f"{lines}  ·  total {BOLD}${order['total']:.2f}{R}  {GREY}(table: order_items){R}")

    def turn_cost(self, c, last):
        tin, tout = c["tokens_in"] - last.get("tokens_in", 0), c["tokens_out"] - last.get("tokens_out", 0)
        print(f" {' ' * 7}  {B['cost']}  {BOLD}turn {self.turn}{R}  tokens {fg(GREEN)}{tin:,} in · {tout:,} out{R}"
              f"  ·  this call so far {BOLD}${c['total']:.4f}{R}  {GREY}(listen ${c['listen']:.4f} · think ${c['think']:.4f} · speak ${c['speak']:.4f}){R}", flush=True)

    def ended(self, c):
        print(f" {self._t()}  {B['call']}  {BOLD}Call #{self.n} ended{R}  {self.turn} turns · {self.in_pieces:,} voice pieces in · "
              f"cost {BOLD}${c['total']:.4f}{R}" if c else f" {self._t()}  {B['call']}  {BOLD}Call #{self.n} ended{R}")
        print(f"{fg(WHITE)}{LINE}{R}\n", flush=True)


def http(method, path, what):
    print(f" {GREY}{time.strftime('%H:%M:%S')}{R}  {B['http']}  {method} {fg(CYAN)}{path}{R}  {GREY}{what}{R}", flush=True)


def banner(port, model):
    print(f"\n{BOLD}🥪  Agent Studio{R}   open {fg(CYAN)}http://localhost:{port}{R}")
    print(f"{GREY}   LISTEN AssemblyAI  ·  THINK {model}  ·  SPEAK Cartesia   ·   every WebSocket message is shown below{R}\n")
