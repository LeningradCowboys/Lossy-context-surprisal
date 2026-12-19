"""Download the Natural Stories and StructuralCost files into data/ (skips files already there)."""
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

NS_COMMIT = "4700daad696e942f5aba23c957a7423d0de66612"  # languageMIT/naturalstories, 2025-05-14
NS_RAW = f"https://raw.githubusercontent.com/languageMIT/naturalstories/{NS_COMMIT}"
SC_DOI = "10.34847/nkl.7c467lyv"
SC_API = f"https://api.nakala.fr/data/{SC_DOI}"

FILES = {
    "processed_RTs.tsv": f"{NS_RAW}/naturalstories_RTS/processed_RTs.tsv",
    "stories-aligned.conllx": f"{NS_RAW}/parses/ud/stories-aligned.conllx",
    "StructuralCost_critical.csv": f"{SC_API}/1dac5f365b582be4b8c8a676a05e31bf7a65d461",
    "StructuralCost_control.csv": f"{SC_API}/62073c6fe97d38ba2b568ea1a67272649b77f97a",
}


def main():
    DATA.mkdir(exist_ok=True)
    for name, url in FILES.items():
        dest = DATA / name
        if dest.exists():
            continue
        print(f"download data/{name}")
        tmp = dest.with_name(name + ".part")  # an interrupted download leaves no file named like the real one
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(dest)


if __name__ == "__main__":
    main()
