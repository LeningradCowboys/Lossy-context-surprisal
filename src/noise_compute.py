"""How much do the results depend on the random memory samples? Writes six files into results/.

sc_exact.csv  StructuralCost: the main verb has at most 11 words before it, so all the 2^n memory states
              can be listed. Weighting each state by its probability gives the value that lossy surprisal
              estimates, without sampling noise.
sc_runs.csv   StructuralCost: 20 new runs with S = 20 samples (looked up in the same list of states).
ns_runs.csv   Natural Stories: 10 new runs with S = 20 for the analysed verbs and the word before each.
ns_last20.csv Natural Stories: surprisal given the last 20 words when nothing is forgotten (lambda = infinity, D = 20).
ns_window200.csv Natural Stories: one run with S = 20 when the memory may contain the last 200 words instead of 20.
ns_window20_paired.csv Natural Stories: the same samples cut to the last 20 words, for lambda = 8 and 128.
Put this file in src/ and run it on a GPU, after exercise1.ipynb has written results/ns_verbs.csv.
"""
import hashlib
from itertools import product

import numpy as np
import pandas as pd

import get_data
from features import ns_words, sc_words
from lossy_compute import ROOT, write
from predictors import sample_memory, surprisal_batch

RESULTS = ROOT / "results"
LAMBDAS = [1, 2, 4, 8]
EXACT_LAMBDAS = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 64]
WINDOW_LAMBDAS = [8, 16, 32, 64, 128]
S = 20


def generator(*key):
    """Random generator that depends only on the key, for example ("ns", story, zone, lambda, run)."""
    digest = hashlib.sha256("|".join(map(str, key)).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "big"))


def score(contexts, target, size=256):
    """surprisal_batch, a few hundred contexts at a time."""
    return np.concatenate([surprisal_batch(contexts[i:i + size], target) for i in range(0, len(contexts), size)])


def paired_samples(context, lam, rng):
    """S memory states of the last 200 words, and the same states cut to the last 20 words."""
    ctx = context[-200:]
    d = np.arange(len(ctx), 0, -1)
    states = [rng.random(len(ctx)) < np.exp(-d / lam) for _ in range(S)]
    return ([[w for w, k in zip(ctx, state) if k] for state in states],
            [[w for w, k in zip(ctx[-20:], state[-20:]) if k] for state in states])


def structuralcost():
    sc = pd.concat(pd.read_csv(get_data.DATA / f"StructuralCost_{k}.csv", keep_default_na=False,
                               usecols=["sentID_in_dataset", "wordID", "word", "root_i"]) for k in ("critical", "control"))
    exact, runs = [], []
    for sentence, w in sc_words(sc).groupby("sentence"):
        seq, root = w["word"].tolist(), w["root_i"].iloc[0]
        for pos in (root - 1, root):
            states = np.array(list(product([False, True], repeat=pos)))  # one row per memory state, True = kept
            surp = score([[c for c, k in zip(seq, state) if k] for state in states], seq[pos])
            keep = {lam: np.exp(-np.arange(pos, 0, -1) / lam) for lam in EXACT_LAMBDAS}
            prob = {lam: np.where(states, keep[lam], 1 - keep[lam]).prod(axis=1) for lam in EXACT_LAMBDAS}
            exact.append([sentence, pos] + [prob[lam] @ surp for lam in EXACT_LAMBDAS])
            index = 2 ** np.arange(pos - 1, -1, -1)  # row number of a state in the list above
            for run in range(20):
                values = []
                for lam in LAMBDAS:
                    rng = generator("sc", sentence, pos, lam, run)
                    drawn = [(rng.random(pos) < keep[lam]) @ index for _ in range(S)]
                    values.append(surp[drawn].mean())
                runs.append([sentence, pos, run, *values])
    write(pd.DataFrame(exact, columns=["sentence", "position"] + [f"surp_lam{lam}" for lam in EXACT_LAMBDAS]),
          RESULTS / "sc_exact.csv")
    write(pd.DataFrame(runs, columns=["sentence", "position", "run"] + [f"surp_lam{lam}" for lam in LAMBDAS]),
          RESULTS / "sc_runs.csv")


def natural_stories():
    rt = pd.read_csv(get_data.DATA / "processed_RTs.tsv", sep="\t", usecols=["item", "zone", "word"])
    text = ns_words(rt).groupby("story").word.agg(list)
    verbs = pd.read_csv(RESULTS / "ns_verbs.csv", usecols=["story", "zone"]).drop_duplicates()
    rows, last20, window, paired = [], [], [], []
    for story, zone in sorted({(s, z - k) for s, z in verbs.itertuples(index=False) for k in (0, 1)}):
        context, word = text[story][:zone - 1], text[story][zone - 1]
        last20.append([story, zone, surprisal_batch([context[-20:]], word)[0]])
        samples = {lam: paired_samples(context, lam, generator("ns200", story, zone, lam, 0)) for lam in WINDOW_LAMBDAS}
        window.append([story, zone] + [surprisal_batch(samples[lam][0], word).mean() for lam in WINDOW_LAMBDAS])
        paired.append([story, zone] + [surprisal_batch(samples[lam][1], word).mean() for lam in (8, 128)])
        for run in range(10):
            values = []
            for lam in LAMBDAS:
                rng = generator("ns", story, zone, lam, run)
                values.append(surprisal_batch([sample_memory(context, lam, rng) for _ in range(S)], word).mean())
            rows.append([story, zone, run, *values])
    write(pd.DataFrame(rows, columns=["story", "zone", "run"] + [f"surp_lam{lam}" for lam in LAMBDAS]),
          RESULTS / "ns_runs.csv")
    write(pd.DataFrame(last20, columns=["story", "zone", "surp_lamInf"]), RESULTS / "ns_last20.csv")
    write(pd.DataFrame(window, columns=["story", "zone"] + [f"surp_lam{lam}" for lam in WINDOW_LAMBDAS]),
          RESULTS / "ns_window200.csv")
    write(pd.DataFrame(paired, columns=["story", "zone", "surp_lam8", "surp_lam128"]), RESULTS / "ns_window20_paired.csv")


if __name__ == "__main__":
    get_data.main()
    structuralcost()
    natural_stories()
