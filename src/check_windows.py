"""Reproduce the retention count from the stored sampling keys without loading GPT-2."""
import hashlib
import numpy as np
import pandas as pd

keys = ["story", "zone"]
wide = pd.read_csv("results/ns_window200.csv").set_index(keys, verify_integrity=True)
short = pd.read_csv("results/ns_window20_paired.csv").set_index(keys, verify_integrity=True)
assert wide.index.equals(short.index)
same = wide.index.get_level_values("zone") <= 21
np.testing.assert_allclose(wide.loc[same, short.columns], short.loc[same], atol=0.001, rtol=0)
count = 0
for story, zone in wide.index:
    # Same key and draw order as generator() and paired_samples() in noise_compute.py.
    key = f"ns200|{story}|{zone}|8|0".encode()
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(key).digest()[:8], "big"))
    n = min(zone - 1, 200)
    masks = rng.random((20, n)) < np.exp(-np.arange(n, 0, -1) / 8)
    count += masks[:, :-20].any(axis=1).sum()
print(f"Draws retaining at least one word beyond lag 20 at lambda 8: {count}/{20*len(wide)} "
      f"({count/(20*len(wide)):.1%})")
