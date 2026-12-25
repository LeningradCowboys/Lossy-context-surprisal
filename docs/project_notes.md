# Project notes

Working record of what was checked, what was decided and why, and what is still open. Source material for the report, its AI appendix and the README.

## 1. Data: verified facts

### Natural Stories

- **Source**: `languageMIT/naturalstories`, pinned to commit `4700daa` (2025-05-14). The local `processed_RTs.tsv` is byte-identical to the file at that commit.
- **Already screened by the corpus authors.**
  - Paper (Futrell et al. 2021, §3.3): *"Each story was accompanied by 6 comprehension questions."* *"We discarded SPR data from a participant's pass through a story if the participant got less than 5 questions correct (89 passes through stories excluded)."* *"We also excluded RTs less than 100 ms or greater than 3000 ms."*
  - Code (`naturalstories_RTS/process_RTs.R`): `filter(RT > 100, RT < 3000, correct > 4)`.
  - In the file: RT ranges from 101 to 2992 ms; `correct` only takes the values 5 and 6; `correct` differs across stories for 135 participants, so it is a per-story score and the exclusion is per participant × story pass.
  - 180 participants in the file (the paper reports 181 recruited); 899 participant × story passes; 848,875 rows; 10,256 word positions (story × zone).
- **Comprehension criterion differs from SC**: NS keeps a story pass with ≥ 5/6 correct (≈ 83%); SC keeps a participant with overall accuracy ≥ 70%. NS cannot be re-screened with the SC rule, because only the screened data are released.
- **Repo word frequencies (`freqs/`)** are raw Google Books counts (2012 release, years ≥ 1990; `freqs/scripts/get_freqs.py`). Not used: both datasets use `wordfreq` instead (see §2).
- **UD parse** (`parses/ud/stories-aligned.conllx`): 10 tab-separated columns; XPOS = col 5, HEAD = col 7, DEPREL = col 8, last column `TokenId=story.zone[.sub]`.
  - The middle number is the RT zone: `1.10` = `England,`, `1.127` = `boar's`, `1.55` = `long-bearded`.
  - Suffixes `.1`, `.2` mark pieces of one zone (`England` + `,`; `boar` + `'s`); `.word` marks hyphenated words kept whole.
  - LEMMA is empty (`_`) throughout.
  - **Alignment (checked in Exercise 1d)**: the tokens of each zone, concatenated, equal the RT word for all 10,256 zones once the parse's quotes (`` `` `` `''`) and brackets (`-LRB-` `-RRB-`) are written as in the RT file. The one difference is a spelling correction (*peaked* in the RT file, *peeked* in the parse). Story 3 follows the renumbered zones.
  - **Areas of interest**: 928 verbs with a subject to their left; 7 with two subjects (nearest used); 1 with subject and verb in the same zone (*it's*, story 10), excluded → 927 sites; 501 at distance 0, 100 at distance ≥ 4, maximum 20.
- **Contractions** occur (`it's` ×4, `I'm` ×5, `he's`, `let's`, `didn't`, `wasn't`, …); most `'s` are possessives (`Tourette's`, `boar's`).

### StructuralCost

- **Source**: NAKALA, DOI `10.34847/nkl.7c467lyv`. The local CSVs match the SHA-1 listed by the NAKALA API. Licence: CC BY-NC 4.0.
- **Design** (dataset README): 60 critical sets × 6 conditions + 30 control sets × 3 conditions = 450 sentences; 475 participants; Latin square, each participant sees one condition per set. Comprehension questions follow 50 of the 90 sentences, none after 2×SRC / 2×ORC. Control sets use their own subject–verb pairs.
- **Not screened, although the README says it is.** README: *"Only participants with comprehension accuracy ≥ 70% were kept (475 participants)"*, *"Word reading times below 100 ms or above 3,000 ms were excluded"*. In the files:

  | | critical | control |
  | --- | ---: | ---: |
  | rows | 396,234 | 199,500 |
  | RT < 100 or > 3000 ms | 1,787 | 747 |
  | rows from participants with accuracy < 0.7 | 15,851 | 7,980 |

  RT ranges from 1 to 1,045,499 ms; accuracy goes down to 0.52; 19 participants are below 0.7. `accuracy` is one value per participant (README: per-item accuracy not available).
- **Columns used**: `participantID`, `setID`, `tag`, `sentence_structure`, `sentID_in_dataset`, `wordID` (0-based), `word`, `reactionTime`, `root_i`, `dep_length`, `accuracy`.
  - The word at `root_i` is the main verb in every sentence (checked against `root`).
  - `dep_length = root_i − nsubj_i − 1` in every row: the number of words between the subject head and the verb (0 / 4 / 9).
- **`setID` restarts in the two files** (critical 1–60, control 1–30).
- **`wiki_freq` / `log_freq` are case- and punctuation-sensitive**: `The` and sentence-final words (`arrives.`) get 0. Not used.
- **Item sets vs verb forms**: 90 sets but 83 main-verb forms; 8 forms occur in two sets (e.g. *leaves* in exp-1 set 2 and exp-2 set 15), one set has both *clean* and *cleans*.
- **Condition labels**:

  | file | `sentence_structure` | label | distance |
  | --- | --- | --- | ---: |
  | critical | baseline-1 | Baseline | 0 |
  | critical | control | PP | 4 |
  | critical | standard-subject | SRC | 4 |
  | critical | standard-object | ORC | 4 |
  | critical | nested-subject | 2×SRC | 9 |
  | critical | nested-object | 2×ORC | 9 |
  | control | baseline-2 / pp-short / pp-long | PP0 / PP4 / PP9 | 0 / 4 / 9 |

  The critical condition named `control` is the PP condition, unrelated to the control file.

## 2. Decisions

| Topic | Decision | Reason |
| --- | --- | --- |
| Screening | NS: keep as released, verify in Exercise 1. SC: drop RT < 100 or > 3000 ms and participants with accuracy < 0.7, print what is removed (Exercise 2). | Same RT window on both; the comprehension rules differ and are reported. |
| logRT | natural log of RT, both datasets | One definition. |
| freq | `wordfreq.zipf_frequency` of the word with punctuation stripped, both datasets | Same source on both, so the baseline model `m0` is comparable; the SC frequencies are unusable (above). |
| length | characters with punctuation stripped, both datasets | Same rule as freq. |
| `_prev` | NS: same story, zone − 1, computed on all words before keeping the verbs. SC: same sentence, position − 1. | Spillover from the previous word. |
| NS `item` | lowercased word form without punctuation | Plays the role of the SC item set: the verb is fixed and its context varies, so surprisal varies within an item as in SC. A per-occurrence item (story.zone) would hold surprisal constant within each item. |
| SC `item` | item set, `tag` + `setID` (e.g. `exp1_53`) | Brief: "Here item is the item set"; the tag separates the two files' set numbers. |
| story, zone | kept as two integer columns in the NS trial-level table; the parse is joined on them | Required columns; integers avoid string keys such as `1.10` being read as 1.1. |
| Areas of interest (NS) | token with XPOS `VB*` and an `nsubj` / `nsubjpass` dependent to its left in the same sentence; nearest subject if several; subject and verb in the same zone: counted, then excluded | Brief definition plus rules for the cases it leaves open. |
| distance | number of zones between subject head and verb (NS); `dep_length` (SC) | Same unit on both: displayed words, head to head. |
| z-score | freq, length, surprisals and all `_prev` columns, on the verbs table of each dataset separately; distance stays in words | Linear rescaling of fixed-effect predictors leaves the ML log-likelihood unchanged, so ΔlogLik does not depend on it; distance in words keeps its coefficient readable (Exercise 4c). |
| Conditions | 9 levels: Baseline, PP, SRC, ORC, 2×SRC, 2×ORC, PP0, PP4, PP9; reference Baseline | PP0 comes from different item sets with their own subject–verb pairs, so it is not merged with Baseline. |
| SC surprisal targets | the main verb and the word before it | The `_prev` columns need the previous word's surprisal. |
| Exercise 4(c) and (d): lossy predictor | `surp_lam8` ($\lambda_{\mathrm{nat}} = 8$, Exercise 3b) in place of `surp_lam2` in both | (c) asks for the replacement explicitly; (d) is "the same question" with the same placeholder, and using one predictor keeps the two comparable. |
| Exercise A(a): words | 200 words drawn with `random_state=0` among the words with zone > 20, from all 10 stories | Every word has a full memory window of D = 20; the first 20 words of a story have fewer words to forget and a smaller variance. |
| Exercise A(a): samples | S = 10, 50 and 200 drawn independently for each word and λ; one generator per word, seeded with (story, zone); computed by `src/samples_compute.py` into `results/samples_ns.csv` | Literal reading of the brief; the file keeps every sample so the notebook computes the standard errors without GPT-2. |
| Exercise A(b): sentences | critical item set 1, PP (d = 5) and 2×ORC (d = 10), λ = 2 and 8, S = 200 per estimate | d counts positions from the subject to the verb, as in `sample_memory`. PP gives ρ(d) = 0.54 at λ = 8; 2×ORC at λ = 2 (ρ = 0.007) shows the cost of equal allocation. |
| R in the notebooks | `%%script Rscript -` cells running the brief's scripts in `results/` (`setwd("results")`); R code kept ASCII | No extra package (`rpy2` on conda-forge win-64 is built for R 4.4); Rscript reading from stdin fails on non-ASCII characters. Needs the pixi environment activated (`pixi run lab` / `pixi run exerciseN`). |
| Lossy surprisal on NS | all words | Matches the brief; the cost is acceptable on a GPU. |
| Random draws | one generator per story, `np.random.default_rng(story)`; fixed loop order within a story (zone, then λ); one CSV per finished story; a run overwrites `results/`, and `--resume` skips the finished stories after an interruption | A story can be recomputed or resumed alone with identical draws. |

**For interpreting Exercise 1(c)**: `surp_full` uses the last 200 words, lossy surprisal at most the last 20. As λ grows, lossy surprisal approaches the 20-word-context surprisal, not `surp_full`.

**Sampling noise of lossy surprisal (S = 20)**: on the appendix example (*Bob threw the old trash* → *out*), full surprisal is 7.27 bits; lossy surprisal at λ = 2 is 11.91 bits with seed 0 and 10.37 bits with seed 1. The same seed reproduces the value exactly. The 1.5-bit spread comes from the decisive word *threw* (d = 4, kept with probability e^{-2} ≈ 0.14): among 20 samples it survives in a handful of memory states, and that handful varies from seed to seed. Consequences:
- Exercise 1(c): comparisons of lossy and full surprisal on single words carry this noise; averages over many words are much less affected.
- Regressions: the noise averages out over ~930 verbs, but adds measurement error to the predictor.
- Optional Exercise A (number of samples) studies exactly this; this example is a ready case.

## 3. Code and infrastructure

- **pixi** (`pixi.toml`, `pixi.lock`; win-64, linux-64, osx-arm64): Python 3.12, numpy, pandas, pytorch, transformers, wordfreq, matplotlib, jupyter, nbconvert, r-base, r-lme4.
- **Tasks**: `get-data`; `compute`; `exercise1` … `exercise4` (execute the notebook, write `html/exerciseN.html`); `lab`. `exercise1`, `exercise2` and `lab` run `get-data` first; `exercise3` and `exercise4` only read `results/`.
- **`src/get_data.py`**: downloads the four data files into `data/`, skipping files already present. Natural Stories is pinned to a commit, because the repo has changed its data files over time (story 3 zone fix).
- **`src/features.py`**: `ns_words` / `sc_words` (one row per word, the join keys of `results/`), `word_features` (item, freq, length) and `add_prev`. Used by `lossy_compute.py` and the exercise notebooks, so each rule has one implementation.
  - Punctuation is stripped at both ends only; inner apostrophes and hyphens are kept (`'Don't` → `Don't`, `boar's`, `long-bearded`). Both datasets use ASCII punctuation only.
  - Words unknown to `wordfreq` keep freq = 0: 7 NS words (`Bizarden`, `Correthers,`, `Couleren,`, `Pflock,`, `Violetten`, `electroencephalograms,`, `l'Ecluse`) and 1 SC word (`skimms`, a typo in the stimuli).
- **`src/predictors.py`**: functions from the brief's appendix; `sample_memory` and `lossy_surprisal` take the random generator as an argument instead of using a module-level one.
- **`src/samples_compute.py`** (Exercise A): 200 words × 2 λ × 260 samples on the local CPU in 1576 s (while another GPT-2 job was running); `results/samples_ns.csv`, 104,000 rows.
- **`src/lossy_compute.py`**: all GPT-2 computations, written to `results/`. A script rather than a notebook: it is a batch job, runs unchanged locally and on Colab, and diffs cleanly.
- **`results/` is committed**, so the exercise notebooks run right after cloning without a GPU. `data/` is not committed. The HTML exports in `html/` are committed, so the results can be read without running anything.
- **`results/ns_verbs.csv`** (25.5 MB, written by Exercise 1e) is committed too, so the R script of Part 2 runs without Python: 77,302 rows, 927 verbs, predictors z-scored, `distance` in words.
- **Colab**: `colab.ipynb`, opened from a link in the README, for users without compute. Cells: clone the repo and `pip install wordfreq`; optionally mount Drive as output directory (commented out); run `src/lossy_compute.py`; zip and download `results/`.
  - The Google Colab CLI (2026) was considered and not used: it does not support Windows, uploads only the script itself, and its GPU access depends on the account's entitlement.
- **CPU timing** (local machine, no CUDA): 0.90 s per word on the first 50 words of story 1 (1 full + 80 lossy forward passes per word), ~1 GB process memory. Extrapolated: NS ≥ 2.6 h (later words have longer full-surprisal contexts), SC ~13 min. NS is therefore computed on Colab.
- **Results** (computed on a Colab GPU with `colab.ipynb`): `results/ns/story1.csv` … `story10.csv` (10,256 words; (story, zone, word) identical to the RT table) and `results/sc_surprisal.csv` (900 rows: main verb and previous word of 450 sentences). No missing values.
  - Reproducibility: the first 5 words of story 1 recomputed on the local CPU with the same seed differ from the Colab values by at most 0.00013 bits (floating-point differences between devices; same memory samples).
  - Smallest NS surprisal: 0.0003 bits (*least*, story 10, zone 641).
  - First look (Exercise 1c):

    | | full | λ=1 | λ=2 | λ=4 | λ=8 |
    | --- | ---: | ---: | ---: | ---: | ---: |
    | NS mean (bits) | 5.51 | 14.76 | 12.17 | 10.31 | 8.93 |
    | NS share of words with lossy > full | | 99.4% | 97.9% | 95.6% | 92.7% |
    | SC mean (bits; main verb and previous word) | 15.08 | 20.58 | 18.19 | 16.94 | 16.34 |
- **Environment check**: torch 2.15.0, transformers 5.27.1, lme4 2.0.6 load; the notebook kernel used by `pixi run exercise1` is the pixi Python 3.12.

## 4. Open items

- [x] Write `src/lossy_compute.py`; time one story on CPU to decide between local and Colab.
- [x] Run the computation on Colab and commit `results/`.
- [x] Check the parse–RT alignment, especially story 3 after zone 230.
- [x] Create the GitHub repository; add the Colab link to the README.
- [ ] Make the repository public (or give access), so that Colab and the teacher can clone it.
- [ ] Decide whether to commit the course brief (`2.5-lossy_context_project.md`).
- [x] Condition labels: `×` kept; R 4.5 reads `sc_verbs.csv` with all 9 levels.
- [x] Directory renamed to `src/`.
- [x] Part 2 (Exercises 3–4) in `exercise3.ipynb` and `exercise4.ipynb`.

## 5. To state in the report

- The two screening rules (NS per story pass, ≥ 5/6; SC per participant, ≥ 70%), and that the SC release was screened by us although its README says it already is.
- Frequency from `wordfreq` on both datasets.
- The `item` definitions and why they correspond.
- How distance is counted, and the NS rules for areas of interest (nearest subject, same-zone cases).
- The 20- vs 200-word context difference when comparing lossy and full surprisal.
- The lossy-surprisal choices fixed by the brief (word units, deletion, exponential decay, S = 20, D = 20), as the brief asks.

## 6. For the AI appendix

Claude Code (this project folder) was used for: reviewing the plan against the brief; reading the Natural Stories paper, repo scripts and the StructuralCost README; inspecting both datasets; setting up pixi, the download script and `.gitignore`; adding the random-generator argument to `predictors.py`; drafting these notes and the README. ChatGPT was used earlier for the overall structure (see `AI_disclaimer.md`).

Verification done with code on the data, not taken from the AI's statements: the RT ranges, the values of `correct` and `accuracy`, the counts of removed rows and participants, `dep_length = root_i − nsubj_i − 1`, the main verb at `root_i`, the zone ↔ parse correspondence on sample tokens, the SHA-1 of the data files against the sources, and the Python version used by the notebook kernel. Quotes from the paper and READMEs were checked against the sources listed in §1.

Later sessions of Claude Code (Exercises 1–4 and A, and the report):
- **Code and first drafts.** Exercise 1: changes to cells on request (subword-token table in (b), distance table in (d), question headings) and the `pixi run lab` task. Exercises 2, 3, 4 and A: the notebook code and the first drafts of the answers, which the authors then revised; each notebook was tested in a scratch copy, and the authors ran the notebooks themselves. Also `src/samples_compute.py`, the `--resume` option of `src/lossy_compute.py`, the `%%script Rscript -` cells for the R scripts, the pixi tasks `exercise3`, `exercise4`, `exerciseA` and `compute-samples`, and the README entries.
- **Reviews.** Numbers in the notebook answers and in the report checked against the notebook outputs; the StructuralCost citation checked against the abstract and Sections 1–4 of the paper; edits to the report requested by the authors.
- **Problems in Claude Code's output found by the authors**: a Colab comment that would have told users without Drive to add `--resume`, which skips every committed result; a `--words` test option that would have overwritten `results/samples_ns.csv`; condition coefficients compared with each other although they are all relative to Baseline (4(d)); an explanation of the missing locality effect at λ = 2 that the keep probabilities contradict (0.61 at distance 0 against 0.08 at distance 4); the first 200 words of story 1 proposed for Exercise A(a), replaced by a random sample of words with a full 20-word window.
