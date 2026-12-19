"""Word tables and word-level predictors shared by lossy_compute.py and the exercise notebooks.

The word tables define the keys on which results/ is joined back to the reading times:
(story, zone) for Natural Stories, (sentence, position) for StructuralCost.
"""
import string

import pandas as pd
from wordfreq import zipf_frequency

PUNCT = string.punctuation  # both datasets only use ASCII punctuation


def ns_words(rt):
    """One row per word of Natural Stories (story, zone, word) in reading order, from processed_RTs.tsv."""
    words = (rt[["item", "zone", "word"]].drop_duplicates()
             .rename(columns={"item": "story"})
             .sort_values(["story", "zone"], ignore_index=True))
    assert not words.duplicated(["story", "zone"]).any(), "a zone with two different words"
    return words


def sc_words(sc):
    """One row per word of the StructuralCost sentences (sentence, position, word, root_i) in reading order."""
    words = (sc[["sentID_in_dataset", "wordID", "word", "root_i"]].drop_duplicates()
             .rename(columns={"sentID_in_dataset": "sentence", "wordID": "position"})
             .sort_values(["sentence", "position"], ignore_index=True))
    assert not words.duplicated(["sentence", "position"]).any(), "a position with two different words"
    return words


def word_features(words):
    """item, freq and length of each word, with punctuation stripped at both ends.

    Inner apostrophes and hyphens are kept ("Don't", "boar's", "long-bearded").
    item: lowercased form; freq: Zipf frequency from wordfreq (0 if the word is unknown).
    """
    stripped = words.str.strip(PUNCT)
    return pd.DataFrame(
        {
            "item": stripped.str.lower(),
            "freq": stripped.map(lambda w: zipf_frequency(w, "en")),
            "length": stripped.str.len(),
        },
        index=words.index,
    )


def add_prev(words, group, cols):
    """Add <col>_prev: the value on the previous word of the same group.

    words must be sorted in reading order within each group (story or sentence);
    the first word of a group gets NaN.
    """
    return words.join(words.groupby(group)[cols].shift(1).add_suffix("_prev"))
