# Lossy-context surprisal on naturalistic and controlled data

Does a single forgetting rate λ fit reading times on both naturalistic text (Natural Stories) and controlled sentences (StructuralCost)? We compute lossy-context surprisal with GPT-2 and compare how well each λ fits the reading times on verbs in the two datasets.

## Quick start

Install [Pixi](https://pixi.sh) once. Download and extract this repository (or clone it) to a path without spaces, such as `~/Lossy-context-surprisal`. The bundled R launcher on macOS requires this. Open a terminal in the folder containing `pixi.toml` and run the following command.

```sh
pixi run all
```

This runs Exercises 1, 2, 3, 4 and Optional A in order. On the first run, allow internet access for the locked Python and R environment, the Natural Stories files and GPT-2. The lock file covers Apple Silicon macOS, x86-64 Linux and 64-bit Windows. The analysis uses the committed surprisal scores and refits the regressions on CPU. Exercise 4 fits the models for all ten additional samples per dataset, so its last R cell can take several minutes.

After the run, open the five executed notebooks in [html/](html/). The regression tables are written to [results/](results/). For the report, open the [compiled PDF](report/report.pdf). The command runs without opening browser tabs. The individual exercise tasks below open their HTML automatically.

To work through the notebooks cell by cell, use `pixi run lab`. To recompute the full set of GPT-2 scores, see [Recomputing Surprisals with Colab](#recomputing-surprisals-with-colab).

## Tasks

| Command | What it does |
| --- | --- |
| `pixi run get-data` | Download the data files missing from `data/` (run automatically by the tasks that need them) |
| `pixi run exercise1` | Natural Stories: predictors, areas of interest, `ns_verbs.csv` |
| `pixi run exercise2` | StructuralCost: predictions, `sc_verbs.csv` |
| `pixi run exercise3` | Natural Stories: mixed models in R, `ns_loglik.csv`, best λ |
| `pixi run exercise4` | StructuralCost: mixed models in R, `sc_loglik.csv`, best λ, comparison with Natural Stories, two additional checks |
| `pixi run exerciseA` | Optional exercise A: standard error of lossy surprisal, stratified sampling |
| `pixi run lab` | Open Jupyter Lab in the project environment to run the notebooks cell by cell |
| `pixi run compute` | Recompute all GPT-2 surprisals into `results/`, overwriting them (CPU in the pixi environment: several hours; for a GPU, use Colab below) |
| `pixi run compute-samples` | Recompute the memory samples of exercise A into `results/samples_ns.csv`, overwriting it (about 25 min on CPU) |
| `pixi run compute-checks` | Recompute the surprisals of the additional checks of exercise 4 into `results/checks/`, overwriting them (CPU: about 10 hours; for a GPU, use Colab below). Run `pixi run all` afterwards to rebuild the tables and refit the models |

## Recomputing Surprisals with Colab

There are two independent Colab notebooks. Open the one you need, select a GPU and run all cells. The last cell downloads a zip file; unzip it into `results/`.

| Notebook | What it recomputes | Download |
| --- | --- | --- |
| [colab_lossy.ipynb](https://colab.research.google.com/github/LeningradCowboys/Lossy-context-surprisal/blob/main/colab_lossy.ipynb) | Main surprisals, with `src/lossy_compute.py`: `results/ns/` and `results/sc_surprisal.csv` | `results.zip` |
| [colab_checks.ipynb](https://colab.research.google.com/github/LeningradCowboys/Lossy-context-surprisal/blob/main/colab_checks.ipynb) | Additional checks of exercise 4, with `src/checks_compute.py`: `results/checks/` | `checks.zip` |

## Layout

```
src/            get_data.py, features.py, predictors.py, lossy_compute.py, samples_compute.py, checks_compute.py, run_notebook.py
exercise1.ipynb Natural Stories
exercise2.ipynb StructuralCost
exercise3.ipynb Natural Stories: model fits
exercise4.ipynb StructuralCost: model fits, conclusion
exerciseA.ipynb Optional exercise A: how many samples?
colab_lossy.ipynb   recompute the main surprisals on Colab
colab_checks.ipynb  recompute the additional checks of exercise 4 on Colab
results/        GPT-2 surprisals (committed)
data/           StructuralCost (committed), Natural Stories (downloaded, not committed)
html/           HTML exports of the executed notebooks (committed)
```

## Rebuilding the report

The compiled PDF includes the AI-use and source-code appendices. After changing notebook or Python source, regenerate the listings with `pixi run python report/build_code_appendix.py` from the repository root. With a TeX distribution and latexmk installed, run `latexmk -cd -pdf report/report.tex` to rebuild the PDF.

## Data

- **Natural Stories** (Futrell et al., 2021): [languageMIT/naturalstories](https://github.com/languageMIT/naturalstories) at commit `4700daa`: `processed_RTs.tsv` and the UD parse `stories-aligned.conllx`.
- **StructuralCost** (Nusbaumer et al., 2026): [NAKALA, DOI 10.34847/nkl.7c467lyv](https://nakala.fr/10.34847/nkl.7c467lyv), CC BY-NC 4.0. `data/StructuralCost_critical.csv` and `data/StructuralCost_control.csv` are unmodified copies, included here so that the project does not depend on the availability of NAKALA.
