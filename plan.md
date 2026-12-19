# Plan

## Environment management: pixi
- numpy, pandas, torch, transformers, wordfreq, matplotlib, jupyter, nbconvert
- r-base, r-lme4 (conda-forge) for the regressions of Part 2
- Define a pixi task for each exercise. e.g. `pixi run exercise1 gets` an html that includes graph, results, and (print) analysis. Also there should be one downloading data.
- Code is kept on GitHub so that Colab can clone it (data is downloaded by the task, but intermediate calculation results will be commited to save the time of recalculating).

## data
### Natural stories
-Source: https://github.com/languageMIT/naturalstories  
- naturalstories_RTS/processed_RTs.tsv
- parses/ud/stories-aligned.conllx

The data should be aligned with Structural cost: check if the screening is done in the same way as: Reading times below 100ms or above 3,000 ms are already excluded, and so are participants with less than 70% correct comprehension answers.  
processed_RTs.tsv is already screened by the corpus authors, with a different comprehension criterion: RTs outside 100–3,000 ms removed, and a participant's pass through a story removed if fewer than 5 of its 6 questions were answered correctly (Futrell et al. 2021, §3.3; `naturalstories_RTS/process_RTs.R`). Verify this with code in Exercise 1 and state the difference with SC in the report.  
Frequency is calculated via wordfreq.  

Prepare a trial-level table with the required predictors. (one row per participant × word) with columns subject, item, story, zone, word, logRT, freq, length, freq prev, length prev.  
item: the lowercased word form without punctuation (e.g. `said`). It plays the role of the SC item set: the verb is fixed and its context varies.  
story and zone are kept as two integer columns; the UD parse is joined on them (`TokenId=1.10.2` → story 1, zone 10).

### Rules shared by both datasets
- logRT = natural log of RT.
- freq = `wordfreq.zipf_frequency` of the word with punctuation stripped; length = number of characters with punctuation stripped.
- `_prev` columns = value of the previous word (NS: same story, zone − 1; SC: same sentence, position − 1).
- z-score freq, length, the surprisals and all their `_prev` columns on the verbs table of each dataset separately; distance stays in words.

### Structural cost
-Source: https://nakala.fr/10.34847/nkl.7c467lyv#62073c6fe97d38ba2b568ea1a67272649b77f97a  
Reading times below 100ms or above 3,000 ms should be excluded, and so are participants with less than 70% correct comprehension answers. You need, for each participant × word: the participant, the item set, the condition, the position of the word in the sentence, the word and its RT. Rebuild each sentence from its words in order and locate the main verb: in every condition it is the verb following the subject and its modifiers (see the table in the Data section). Its context is the list of preceding words of the same sentence. Word frequencies can be taken from wordfreq (pip install wordfreq). The `wiki_freq` column of the data is not used: it is case- and punctuation-sensitive (`The` and sentence-final words such as `arrives.` get 0).  
item: the item set, `tag` + `setID` (e.g. `exp1_53`); setIDs restart in the two files (critical 1–60, control 1–30).

| Dataset | Conditions |
| --- | --- |
| Critical | Baseline, PP, SRC, ORC, 2×SRC, 2×ORC |
| Control | PP0, PP4, PP9 |

PP0 is its own level, not merged with Baseline (different item sets).

## Shared computation
- lossy_compute.py: calls predictors.py, save the results in csv to local results/ directory for later calculation. All the computations that require GPT-2 will be in this script and then other notebooks use the results saved from here. Runs on GPU or CPU; locally with `pixi run compute`.
- predictors.py: resable functions; amended sample_memory and lossy_surprisal with a rng variable so when calculating for stories the results can be saved by checkpoints. Only write to the csv when the entire story is computed
- results/ is committed to the repo, so the exercise notebooks run right after cloning, without GPU. Time one story on a local CPU first to decide whether Colab is needed.
- colab.ipynb: runs the same script on Colab for users without compute, opened from a Colab link in the README. Cells:
  1. clone the repo, `pip install wordfreq`
  2. (optional, commented out by default) mount Google Drive and point the output directory to it, so that finished stories survive a disconnect
  3. `!python lossy_compute.py`
  4. zip results/ and download it (`files.download`)
- README: results are already in results/; to recompute, `pixi run compute` locally or the Colab link.

## Exercises
- notebooks with code cell and analysis cell (analysis will be done with code cell results)  
- computation that requires GPU will be done with scripts, notebook only do lightweight calculation of the results


