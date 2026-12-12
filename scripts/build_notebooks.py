"""Generate notebooks/*.ipynb from scripts/nbsrc/*.py (single source of truth).

    uv run python scripts/build_notebooks.py            # build
    uv run python scripts/build_notebooks.py --execute  # build + run (embeds real outputs)
"""

import subprocess
import sys
from importlib import import_module
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(HERE / "nbsrc")]

NOTEBOOKS = {
    "1_what_is_voice": "nb1_what_is_voice",
    "2_two_ways_to_build_a_voice_agent": "nb2_two_methods",
}

if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = ROOT / "notebooks"
    out.mkdir(exist_ok=True)
    for name, mod in NOTEBOOKS.items():
        if only and not any(o in name for o in only):
            continue
        path = out / f"{name}.ipynb"
        import_module(mod).build().save(path)
        print("built   ", path.name)
        if "--execute" in sys.argv:
            r = subprocess.run([str(ROOT / ".venv/bin/jupyter"), "nbconvert", "--to", "notebook", "--execute", "--inplace",
                                "--ExecutePreprocessor.timeout=900", str(path)], cwd=out, capture_output=True, text=True,
                               env={**__import__("os").environ, "NB_BUILD": "1"})   # no live mic during builds
            print("executed" if r.returncode == 0 else "FAILED  ", path.name)
            if r.returncode:
                print(r.stderr[-3000:])
