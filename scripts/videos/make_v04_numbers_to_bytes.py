"""v04 - From numbers to bytes: 1375 -> 16 bits -> 2 bytes [95, 5] -> PCM16 byte stream."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,F403
import numpy as np

NAME = "v04_numbers_to_bytes"
DUR = 24.0

VAL = 1375
BITS = format(VAL, "016b")                       # 00000101 01011111
HI, LO = VAL >> 8, VAL & 0xFF                     # 5, 95
assert (BITS, HI, LO) == ("0000010101011111", 5, 95)

NUMS = (8000 * np.sin(2 * np.pi * 440 * np.arange(6) / 16000)).astype(np.int16)
PAIRS = [list(int(v).to_bytes(2, "little", signed=True)) for v in NUMS]   # [0,0], [95,5], ...
assert PAIRS[1] == [95, 5]

# ---- phase A geometry (bits) ---------------------------------------------------------------
BW, BS, GAP = 0.62, 0.7, 0.55
ROW_W = 16 * BS - (BS - BW) + GAP
BX0 = (W - ROW_W) / 2
BY = 3.05                                          # bottom of the bit boxes
T_SWAP0, T_SWAP1 = 10.9, 12.4
T_A_OUT = 14.2                                    # phase A fades out
T_B = 15.0                                        # phase B starts


def bit_x(i):
    return BX0 + i * BS + (GAP if i >= 8 else 0)


def group_center(g):
    return (bit_x(8 * g) + bit_x(8 * g + 7) + BW) / 2


def phase_a(ax, t):
    aa = 1 - prog(t, T_A_OUT, T_A_OUT + 0.7)
    if aa <= 0:
        return
    # the number
    ax.text(W / 2, 6.25, "measurement #2", ha="center", va="center", fontsize=15, color=MUTED, alpha=aa * fade(t, 0))
    ax.text(W / 2, 5.35, f"{VAL}", ha="center", va="center", fontsize=48, fontweight="bold", color=INK,
            alpha=aa * fade(t, 0, 0.5))
    a16 = fade(t, 9.5) * aa
    if a16 > 0:
        ax.text(W / 2 + 1.55, 5.35, "needs 16 bits = 2 bytes", ha="left", va="center", fontsize=17,
                fontweight="bold", color=AMBER, alpha=a16)
    aar = fade(t, 1.2) * aa * (1 - prog(t, T_SWAP0 - 0.5, T_SWAP0))
    arrow(ax, W / 2, 4.75, W / 2, BY + BW + 0.35, color=MUTED, alpha=aar, lw=2)
    ax.text(W / 2 + 0.25, 4.3, "in bits", ha="left", va="center", fontsize=14, color=MUTED, alpha=aar)

    # swap progress: group 0 (high byte, 5) and group 1 (low byte, 95) trade places
    sp = prog(t, T_SWAP0, T_SWAP1)
    shift = group_center(1) - group_center(0)
    for g in range(2):
        dx = (shift if g == 0 else -shift) * sp
        dy = (0.8 if g == 0 else -0.8) * math.sin(math.pi * sp)
        for j in range(8):
            i = 8 * g + j
            a = fade(t, 1.5 + i * 0.19, 0.25) * aa
            if a <= 0:
                continue
            b = BITS[i]
            x = bit_x(i) + dx
            y = BY + dy
            box(ax, x, y, BW, BW, b, fc=AMBER_BG if b == "1" else CARD, ec=AMBER if b == "1" else MUTED,
                color=INK, size=19, alpha=a, lw=1.8, r=0.08)
        # bracket + labels for this group
        ab = fade(t, 5.6 + 0.4 * g) * aa * (1 - prog(t, T_SWAP0 - 0.4, T_SWAP0) + prog(t, T_SWAP1, T_SWAP1 + 0.4))
        if ab > 0:
            gx0 = bit_x(8 * g) + dx
            gx1 = bit_x(8 * g + 7) + BW + dx
            yb = BY - 0.22
            ax.plot([gx0, gx0, gx1, gx1], [yb + 0.12, yb, yb, yb + 0.12], color=INK, lw=1.8, alpha=ab)
            ax.text((gx0 + gx1) / 2, yb - 0.38, "byte", ha="center", va="center", fontsize=15, color=MUTED,
                    alpha=ab)
            v = HI if g == 0 else LO
            ax.text((gx0 + gx1) / 2, yb - 0.95, f"= {v}", ha="center", va="center", fontsize=24,
                    fontweight="bold", color=AMBER, alpha=ab)

    # byte range note
    an = fade(t, 6.8) * aa * (1 - prog(t, T_SWAP0 - 0.4, T_SWAP0))
    if an > 0:
        ax.text(W / 2, 0.45, "one byte = 8 bits:  00000000 = 0  ...  11111111 = 255", ha="center", va="center",
                fontsize=15, color=MUTED, alpha=an)
    # storage order
    ast = fade(t, T_SWAP1 + 0.1) * aa
    if ast > 0:
        ax.text(W / 2, 0.45, f"stored as  [{LO}, {HI}]   (small half first)", ha="center", va="center",
                fontsize=19, fontweight="bold", color=INK, alpha=ast)


# ---- phase B geometry (byte stream) ---------------------------------------------------------
SB_W, SB_S = 1.0, 1.13
SB_X0 = 0.75
SB_Y = 2.85
CHIP_Y = 4.75


def phase_b(ax, t):
    if t < T_B:
        return
    ab = fade(t, T_B, 0.5)
    ax.text(W / 2, 6.3, "PCM16:  every number is stored as 2 bytes", ha="center", va="center", fontsize=18,
            fontweight="bold", color=AMBER, alpha=ab)
    ax.text(SB_X0, 5.6, "numbers", ha="left", va="center", fontsize=14, color=MUTED, alpha=ab)
    ax.text(SB_X0, SB_Y - 0.38, "bytes, one after another", ha="left", va="center", fontsize=14, color=MUTED,
            alpha=fade(t, T_B + 0.6))
    # empty strip slots
    for j in range(12):
        box(ax, SB_X0 + j * SB_S, SB_Y, SB_W, 0.72, "", fc=SLATE_BG, ec=GRID, lw=1.2,
            alpha=fade(t, T_B + 0.3), r=0.08)
    ax.text(SB_X0 + 12 * SB_S + 0.45, SB_Y + 0.36, "...", ha="center", va="center", fontsize=20, color=MUTED,
            alpha=fade(t, T_B + 0.3))

    for i, (v, pair) in enumerate(zip(NUMS, PAIRS)):
        t0 = T_B + 0.6 + i * 0.5           # chip appears
        t1 = T_B + 1.6 + i * 0.5           # bytes start falling
        ac = fade(t, t0, 0.3)
        if ac <= 0:
            continue
        cx = SB_X0 + (2 * i) * SB_S + (SB_S + SB_W) / 2
        box(ax, cx - 0.95, CHIP_Y, 1.9, 0.62, f"{int(v)}", fc=CARD, ec=INK, color=INK, size=16, alpha=ac,
            lw=1.6, r=0.12)
        p = prog(t, t1, t1 + 0.7)
        if p > 0:
            for k in range(2):
                bx = SB_X0 + (2 * i + k) * SB_S
                y = lerp(CHIP_Y - 0.85, SB_Y, p)
                box(ax, bx, y, SB_W, 0.72, f"{pair[k]}", fc=AMBER_BG, ec=AMBER, color=INK, size=16,
                    alpha=min(1, p * 3), lw=1.6, r=0.08)
    ax.text(SB_X0 + 12 * SB_S + 0.45, CHIP_Y + 0.31, "...", ha="center", va="center", fontsize=20, color=MUTED,
            alpha=fade(t, T_B + 3.1))

    a1 = fade(t, 18.2, 0.5)
    if a1 > 0:
        ax.text(W / 2, 1.55, "16,000 numbers × 2 bytes  =  32,000 bytes every second", ha="center",
                va="center", fontsize=20, fontweight="bold", color=INK, alpha=a1)
    a2 = fade(t, 20.6, 0.5)
    if a2 > 0:
        ax.text(W / 2, 0.6, "1 minute  ≈  1.9 MB", ha="center", va="center", fontsize=20, fontweight="bold",
                color=AMBER, alpha=a2)


def draw(fig, t):
    ax = stage(fig, "From numbers to bytes")
    phase_a(ax, t)
    phase_b(ax, t)
    captions(fig, t, [
        (0.0, "Computers only store 0s and 1s (bits)"),
        (5.5, "8 bits = 1 byte; one byte counts 0 to 255"),
        (9.5, "One measurement needs 16 bits = 2 bytes"),
        (13.6, "This format is called PCM16"),
        (18.2, "1 second of voice = 32,000 bytes"),
    ])


if __name__ == "__main__":
    render(NAME, DUR, draw, title="From numbers to bytes", subtitle="How one measurement is stored", accent=AMBER)
