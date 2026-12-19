"""Execute an exercise notebook, export it to reports/<name>.html and open it in the browser.

Usage: python src/report.py exercise1
"""
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    name = sys.argv[1]
    subprocess.run(
        ["jupyter", "nbconvert", "--to", "html", "--execute", f"{name}.ipynb", "--output-dir", "reports"],
        cwd=ROOT,
        check=True,
    )
    html = ROOT / "reports" / f"{name}.html"
    print(f"opening reports/{html.name}")
    webbrowser.open(html.as_uri())


if __name__ == "__main__":
    main()
