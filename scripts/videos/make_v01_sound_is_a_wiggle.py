"""v01 - Sound is a wiggle: a speaker pushes air, a pressure wave travels to a microphone."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *  # noqa: E401,F403
import numpy as np

NAME = "v01_sound_is_a_wiggle"
DUR = 20.0

PERIOD = 2.0                 # seconds per wiggle (slowed down so the eye can follow)
WAVELEN = 4.4                # stage units per wiggle
OMEGA = 2 * math.pi / PERIOD
K = 2 * math.pi / WAVELEN
SPEED = WAVELEN / PERIOD
AMP = 0.22                   # how far each air dot moves
T_START = 1.2                # speaker starts moving

SPK_X, SPK_W = 0.6, 1.9      # speaker box
FRONT0 = SPK_X + SPK_W       # rest position of the speaker's front edge
COLS = np.linspace(3.25, 11.95, 20)
ROWS = np.linspace(4.05, 5.85, 6)
MIC_X = 12.75                # mic body left edge
SHEET0 = 13.25               # rest position of the mic's sheet
Y0, Y1 = 3.85, 6.05          # band of air


def disp(x, t):
    """Displacement of the air at position x (only where the wave has already arrived)."""
    tt = t - T_START - (x - FRONT0) / SPEED
    return np.where(tt > 0, AMP * np.sin(OMEGA * tt), 0.0)


def pressure(x, t):
    tt = t - T_START - (x - FRONT0) / SPEED
    return np.where(tt > 0, np.cos(OMEGA * tt), 0.0) * np.clip(tt / 0.25, 0, 1)


def draw(fig, t):
    ax = stage(fig, "Sound is a wiggle")
    a0 = fade(t, 0, 0.5)
    active = t > T_START

    # ---- speaker ("voice") ----------------------------------------------------------------
    front = FRONT0 + (float(disp(np.array([FRONT0]), t)[0]) if active else 0.0)
    box(ax, SPK_X, Y0 + 0.15, front - SPK_X, Y1 - Y0 - 0.3, "voice", fc=TEAL_BG, ec=TEAL, size=17, alpha=a0)
    ax.plot([front, front], [Y0 + 0.15, Y1 - 0.15], color=TEAL, lw=5, alpha=a0, solid_capstyle="round")

    # push / pull indicator under the speaker
    vel = math.cos(OMEGA * (t - T_START)) if active else 0.0
    ap = fade(t, T_START, 0.4)
    push_on, pull_on = vel > 0.15, vel < -0.15
    ax.text(1.0, 3.35, "push", ha="center", va="center", fontsize=16, fontweight="bold",
            color=TEAL if push_on else GRID, alpha=ap)
    ax.text(2.25, 3.35, "pull", ha="center", va="center", fontsize=16, fontweight="bold",
            color=AMBER if pull_on else GRID, alpha=ap)

    # ---- air dots -------------------------------------------------------------------------
    xs = COLS[None, :] + disp(COLS[None, :], t)
    dens = np.clip(0.55 + 0.45 * pressure(COLS, t), 0.15, 1.0)
    for j in range(len(COLS)):
        ax.scatter(np.full(len(ROWS), xs[0, j]), ROWS, s=46, color=TEAL, alpha=a0 * dens[j], lw=0, zorder=3)
    ax.text(7.6, 6.42, "air", ha="center", va="center", fontsize=15, color=MUTED, alpha=a0)

    # ---- microphone -----------------------------------------------------------------------
    box(ax, MIC_X, Y0 + 0.15, 2.6, Y1 - Y0 - 0.3, "", fc=SLATE_BG, ec=INK, alpha=a0)
    ax.text(MIC_X + 1.6, Y0 + 1.0, "mic", ha="center", va="center", fontsize=17, fontweight="bold",
            color=INK, alpha=a0)
    sheet = SHEET0 + float(disp(np.array([12.2]), t)[0]) * 0.9
    hi = fade(t, 14.5, 0.5)
    ax.plot([sheet, sheet], [Y0 + 0.4, Y1 - 0.4], color=TEAL if hi < 0.5 else PINK, lw=4 + 2 * hi,
            alpha=a0, solid_capstyle="round", zorder=4)
    if hi > 0:
        ax.text(MIC_X + 1.3, 3.35, "thin sheet", ha="center", va="center", fontsize=16, fontweight="bold",
                color=PINK, alpha=hi)
        arrow(ax, MIC_X + 0.85, 3.55, sheet - 0.05, Y0 + 0.35, color=PINK, alpha=hi)

    # ---- the wave as a line plot underneath (aligned with the dots) ------------------------
    ag = fade(t, 5.0, 0.6)
    if ag > 0:
        px0, px1, pyc, pa = 3.25, 11.95, 1.55, 1.0
        ax.plot([px0, px1], [pyc, pyc], color=GRID, lw=1.5, alpha=ag)
        ax.text(px0 - 0.25, pyc + pa, "push", ha="right", va="center", fontsize=15, color=TEAL,
                fontweight="bold", alpha=ag)
        ax.text(px0 - 0.25, pyc - pa, "pull", ha="right", va="center", fontsize=15, color=AMBER,
                fontweight="bold", alpha=ag)
        ax.text(px0 - 0.25, pyc, "rest", ha="right", va="center", fontsize=14, color=MUTED, alpha=ag)
        xx = np.linspace(px0, px1, 400)
        ax.plot(xx, pyc + pa * pressure(xx, t), color=TEAL, lw=3, alpha=ag)

        # one wiggle bracket
        ab = fade(t, 10.0, 0.5)
        if ab > 0:
            bx0, bx1 = 6.0, 6.0 + WAVELEN
            ax.axvspan(bx0, bx1, ymin=(pyc - pa - 0.15) / HS, ymax=(pyc + pa + 0.15) / HS,
                       color=TEAL_BG, alpha=0.6 * ab, lw=0, zorder=0)
            yb = pyc + pa + 0.35
            ax.plot([bx0, bx0, bx1, bx1], [yb - 0.12, yb, yb, yb - 0.12], color=INK, lw=1.8, alpha=ab)
            ax.text((bx0 + bx1) / 2, yb + 0.28, "one wiggle = one push + one pull", ha="center", va="center",
                    fontsize=15, fontweight="bold", color=INK, alpha=ab)

    captions(fig, t, [
        (0.0, "When you speak, you push the air back and forth"),
        (5.0, "The push travels through the air as a wave"),
        (10.0, "One push + one pull = one wiggle"),
        (14.5, "A microphone has a thin sheet that moves with the air"),
    ])


if __name__ == "__main__":
    render(NAME, DUR, draw, title="Sound is a wiggle", subtitle="What actually happens when you speak", accent=TEAL)
