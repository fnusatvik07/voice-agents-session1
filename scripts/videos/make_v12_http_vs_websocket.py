"""v12 · Why a WebSocket? HTTP is like sending letters, a WebSocket is like a phone call."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,E402,F403

NAME = "v12_http_vs_websocket"
DUR = 22.0

# vertical layout: server on top, browser at the bottom ("audio goes up, answers come down")
TOP_Y, BOT_Y, BOX_H = 4.95, 0.85, 0.8        # bottom y of the server box / browser box
GAP_LO, GAP_HI = BOT_Y + BOX_H, TOP_Y        # the open space between them (1.65 .. 4.95)
L_X, L_W = 1.5, 5.0                          # left half boxes (HTTP)
R_X, R_W = 9.5, 5.0                          # right half boxes (WebSocket)
L_LINE = L_X + L_W / 2                       # 4.0
BAND = (10.4, 13.8)                          # the open WebSocket line
UP_X, DOWN_X = 11.0, 12.85                   # lane centres: voice up, answers down

# HTTP: (line opens, request leaves, response leaves, line closes)
CYCLES = [(0.9, 1.3, 3.2, 5.0), (6.0, 6.4, 8.3, 10.1)]
TRAVEL = 1.5

PACKET_T0, PACKET_EVERY = 12.3, 0.5
CARDS = [(13.6, "transcript", VIOLET, VIOLET_BG), (15.0, "tool_call", VIOLET, VIOLET_BG),
         (16.4, "reply audio", AMBER, AMBER_BG), (17.7, "reply audio", AMBER, AMBER_BG),
         (19.0, "reply audio", AMBER, AMBER_BG), (20.7, "transcript", VIOLET, VIOLET_BG),
         (21.4, "reply audio", AMBER, AMBER_BG)]
V = 2.2


def end_box(ax, x, y, w, label, alpha):
    if alpha <= 0:
        return
    box(ax, x, y, w, BOX_H, "", fc=SLATE_BG, ec=INK, alpha=alpha, lw=2.2).set_zorder(5)
    ax.text(x + w / 2, y + BOX_H / 2, label, ha="center", va="center", fontsize=17, color=INK, fontweight="bold",
            alpha=alpha, zorder=6)


def envelope(ax, cx, cy, label, alpha):
    if alpha <= 0:
        return
    w, h = 1.1, 0.68
    ax.add_patch(plt.Rectangle((cx - w / 2, cy - h / 2), w, h, fc=PAPER, ec=INK, lw=1.8, alpha=alpha, zorder=3))
    ax.plot([cx - w / 2, cx, cx + w / 2], [cy + h / 2, cy - 0.02, cy + h / 2], color=INK, lw=1.5, alpha=alpha, zorder=3.1)
    ax.text(cx + 0.8, cy, label, ha="left", va="center", fontsize=15, color=INK, fontweight="bold", alpha=alpha,
            zorder=3.2)


def draw(fig, t):
    ax = stage(fig, "Why a WebSocket?")

    # ---------------- left: HTTP ----------------
    la = fade(t, 0.0)
    ax.text(0.4, 6.35, "HTTP: like sending letters", fontsize=18, color=INK, fontweight="bold", va="center", alpha=la)
    end_box(ax, L_X, TOP_Y, L_W, "server", fade(t, 0.2))
    end_box(ax, L_X, BOT_Y, L_W, "browser", fade(t, 0.4))
    y1, y2 = GAP_LO, GAP_HI
    state = None
    for k, (t_open, t_req, t_resp, t_close) in enumerate(CYCLES):
        if t >= t_open:
            state = (k, t_open, t_req, t_resp, t_close)
    if state:
        k, t_open, t_req, t_resp, t_close = state
        if t < t_close:
            p = prog(t, t_open, t_open + 0.35)
            ax.plot([L_LINE, L_LINE], [y1, lerp(y1, y2, p)], color=INK, lw=3, alpha=0.75, zorder=2)
            if t_req <= t < t_req + TRAVEL + 0.1:
                q = prog(t, t_req, t_req + TRAVEL)
                a = fade(t, t_req, 0.2) * (1 - prog(t, t_req + TRAVEL - 0.15, t_req + TRAVEL + 0.1))
                envelope(ax, L_LINE, lerp(y1 + 0.5, y2 - 0.5, q), "request", a)
            if t_resp <= t < t_resp + TRAVEL + 0.1:
                q = prog(t, t_resp, t_resp + TRAVEL)
                a = fade(t, t_resp, 0.2) * (1 - prog(t, t_resp + TRAVEL - 0.15, t_resp + TRAVEL + 0.1))
                envelope(ax, L_LINE, lerp(y2 - 0.5, y1 + 0.5, q), "response", a)
        else:
            a = fade(t, t_close, 0.3)
            ax.plot([L_LINE, L_LINE], [y1, y1 + 0.55], color=INK, lw=3, alpha=0.75 * a, zorder=2)
            ax.plot([L_LINE, L_LINE], [y2 - 0.55, y2], color=INK, lw=3, alpha=0.75 * a, zorder=2)
            ax.text(L_LINE, (y1 + y2) / 2, "line closed", ha="center", va="center", fontsize=16, color=MUTED,
                    fontweight="bold", alpha=a)
    trips = sum(1 for (_, _, tr, _) in CYCLES if t >= tr + TRAVEL)
    if trips:
        ax.text(L_LINE, 0.45, f"letters so far: {trips * 2}  (a new line each time)", ha="center", va="center",
                fontsize=14, color=MUTED, alpha=la)

    # divider
    ax.plot([8.0, 8.0], [0.3, 6.5], color=GRID, lw=1.2, alpha=la)

    # ---------------- right: WebSocket ----------------
    ra = fade(t, 10.8)
    if ra > 0:
        ax.text(8.4, 6.35, "WebSocket: like a phone call", fontsize=18, color=INK, fontweight="bold", va="center",
                alpha=ra)
        end_box(ax, R_X, TOP_Y, R_W, "server", ra)
        end_box(ax, R_X, BOT_Y, R_W, "browser", fade(t, 11.0))
    p = prog(t, 11.5, 12.0)
    if p > 0:
        h = (y2 - y1) * p
        ax.add_patch(plt.Rectangle((BAND[0], y1), BAND[1] - BAND[0], h, fc=TEAL_BG, ec="none", alpha=0.6, zorder=1))
        ax.plot([BAND[0], BAND[0]], [y1, y1 + h], color=TEAL, lw=2.5, zorder=2)
        ax.plot([BAND[1], BAND[1]], [y1, y1 + h], color=TEAL, lw=2.5, zorder=2)
        ax.text(R_X + R_W / 2, 0.45, "connected: the line stays open", ha="center", va="center", fontsize=14,
                color=TEAL, fontweight="bold", alpha=fade(t, 12.0))
    # voice packets going up (browser -> server), every moment
    if t >= PACKET_T0:
        ua = fade(t, PACKET_T0, 0.4)
        ax.text(BAND[0] - 0.2, 3.55, "voice,\nevery\n100 ms", ha="right", va="center", fontsize=14, color=TEAL,
                fontweight="bold", alpha=ua, linespacing=1.2)
        arrow(ax, BAND[0] - 0.75, 1.95, BAND[0] - 0.75, 2.9, color=TEAL, alpha=ua, lw=3)
        n = int((t - PACKET_T0) / PACKET_EVERY) + 1
        for i in range(n):
            t0 = PACKET_T0 + i * PACKET_EVERY
            y = y1 - 0.3 + V * (t - t0)
            if y > y2 + 0.3:
                continue
            ax.add_patch(FancyBboxPatch((UP_X - 0.17, y - 0.17), 0.34, 0.34, boxstyle="round,pad=0,rounding_size=0.06",
                                        fc=TEAL, ec=TEAL, alpha=fade(t, t0, 0.15), zorder=3))
    # answers coming down (server -> browser), whenever ready
    if t >= CARDS[0][0]:
        da = fade(t, CARDS[0][0], 0.4)
        ax.text(BAND[1] + 0.2, 3.55, "answers,\nwhen\nready", ha="left", va="center", fontsize=14, color=AMBER,
                fontweight="bold", alpha=da, linespacing=1.2)
        arrow(ax, BAND[1] + 0.75, 2.9, BAND[1] + 0.75, 1.95, color=AMBER, alpha=da, lw=3)
    for t0, label, col, bg in CARDS:
        if t < t0:
            continue
        cy = y2 + 0.3 - V * (t - t0)
        if cy < y1 - 0.4:
            continue
        a = fade(t, t0, 0.15)
        box(ax, DOWN_X - 0.85, cy - 0.21, 1.7, 0.42, "", fc=bg, ec=col, alpha=a, lw=1.6, r=0.1).set_zorder(3)
        ax.text(DOWN_X, cy, label, ha="center", va="center", fontsize=13, color=col, fontweight="bold", alpha=a,
                zorder=3.1)

    captions(fig, t, [
        (0.0, "HTTP: one question, one answer, then hang up"),
        (6.5, "Voice needs a line that stays open"),
        (10.8, "A WebSocket is a phone call between browser and server"),
        (15.5, "Audio goes up while answers come down, at the same time"),
    ])


if __name__ == "__main__":
    render(NAME, DUR, draw, title="Why a WebSocket?", subtitle="Letters vs a phone call", accent=TEAL)
