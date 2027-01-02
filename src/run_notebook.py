"""Execute an exercise notebook, export it to html/<name>.html and open it in the browser.

Usage: python src/run_notebook.py exercise1
"""
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


EXERCISES = ("exercise1", "exercise2", "exercise3", "exercise4", "exerciseA")


def execute(name):
    subprocess.run(
        ["jupyter", "nbconvert", "--to", "html", "--execute", "--ExecutePreprocessor.timeout=-1", f"{name}.ipynb", "--output-dir", "html"],
        cwd=ROOT,
        check=True,
    )
    return ROOT / "html" / f"{name}.html"


def main():
    name = sys.argv[1]
    if name == "all":
        for exercise in EXERCISES:
            print(f"Running {exercise}", flush=True)
            print(execute(exercise), flush=True)
    else:
        html = execute(name)
        print(f"opening html/{html.name}")
        webbrowser.open(html.as_uri())


if __name__ == "__main__":
    main()
