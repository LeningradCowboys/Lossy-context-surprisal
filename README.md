# Lossy-context surprisal on naturalistic and controlled data

Does a single forgetting rate λ fit reading times on both naturalistic text (Natural Stories) and controlled sentences (StructuralCost)? We compute lossy-context surprisal with GPT-2 and compare how well each λ fits the reading times on verbs in the two datasets.

This submission covers Exercises 1–4 and Optional Exercise A. Appendix B of the PDF contains the source code.

## Quick start

Requires [pixi](https://pixi.sh).

```bash
# Start in the extracted project directory, alongside pixi.toml.
pixi run exercise1   # runs the notebook, opens html/exercise1.html in the browser
pixi run exercise2   # same for html/exercise2.html
pixi run exercise3   # same for html/exercise3.html (fits the R models)
pixi run exercise4   # same for html/exercise4.html (fits the R models)
pixi run exerciseA   # same for html/exerciseA.html (optional exercise A)
# optional
pixi run lab         # opens Jupyter Lab to run the notebooks cell by cell
```

Each task opens the executed notebook as an HTML file in the browser and saves it in `html/`. The report is in `report/`.

To run the notebooks cell by cell, start Jupyter Lab with `pixi run lab` and open the link it prints. The notebooks then run in the project environment, where Python packages and R are installed.

The data are downloaded on the first run. The primary GPT-2 scores are in `results/`. Exercises 1 and A still use GPT-2 locally and download the model if needed. No GPU is required to run those notebooks.

## Tasks

| Command | What it does |
| --- | --- |
| `pixi run get-data` | Download the datasets into `data/` (automatic for Exercises 1, 2 and A) |
| `pixi run exercise1` | Natural Stories: predictors, areas of interest, `ns_verbs.csv` |
| `pixi run exercise2` | StructuralCost: predictions, `sc_verbs.csv` |
| `pixi run exercise3` | Natural Stories: mixed models in R, `ns_loglik.csv`, best λ |
| `pixi run exercise4` | StructuralCost: mixed models in R, `sc_loglik.csv`, best λ, comparison with Natural Stories |
| `pixi run exerciseA` | Optional exercise A: standard error of lossy surprisal, stratified sampling |
| `pixi run lab` | Open Jupyter Lab in the project environment to run the notebooks cell by cell |
| `pixi run compute` | Recompute all GPT-2 surprisals into `results/`, overwriting them (CPU in the pixi environment: several hours; for a GPU, use Colab below) |
| `pixi run compute-samples` | Recompute the memory samples of exercise A into `results/samples_ns.csv`, overwriting it (about 25 min on CPU) |

## Recomputing on a Colab GPU

Open [colab.ipynb in Colab](https://colab.research.google.com/github/LeningradCowboys/Lossy-context-surprisal/blob/main/colab.ipynb) and run all cells. It runs the same `src/lossy_compute.py` and downloads `results/` as a zip.

## Layout

```
src/            get_data.py, features.py, predictors.py, lossy_compute.py, samples_compute.py, run_notebook.py
exercise1.ipynb Natural Stories
exercise2.ipynb StructuralCost
exercise3.ipynb Natural Stories: model fits
exercise4.ipynb StructuralCost: model fits, conclusion
exerciseA.ipynb Optional exercise A: how many samples?
colab.ipynb     recompute the surprisals on Colab
results/        GPT-2 surprisals (committed)
data/           downloaded datasets (not committed)
html/           HTML exports of the executed notebooks (committed)
```

## Data

- **Natural Stories** (Futrell et al., 2021): [languageMIT/naturalstories](https://github.com/languageMIT/naturalstories) at commit `4700daa`: `processed_RTs.tsv` and the UD parse `stories-aligned.conllx`.
- **StructuralCost** (Nusbaumer et al., 2026): [NAKALA, DOI 10.34847/nkl.7c467lyv](https://nakala.fr/10.34847/nkl.7c467lyv), CC BY-NC 4.0.


## Additional checks

The Colab link points to the online repository, which can differ from this copy. `compute` and `compute-samples` overwrite the stored surprisals. Use a separate copy to run them, then run the notebooks again.

After running exercises 1–4 and A, from the project root run

```bash
pixi run python src/check_scores.py
pixi run python src/check_windows.py
pixi run Rscript src/paired.R
pixi run Rscript src/sensitivity.R
pixi run Rscript src/noise_fits.R
pixi run python src/report_figures.py
```

The window check recovers the 45.2% retention count from the original random streams. The pairwise intervals are unadjusted across the five predictors. The sensitivity table reports gains multiplied by 1,000. The primary models group Natural Stories by verb form and use the 456-reader verb screen on StructuralCost. See sensitivity.csv for alternative specifications. The repeated fits use exactly the same observations. The stored ns_runs and sc_runs contain 10 and 20 additional batches, respectively. The NS pooled analysis averages the ten 20-draw scores per position before standardisation. The SC expectation sums over all masks for each verb and its previous word. ns_last20.csv supplies the matched no-deletion benchmark. The paired comparison keeps the last 20 original positions of each 200-word mask at λ = 8 and 128 (ns_window200.csv and ns_window20_paired.csv). Each λ has a separate random stream. The gains in noise_loglik.csv and window_checks.csv are unscaled. The latter contains three item definitions and ten leave-one-story-out fits. These reuse the same scores. Multiply by 1,000 for the report. The optional command `pixi run python src/noise_compute.py` regenerates these additional predictions and overwrites their six source tables. It can take considerable time. The supplemental fits use those saved tables and do not require new GPT-2 inference.

The additional checks were run with Python 3.11, R 4.2.3 and lme4 1.1-35.1, and not in the pixi environment. They start from the stored surprisals.

## Reading the results

The original four-point grid selects 8 on both datasets. In the extension with 200 words available, Natural Stories favours weaker forgetting than StructuralCost. See Figure 3 and Table 3 of the report. At 20 words, 0.706 is the original scaled gain for λ = 8, 0.635 pools ten new batches, and 0.584 belongs to the paired experiment. The longer-window run has 20 draws per position at each finite λ.

## Report

The compiled PDF includes six pages of main text and references, an appendix on AI use, a code guide and source listings. The figure PDFs and listing.pdf are supplied. Compile from report/ with `latexmk -pdf report.tex`. After source edits, first regenerate listing.pdf with `python listing.py` in an environment containing reportlab and matplotlib. This optional typesetting step is separate from the experiment environment. Notebook source listings number code-only lines and mark the original cell numbers, counting markdown. Wrapped lines have a plus sign.
