"""Compute the GPT-2 surprisals of the two additional checks of exercise 4 into results/checks/.

Check 1, ns_run0.csv to ns_run9.csv and sc_run0.csv to sc_run9.csv: lossy surprisal as in
lossy_compute.py, in 10 new runs with other memory samples.
Check 2, ns_windows.csv: Natural Stories with a context of 20 or 200 words, with lambda = 8 and
without forgetting. The same words are forgotten among the last 20 in both contexts. Full
surprisal (200 words without forgetting) is already in results/ns/.

Only the words used in the regressions are computed: each verb and the word before it. The
Natural Stories verbs are read from results/ns_verbs.csv, written by exercise1.ipynb.
Each value has its own random generator, so any of them can be recomputed alone with the same
memory samples. Existing output files are overwritten, or skipped with --resume.
"""
import argparse
import hashlib
import time
from pathlib import Path

import numpy as np
import pandas as pd

import get_data
from features import ns_words, sc_words
from lossy_compute import LAMBDAS, ROOT, write
from predictors import full_surprisal, lossy_surprisal, surprisal_batch

RUNS = 10
S = 20


def generator(*key):
    """Random generator that depends only on key, for example ("ns", story, zone, lambda, run)."""
    digest = hashlib.sha256("|".join(map(str, key)).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "big"))


def ns_targets():
    """((story, zone), context, word) for each Natural Stories verb and the word before it."""
    rt = pd.read_csv(get_data.DATA / "processed_RTs.tsv", sep="\t", usecols=["item", "zone", "word"])
    text = ns_words(rt).groupby("story").word.agg(list)
    verbs = pd.read_csv(ROOT / "results" / "ns_verbs.csv", usecols=["story", "zone"]).drop_duplicates()
    zones = sorted({(story, zone - k) for story, zone in verbs.itertuples(index=False) for k in (0, 1)})
    return [((story, zone), text[story][:zone - 1], text[story][zone - 1]) for story, zone in zones]


def sc_targets():
    """((sentence, position), context, word) for each StructuralCost main verb and the word before it."""
    cols = ["sentID_in_dataset", "wordID", "word", "root_i"]
    sc = pd.concat(pd.read_csv(get_data.DATA / f"StructuralCost_{split}.csv", usecols=cols)
                   for split in ("critical", "control"))
    targets = []
    for sentence, w in sc_words(sc).groupby("sentence"):
        seq, root = w["word"].tolist(), w["root_i"].iloc[0]
        targets += [((sentence, pos), seq[:pos], seq[pos]) for pos in (root - 1, root)]
    return targets


def run_row(name, run, key, context, word):
    """Lossy surprisal for each lambda in one run."""
    return [*key] + [lossy_surprisal(context, word, lam, generator(name, *key, lam, run), S=S) for lam in LAMBDAS]


def window_row(key, context, word, lam=8):
    """Surprisal with lambda = 8 given 200 and 20 words, then given 20 words without forgetting."""
    ctx = context[-200:]
    d = np.arange(len(ctx), 0, -1)
    keep = generator("ns200", *key, lam, 0).random((S, len(ctx))) < np.exp(-d / lam)
    return [*key] + [
        surprisal_batch([[w for w, k in zip(ctx[-D:], state[-D:]) if k] for state in keep], word).mean()
        for D in (200, 20)
    ] + [full_surprisal(context, word, W=20)]


def compute(dest, columns, row, targets, resume):
    """Write row(key, context, word) for each target into dest."""
    if resume and dest.exists():
        print(f"skip  {dest.name}")
        return
    start = time.perf_counter()
    write(pd.DataFrame([row(*target) for target in targets], columns=columns), dest)
    print(f"done  {dest.name}: {len(targets)} words, {time.perf_counter() - start:.0f} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "results", help="output directory (default: results/)")
    parser.add_argument("--resume", action="store_true", help="skip the output files that already exist")
    args = parser.parse_args()

    get_data.main()
    out = args.out / "checks"
    out.mkdir(parents=True, exist_ok=True)
    ns, sc = ns_targets(), sc_targets()
    lossy = [f"surp_lam{lam}" for lam in LAMBDAS]
    compute(out / "ns_windows.csv", ["story", "zone", "surp_lam8_200", "surp_lam8_20", "surp_none_20"],
            window_row, ns, args.resume)
    for run in range(RUNS):
        compute(out / f"sc_run{run}.csv", ["sentence", "position", *lossy],
                lambda *target: run_row("sc", run, *target), sc, args.resume)
        compute(out / f"ns_run{run}.csv", ["story", "zone", *lossy],
                lambda *target: run_row("ns", run, *target), ns, args.resume)


if __name__ == "__main__":
    main()
