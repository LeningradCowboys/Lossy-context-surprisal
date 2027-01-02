# Lossy-context surprisal on naturalistic and controlled data

Does a single forgetting rate λ fit reading times on both naturalistic text (Natural Stories) and controlled sentences (StructuralCost)? We compute lossy-context surprisal with GPT-2 and compare how well each λ fits the reading times on verbs in the two datasets.

## Quick start

The project runs with [pixi](https://pixi.sh), which installs Python, R and all packages by itself. Once pixi is installed, one command in the project folder runs all the exercises:

```bash
pixi run all
```

**1. Install pixi**, if `pixi --version` does not find it. Then open a new terminal.

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -c "irm -useb https://pixi.sh/install.ps1 | iex"
```

macOS or Linux:

```bash
curl -fsSL https://pixi.sh/install.sh | sh
```

**2. Get the project** (or unzip it, and open a terminal in the folder that contains `pixi.toml`):

```bash
git clone https://github.com/LeningradCowboys/Lossy-context-surprisal.git
cd Lossy-context-surprisal
```

**3. Run all the exercises**, or only one of them:

```bash
pixi run all
```

```bash
pixi run exercise4
```

Each exercise runs its notebook, saves the result in `html/` (for example `html/exercise4.html`) and opens it in the browser. `pixi run all` runs exercises 1, 2, 3, 4 and A in this order, so it opens five pages. On a recent laptop this takes about 5 minutes, plus the installation the first time. The final report is [report/report.pdf](report/report.pdf).

The first run needs an internet connection and about 6 GB of disk space, for the packages, the Natural Stories data and GPT-2. The environment is available for Windows, Linux (x86-64) and Macs with Apple Silicon.

To run the notebooks cell by cell, start Jupyter Lab with `pixi run lab` and open the link it prints. The notebooks then run in the project environment, where Python packages and R are installed.

The StructuralCost data are already in `data/`. The Natural Stories data are downloaded from GitHub on the first run.

No GPU is needed to run the notebooks. The GPT-2 surprisals were computed in advance and saved in `results/`; the notebooks load them and run the analyses. Exercises 1 and A also run GPT-2 on a few examples, which works on a CPU. To recompute the surprisals, see [Recomputing Surprisals with Colab](#recomputing-surprisals-with-colab).

## Tasks

| Command | What it does |
| --- | --- |
| `pixi run all` | Run exercises 1, 2, 3, 4 and A, one after the other |
| `pixi run get-data` | Download the data files missing from `data/` (run automatically by the tasks that need them) |
| `pixi run exercise1` | Natural Stories: predictors, areas of interest, `ns_verbs.csv` |
| `pixi run exercise2` | StructuralCost: predictions, `sc_verbs.csv` |
| `pixi run exercise3` | Natural Stories: mixed models in R, `ns_loglik.csv`, best λ |
| `pixi run exercise4` | StructuralCost: mixed models in R, `sc_loglik.csv`, best λ, comparison with Natural Stories, two additional checks |
| `pixi run exerciseA` | Optional exercise A: standard error of lossy surprisal, stratified sampling |
| `pixi run lab` | Open Jupyter Lab in the project environment to run the notebooks cell by cell |
| `pixi run compute` | Recompute all GPT-2 surprisals into `results/`, overwriting them (CPU in the pixi environment: several hours; for a GPU, use Colab below) |
| `pixi run compute-samples` | Recompute the memory samples of exercise A into `results/samples_ns.csv`, overwriting it (about 25 min on CPU) |
| `pixi run compute-checks` | Recompute the surprisals of the additional checks of exercise 4 into `results/checks/`, overwriting them (CPU: about 10 hours; for a GPU, use Colab below). Run `pixi run exercise4` afterwards to refit the models |

## Recomputing Surprisals with Colab

There are two independent Colab notebooks. Open the one you need, select a GPU and run all cells. The last cell downloads a zip file; unzip it into `results/`.

| Notebook | What it recomputes | Download |
| --- | --- | --- |
| [colab_lossy.ipynb](https://colab.research.google.com/github/LeningradCowboys/Lossy-context-surprisal/blob/main/colab_lossy.ipynb) | Main surprisals, with `src/lossy_compute.py`: `results/ns/` and `results/sc_surprisal.csv` | `results.zip` |
| [colab_checks.ipynb](https://colab.research.google.com/github/LeningradCowboys/Lossy-context-surprisal/blob/main/colab_checks.ipynb) | Additional checks of exercise 4, with `src/checks_compute.py`: `results/checks/` | `checks.zip` |

## Layout

```
exercise1.ipynb      Natural Stories
exercise2.ipynb      StructuralCost
exercise3.ipynb      Natural Stories: model fits
exercise4.ipynb      StructuralCost: model fits, conclusion, additional checks
exerciseA.ipynb      Optional exercise A: how many samples?
colab_lossy.ipynb    recompute the main surprisals on Colab
colab_checks.ipynb   recompute the additional checks of exercise 4 on Colab
src/                 Python scripts used by the notebooks and by the tasks above
results/             GPT-2 surprisals and tables for the regressions (committed)
data/                StructuralCost (committed), Natural Stories (downloaded, not committed)
html/                HTML exports of the executed notebooks (committed)
report/              report (PDF and LaTeX source)
```

## Rebuilding the report

After a change in a notebook or in `src/`, update the code listing of the report, then compile it (this needs LaTeX with latexmk):

```bash
pixi run python report/build_code_appendix.py
latexmk -cd -pdf report/report.tex
```

## Data

- **Natural Stories** (Futrell et al., 2021): [languageMIT/naturalstories](https://github.com/languageMIT/naturalstories) at commit `4700daa`: `processed_RTs.tsv` and the UD parse `stories-aligned.conllx`.
- **StructuralCost** (Nusbaumer et al., 2026): [NAKALA, DOI 10.34847/nkl.7c467lyv](https://nakala.fr/10.34847/nkl.7c467lyv), CC BY-NC 4.0. `data/StructuralCost_critical.csv` and `data/StructuralCost_control.csv` are unmodified copies, included here so that the project does not depend on the availability of NAKALA.
