"""Compute full and lossy GPT-2 surprisal for Natural Stories and StructuralCost into results/.

Natural Stories: every word, the context restarting at each story. One CSV per story, written
only when the story is complete, so an interrupted run resumes at the first missing story.
StructuralCost: the main verb and the word before it, in each of the 450 sentences.
Each story and each sentence has its own random generator, seeded with its id, so any of them
can be recomputed alone with the same memory samples. Existing output files are skipped:
delete them to recompute.
"""
import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

import get_data
from predictors import full_surprisal, lossy_surprisal

ROOT = Path(__file__).resolve().parents[1]
LAMBDAS = [1, 2, 4, 8]
COLUMNS = ["surp_full"] + [f"surp_lam{lam}" for lam in LAMBDAS]


def surprisals(context, target, rng):
    """Full surprisal, then lossy surprisal for each lambda (order of COLUMNS)."""
    return [full_surprisal(context, target)] + [
        lossy_surprisal(context, target, lam, rng) for lam in LAMBDAS
    ]


def write(df, dest):
    tmp = dest.with_name(dest.name + ".part")
    df.to_csv(tmp, index=False)
    tmp.replace(dest)


def ns_words():
    """One row per word of Natural Stories: story, zone, word, in reading order."""
    rt = pd.read_csv(get_data.DATA / "processed_RTs.tsv", sep="\t", usecols=["item", "zone", "word"])
    words = rt.drop_duplicates().rename(columns={"item": "story"}).sort_values(["story", "zone"])
    assert not words.duplicated(["story", "zone"]).any(), "a zone with two different words"
    return words


def compute_ns(out, stories):
    out.mkdir(parents=True, exist_ok=True)
    for story, w in ns_words().groupby("story"):
        if stories and story not in stories:
            continue
        dest = out / f"story{story}.csv"
        if dest.exists():
            print(f"skip  ns/{dest.name}")
            continue
        start = time.perf_counter()
        rng = np.random.default_rng(story)
        seq = w["word"].tolist()
        rows = [surprisals(seq[:i], seq[i], rng) for i in range(len(seq))]
        write(w.assign(**dict(zip(COLUMNS, np.array(rows).T))), dest)
        print(f"done  ns/{dest.name}: {len(seq)} words, {time.perf_counter() - start:.0f} s")


def sc_words():
    """One row per word of the 450 StructuralCost sentences: sentence, position, word, root_i."""
    cols = ["sentID_in_dataset", "wordID", "word", "root_i"]
    words = pd.concat(
        pd.read_csv(get_data.DATA / f"StructuralCost_{split}.csv", usecols=cols)
        for split in ("critical", "control")
    ).drop_duplicates()
    words = words.rename(columns={"sentID_in_dataset": "sentence", "wordID": "position"})
    assert not words.duplicated(["sentence", "position"]).any(), "a position with two different words"
    return words.sort_values(["sentence", "position"])


def compute_sc(out):
    dest = out / "sc_surprisal.csv"
    if dest.exists():
        print(f"skip  {dest.name}")
        return
    out.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    rows = []
    for sentence, w in sc_words().groupby("sentence"):
        assert w["position"].tolist() == list(range(len(w))), f"sentence {sentence} has gaps"
        root = w["root_i"].iloc[0]
        seq = w["word"].tolist()
        rng = np.random.default_rng(sentence)
        for pos in (root - 1, root):
            rows.append([sentence, pos, seq[pos], *surprisals(seq[:pos], seq[pos], rng)])
    write(pd.DataFrame(rows, columns=["sentence", "position", "word", *COLUMNS]), dest)
    print(f"done  {dest.name}: {len(rows)} words, {time.perf_counter() - start:.0f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", choices=["ns", "sc", "all"], default="all")
    parser.add_argument("--stories", type=int, nargs="+", help="Natural Stories stories to compute (default: all)")
    parser.add_argument("--out", type=Path, default=ROOT / "results", help="output directory (default: results/)")
    args = parser.parse_args()

    get_data.main()
    if args.dataset in ("ns", "all"):
        compute_ns(args.out / "ns", args.stories)
    if args.dataset in ("sc", "all"):
        compute_sc(args.out)


if __name__ == "__main__":
    main()
