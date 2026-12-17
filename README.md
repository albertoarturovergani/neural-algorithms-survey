# Extracting Algorithms from Neural Data: A Computational Taxonomy of Representations and Transformations

This repository contains Python source and reproduction instructions for the Wilson–Cowan example in the survey (v0.37). All trajectories are simulated locally. The survey discusses ten methods. The example isolates two questions about state representation and graph inference on one fixed network.

## Quick start

Use a fresh CPython 3.12 environment. The reference build used CPython 3.12.14 on Windows with a CPU. The lockfile includes The Virtual Brain (TVB), its example data, and the scientific Python libraries used by the scripts. Use a short writable path and allow space for intermediate arrays. TVB also writes logs in the user profile.

Run these commands from the repository root. Activate the environment before installing dependencies.

```sh
python -m venv .venv
```

On Windows PowerShell use `.\.venv\Scripts\Activate.ps1`. On macOS or Linux use `source .venv/bin/activate`.

```sh
python -m pip install -r benchmark/requirements-lock.txt
python benchmark/run_all.py
```

The driver runs the stages in order, sets thread counts to one in its child processes, and checks the regenerated scores. A rerun replaces previous outputs under `benchmark/`. Keep a separate copy if comparing runs. Random seeds are defined in the scripts. Optimizer paths and timings can vary across platforms.

## What the scripts do

1. **Simulate and check the generator.** `simulate.py` constructs matched pulse and sham trajectories at two initial inhibition levels. It uses TVB's Wilson–Cowan model, deterministic Heun steps, zero transmission delays and the 76-region example connectivity. `check_tvb.py` compares the batched calculation with TVB Simulator runs. `diagnostics.py` checks the integration step.
2. **Forecast with known connectivity.** `fit.py` and `evaluate.py` cross the observed state with affine, sparse polynomial and neural updates. The clean lag uses an ideal unforced prehistory obtained by numerical inversion. `sensitivity.py` changes the measurement noise. `eeg.py` implements a synthetic observation model. The saved files include `scores.csv`, `differences.csv` and `sensitivity_summary.csv`.
3. **Infer links with connectivity withheld during estimation.** `graph_inputs.py` isolates the sham observations. `blind_fit.py` fits candidate dependencies and `graph_score.py` compares rankings and selected edges with the simulator. `graph_replicates.py`, `blind_slopes.py` and `score_slopes.py` repeat the forward-difference comparison across initial conditions and measurement noise. The target is the support of interregional excitatory weights. All batches use the same graph.
4. **Inspect stimulus propagation.** `stimulus_check.py` compares paired trials and inspects terms in the fitted update for inhibition.

## Recheck or redraw locally

After the full run, these commands verify saved trajectories and graph scores, redraw the benchmark figures, generate the ten model diagrams and build an offline, Italian-language graph explorer.

```sh
python benchmark/verify.py
python benchmark/verify_graph.py
python benchmark/plot.py
python benchmark/plot_graph.py
python atlas.py
python explore.py
```

The plotting scripts write Figure 4 and Figure 5 under `benchmark/`. The last two commands write `atlas.pdf`, `atlas.png` and `Esplora_grafo.html` at the repository root. Open the HTML file locally after generation. The repository excludes generated data, fitted models, results, figures and editorial material.

## Dependencies and provenance

The scripts load example assets from [tvb-data](https://github.com/the-virtual-brain/tvb-data) through [The Virtual Brain](https://www.thevirtualbrain.org/). Consult the respective projects for their terms. The model and inverse-activation implementation draw on [Wilson and Cowan (1972)](https://doi.org/10.1016/S0006-3495(72)86068-5), [Sanz Leon et al. (2015)](https://doi.org/10.1016/j.neuroimage.2015.01.002) and [Becker et al. (2016)](https://doi.org/10.1109/SPMB.2016.7846879).

OpenAI Codex assisted with the design, programming, execution, checks and documentation of this synthetic example.
