"""Execute an exercise notebook, export it to html/<name>.html and open it in the browser.

Usage: python src/run_notebook.py exercise1
"""
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    name = sys.argv[1]
    subprocess.run(
        ["jupyter", "nbconvert", "--to", "html", "--execute", f"{name}.ipynb", "--output-dir", "html"],
        cwd=ROOT,
        check=True,
    )
    html = ROOT / "html" / f"{name}.html"
    print(f"opening html/{html.name}")
    webbrowser.open(html.as_uri())


if __name__ == "__main__":
    main()
