"""Make the class pictures with OpenAI's image model (one shared dark style, no text in the pictures).

Run:  uv run python scripts/images/make_images.py [names]   (skips images that already exist)
"""
import base64
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "images"
load_dotenv(ROOT / ".env")

STYLE = (
    "Cinematic matte 3D studio render. Soft clay-like and frosted-glass materials, rounded friendly shapes. "
    "Seamless near-black background (#0E0E11) that fills the entire frame and fades to pure black at every edge, "
    "no visible floor line, no frame, no border. Dramatic low-key studio lighting with a soft rim light and a "
    "gentle glow from the accent colour, subtle reflections, shallow depth of field, premium and calm. "
    "Accent colours used sparingly: electric blue (#3DA5FF) = listening, lime green (#A6E22E) = thinking, "
    "warm orange (#FF6B2C) = speaking, soft violet (#B98CFF) = one model. "
    "Absolutely no text, no letters, no numbers, no logos, no readable screens, no UI, no humans' faces in close-up, no robots."
)
WIDE = "Composition: the subject sits in the right half of the frame; the left 40% is empty dark space."
CENTER = "Composition: one subject, centred, with generous dark space around it."

# name: (prompt, wide?)
IMAGES = {
    # full-bleed backgrounds (text goes on the left)
    "cover": ("A vintage studio microphone glowing softly; from it flows a ribbon of light in three colours, blue then lime then orange, curving into a small sandwich resting on a plate.", True),
    "why": ("Several old rotary telephones on a dark counter, cords tangled, and one sleek headset glowing orange calmly answering them all.", True),
    "voice": ("A side view of a large glowing sound wave made of thousands of tiny blue spheres, pushed into ripples, travelling towards a studio microphone.", True),
    "agent": ("Three objects floating in a row joined by one thin line of light: a glowing blue ear-shaped shell, a lime-green glowing crystal (thinking), and an orange megaphone.", True),
    "project": ("A sandwich being assembled on a small conveyor belt passing three glowing stations, blue, lime and orange; small glowing tokens ride the belt.", True),
    "server": ("Two tin-can telephones joined by a long taut string of light; one can beside a small laptop, the other beside a compact server tower; tiny glowing dots travel both ways along the string.", True),
    "market": ("Four small floating islands seen from above at an angle, each a different shape and accent colour, joined by thin bridges of light.", True),
    "statement": ("A huge abstract audio waveform made of glowing blue light bars, and inside it a faint hidden row of small lime spheres, as if words are buried inside sound.", True),
    "numbers": ("A long ribbon of tiny glowing blue cubes flowing in a wave shape, like data samples taken from a sound wave.", True),
    "next": ("An old telephone handset on a dark desk; behind it a winding road of light leading into distant dark hills under a faint orange horizon.", True),
    # centred spot images
    "listen": ("A glowing electric-blue ear-shaped seashell on a pedestal, with soft blue sound ripples entering it.", False),
    "think": ("A glowing lime-green faceted crystal floating above a pedestal, with small orbiting dots like thoughts.", False),
    "speak": ("A warm orange megaphone on a pedestal, with soft orange sound rings coming out of it.", False),
    "watch": ("A small vintage film projector casting a cone of warm light.", False),
    "notebook": ("An open spiral notebook with glowing blocks of abstract shapes on its pages instead of writing, lime highlights.", False),
    "terminal": ("A small retro computer terminal with a glowing orange blinking cursor block on an otherwise empty dark screen.", False),
    "usecases": ("A row of small objects on a dark shelf: a coffee cup, a tooth-shaped figurine, a calendar block with no markings, a shopping bag and a headset, each softly lit.", False),
    "roi": ("A small shop window at night, warmly lit, with an old phone on the counter glowing orange and answering by itself.", False),
    "words": ("Five rounded glass blocks floating in a gentle arc, each tinted differently: blue, lime, white, orange, red.", False),
    "sandwich": ("A stylised sandwich made of three thick glowing slabs stacked with small gaps: blue on the bottom, lime in the middle, orange on top.", False),
    "orb": ("A single smooth violet glass sphere, glowing from inside, with soft sound ripples wrapping around it.", False),
    "rules": ("Three interlocking matte gears, one blue, one lime, one orange, with glowing tokens passing between them.", False),
    "echo": ("A single tin can telephone with a blue ripple bouncing back out of it, like an echo.", False),
    "audio": ("A row of glowing blue vertical audio bars of different heights, like a level meter, made of frosted glass.", False),
    "headset": ("A sleek over-ear headset with a small boom microphone, glowing orange accents.", False),
    "laptop": ("An open laptop at an angle with its screen glowing a soft blank blue light, a pair of headphones resting beside it.", False),
    "bricks": ("Building blocks like toy bricks, some blue and some orange, stacked loosely.", False),
    "scaffold": ("A small architectural scaffold made of thin lime-green glowing rods, with a few blocks being lifted into place.", False),
    "platform": ("A soft rounded cloud-shaped platform floating, with a small glowing orange switch on top.", False),
    "interrupt": ("Two rounded speech-bubble shapes without any text overlapping each other, one orange and one blue.", False),
    "phone": ("A modern smartphone lying on a dark surface showing an incoming-call glow with no text, a soft orange ring of light around it.", False),
    "testing": ("A small balance scale with a coin on one side and a glowing lime checkmark-shaped block on the other.", False),
    "nb1": ("An open laptop at an angle, the screen glowing with a blank blue sound wave shape, nothing readable.", False),
    "nb2": ("An open laptop at an angle; beside it a stacked three-slab sandwich of light and a single violet glass orb.", False),
    "nb3": ("An open laptop at an angle with a tiny sandwich on a plate beside it, orange glow from the screen, nothing readable.", False),
}


def make(name: str):
    prompt, wide = IMAGES[name]
    path = OUT / f"{name}.png"
    if path.exists():
        return f"skip {name}"
    size = "1536x1024" if wide else "1024x1024"
    r = OpenAI().images.generate(model="gpt-image-2", prompt=f"{prompt}\n\n{WIDE if wide else CENTER}\n\nStyle: {STYLE}",
                                 size=size, quality="high", n=1)
    path.write_bytes(base64.b64decode(r.data[0].b64_json))
    return f"wrote {name}"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1:] or list(IMAGES)
    with ThreadPoolExecutor(8) as ex:
        for msg in ex.map(make, only):
            print(msg, flush=True)
