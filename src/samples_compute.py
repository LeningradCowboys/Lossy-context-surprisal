"""Exercise A(a): lossy surprisal of single memory samples on 200 Natural Stories words, into results/samples_ns.csv.

The 200 words are drawn with a fixed seed among the words with at least 20 preceding words in
their story (zone > 20), so that every word has a full memory window of D = 20 words.
For each word, lambda and S, S memory states are drawn independently and the surprisal of each is
written, one row per sample, so that the standard error can be computed for each S.
Each word has its own random generator, seeded with (story, zone). An existing output file is skipped.
"""
import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

import get_data
from features import ns_words
from lossy_compute import write
from predictors import sample_memory, surprisal_batch

ROOT = Path(__file__).resolve().parents[1]
N_WORDS = 200
LAMBDAS = [2, 8]
SIZES = [10, 50, 200]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "results", help="output directory (default: results/)")
    parser.add_argument("--words", type=int, default=N_WORDS, help="compute only the first N sampled words (for timing)")
    args = parser.parse_args()

    dest = args.out / "samples_ns.csv"
    if dest.exists():
        print(f"skip  {dest.name}")
        return
    get_data.main()
    rt = pd.read_csv(get_data.DATA / "processed_RTs.tsv", sep="\t", usecols=["item", "zone", "word"])
    words = ns_words(rt)
    text = words.groupby("story").word.agg(list)
    assert all(words.zone == words.groupby("story").cumcount() + 1), "zones are not 1, 2, 3, ... in each story"
    targets = words[words.zone > 20].sample(N_WORDS, random_state=0).sort_values(["story", "zone"])

    start = time.perf_counter()
    rows = []
    for k, (story, zone, word) in enumerate(targets.head(args.words).itertuples(index=False), 1):
        context = text[story][:zone - 1]
        rng = np.random.default_rng([story, zone])
        for lam in LAMBDAS:
            for S in SIZES:
                surp = surprisal_batch([sample_memory(context, lam, rng) for _ in range(S)], word)
                rows += [(story, zone, word, lam, S, s) for s in surp]
        if k % 20 == 0:
            print(f"{k} words, {time.perf_counter() - start:.0f} s")
    args.out.mkdir(parents=True, exist_ok=True)
    write(pd.DataFrame(rows, columns=["story", "zone", "word", "lam", "S", "surprisal"]), dest)
    print(f"done  {dest.name}: {k} words, {time.perf_counter() - start:.0f} s")


if __name__ == "__main__":
    main()
