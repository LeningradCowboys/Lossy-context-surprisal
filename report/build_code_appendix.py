"""Write the LaTeX code listing from the submitted notebooks and Python modules."""
import json
from pathlib import Path

REPORT = Path(__file__).resolve().parent
PROJECT = REPORT.parent


def blocks(path):
    if path.suffix == ".py":
        yield path.read_text(encoding="utf-8")
    else:
        notebook = json.loads(path.read_text(encoding="utf-8"))
        for index, cell in enumerate(notebook["cells"], 1):
            if cell["cell_type"] == "code":
                yield f"# Cell {index}\n" + "".join(cell["source"])


def main():
    notebooks = sorted(PROJECT.glob("exercise*.ipynb")) + sorted(PROJECT.glob("colab*.ipynb"))
    sources = notebooks + sorted((PROJECT / "src").glob("*.py"))
    with (REPORT / "code_appendix.tex").open("w", encoding="utf-8") as out:
        for path in sources:
            name = path.relative_to(PROJECT).as_posix().replace("_", r"\_")
            print(r"\subsection*{" + name + "}", file=out)
            print(r"\begin{Verbatim}[breaklines,breakanywhere,fontsize=\scriptsize]", file=out)
            print("\n\n".join(blocks(path)).rstrip(), file=out)
            print(r"\end{Verbatim}", file=out)


if __name__ == "__main__":
    main()
