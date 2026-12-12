"""Shared helpers for building the course notebooks (nbformat)."""

import nbformat as nbf

PALETTE = {
    "slate": "#0F172A", "teal": "#0F766E", "violet": "#6D28D9", "amber": "#B45309", "pink": "#BE185D",
}


def banner(n: str, title: str, subtitle: str, accent: str = "#6D28D9", minutes: int | None = None) -> str:
    time_html = f"<span style='float:right;opacity:.8'>⏱ ~{minutes} min</span>" if minutes else ""
    return (
        f"<div style='background-color:#0F172A;color:#F8FAFC;padding:26px 30px;border-radius:14px;"
        f"border-left:10px solid {accent}'>"
        f"<div style='font-size:12px;letter-spacing:.18em;color:#CBD5E1'>BUILDING VOICE AGENTS · NOTEBOOK {n}{time_html}</div>"
        f"<div style='font-size:30px;font-weight:800;margin-top:8px;color:#FFFFFF'>{title}</div>"
        f"<div style='font-size:15px;margin-top:8px;color:#E2E8F0'>{subtitle}</div></div>"
    )


SETUP = r'''# ⚙️ Setup: run this cell first
import sys, os, pathlib, asyncio, json, time, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
ROOT = pathlib.Path.cwd().resolve()
ROOT = ROOT.parent if ROOT.name == "notebooks" else ROOT
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv; load_dotenv(ROOT / ".env", override=True)
from IPython.display import display, Image, Code, Markdown, HTML
AUDIO = ROOT / "assets" / "audio"
DIAG = ROOT / "assets" / "diagrams"
RESULTS = ROOT / "assets" / "results"; RESULTS.mkdir(exist_ok=True)
VIDEOS = ROOT / "assets" / "videos"
has = lambda k: bool(os.getenv(k))

def show_code(text):
    """Show Python code as a plain code block (works in Jupyter and in VS Code)."""
    display(Markdown("```python\n" + text.strip() + "\n```"))


def show_video(name, width=960):
    """Play one of the short class videos inside the notebook.

    Two copies are embedded: WebM first, MP4 as a back-up. The player uses the first one it can play,
    so the video works in Jupyter in the browser and in VS Code."""
    import base64
    from IPython.display import HTML
    def src(path, kind):
        return f'<source src="data:video/{kind};base64,{base64.b64encode(path.read_bytes()).decode()}" type="video/{kind}">' if path.exists() else ""
    webm, mp4 = VIDEOS / "small" / f"{name}.webm", VIDEOS / "small" / f"{name}.mp4"
    if not mp4.exists():
        mp4 = VIDEOS / f"{name}.mp4"
    return HTML(f'<video controls preload="metadata" width="{width}">{src(webm, "webm")}{src(mp4, "mp4")}</video>'
                f'<div style="font-size:12px;color:#888">No picture or no sound? Open <code>assets/videos/{name}.mp4</code> in any video player.</div>')
print("project root:", ROOT)
print("keys:", {k: "✔" if has(k) else "–" for k in ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "ASSEMBLYAI_API_KEY", "CARTESIA_API_KEY"]})'''


class NB:
    def __init__(self):
        self.nb = nbf.v4.new_notebook()
        self.nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3 (voice-agents)", "language": "python"}
        self.nb.metadata["language_info"] = {"name": "python"}

    def md(self, s: str):
        self.nb.cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
        return self

    def code(self, s: str):
        self.nb.cells.append(nbf.v4.new_code_cell(s.strip("\n")))
        return self

    def img(self, name: str, caption: str = "", width: int | None = None):
        w = f' width="{width}"' if width else ""
        cap = f"\n\n<sub>{caption}</sub>" if caption else ""
        return self.md(f'<img src="../assets/diagrams/{name}"{w} alt="{caption or name}">{cap}')

    def video(self, name: str, caption: str = ""):
        """A short animation from assets/videos/ (press play)."""
        if caption:
            self.md(f"🎬 **Video:** {caption}")
        return self.code(f'show_video("{name}")')

    def save(self, path):
        nbf.write(self.nb, str(path))
