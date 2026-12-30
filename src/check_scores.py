"""Offline spot check of stored scores. Run after get-data with GPT-2 cached."""
import numpy as np
import pandas as pd
import torch
from predictors import sample_memory, full_surprisal, lossy_surprisal
from features import sc_words
from get_data import DATA, ROOT

torch.set_num_threads(3)
cols = ["surp_full", "surp_lam1", "surp_lam2", "surp_lam4", "surp_lam8"]
base = ROOT / "results"

def check(words, scores, positions, targets, seed):
    rng = np.random.default_rng(seed)
    for i in positions:
        if i not in targets:
            rng.random((4, 20, min(i, 20)))
            continue
        ctx, target = words[:i], words[i]
        got = [full_surprisal(ctx,target)] + [lossy_surprisal(ctx,target,k,rng) for k in (1,2,4,8)]
        expected = scores.loc[i,cols].to_numpy(dtype=float)
        assert scores.loc[i,"word"] == target
        np.testing.assert_allclose(got, expected, rtol=0, atol=0.001)
        print(seed, i, target, 'max absolute error (bits)', np.max(np.abs(got-expected)))

for story in [1, 10]:
    table = pd.read_csv(base / "ns" / f"story{story}.csv")
    assert table.zone.tolist()==list(range(1, len(table)+1))
    check(table.word.tolist(), table, range(len(table)), {0,9,20,201,len(table)-1}, story)
    words = table.word.tolist()
    ctx = words[:201]
    assert sample_memory(ctx,np.inf,np.random.default_rng(42))==ctx[-20:]
    np.testing.assert_allclose(lossy_surprisal(ctx, words[201], np.inf, np.random.default_rng(42)),
                               full_surprisal(ctx,words[201],W=20),atol=.001)
    print("201 words available, W200 and W20", *(full_surprisal(ctx,words[201],W=w) for w in [200,20]))
raw = pd.concat(pd.read_csv(DATA / f"StructuralCost_{s}.csv",
                 usecols=["sentID_in_dataset","wordID","word","root_i"]) for s in ["critical","control"])
words = sc_words(raw)
surp = pd.read_csv(base / "sc_surprisal.csv")
assert len(surp)==900 and surp.sentence.nunique()==450
for sent, frame in words.groupby("sentence"):
    root = frame.root_i.iloc[0]
    scores = surp[surp.sentence==sent].set_index("position")
    assert scores.index.tolist()==[root-1,root]
    seq=frame.word.tolist()
    assert scores.word.tolist()==seq[root-1:root+1]
    if sent in [1,6,355,3063]:
        check(seq,scores,[root-1,root],{root-1,root},sent)
print("All checks passed.")
