# Simulator guide

Run commands here, in the directory containing `pyproject.toml`. See the [project overview](../README.md) for the research question, paper and citation.

## Install

Use Python 3.11. For the simulator, create and activate a virtual environment.

```sh
python -m venv .venv
```

On Linux or macOS, run `source .venv/bin/activate`. In Windows PowerShell, run `.venv\Scripts\Activate.ps1`.

```sh
python -m pip install -r requirements-simulator.txt
```

The lightweight installation covers FIFO, KJD, UJD, tests and plots. For PPO and batch runs that include PPO, use `poetry install` with Poetry 2 and the committed lockfile. In that environment, prefix the Python commands with `poetry run`. Use only trusted configurations and model files. Configurations select Python modules dynamically.

## Run one policy

```sh
python -m tradeoff.run FIFO_c10 js2 1 --output-dir runs
python -m tradeoff.run KJD2_e0.7 js2 1 --output-dir runs
```

The positional arguments select a [configuration](model_config/), a [job set](job_sets/) and a startup duration in simulation time units. Omit the input file extensions. The first command uses up to ten FIFO containers and a one-unit startup delay.

Results go to `runs/<configuration>_<job_set>.txt`. The header records cumulative container time. Each row contains a job ID and its delay, including time spent waiting for startup. Preserve leading zeros in identifiers. Compare jobs by ID because output order follows the simulator.

**Use an explicit output directory.** Both commands retain the original default of `result_data/` when `--output-dir` is omitted. Matching filenames are overwritten. Startup duration is absent from the filename, so use separate directories for different durations.

To run all configurations with the full Poetry installation, use `poetry run python -m tradeoff.run_all js2 1 --output-dir runs`.

## Test the simulator

```sh
python -m unittest discover -s tests/test_scripts -v
```

The tests run FIFO, KJD1, KJD2, UJD1 and UJD2 on small [reference workloads](tests/job_sets/). They compare cost and every job delay with the [original expectations](tests/expected/). They also check a full FIFO workload, an idle gap, distinct text IDs, duplicate detection and a separate output directory. Test outputs live in temporary directories.

The [CI workflow](../.github/workflows/simulator.yml) targets Linux and Windows with Python 3.11. It installs the core package, runs the tests and example, renders the comparison and checks that tracked files remain unchanged. PPO training is outside this suite.

## Regenerate the figure

```sh
python -m tradeoff.results.comparison --output runs/comparison.svg
```

The [plotting code](tradeoff/results/comparison.py) reads 37 archived schedules for `js2`. It checks the job IDs against the workload, extracts cost and maximum delay, and repeats the same FIFO point in each panel. The [published figure](../docs/comparison.svg) can be rebuilt directly from these files.

## Reproducibility

The small reference cases check exact outcomes. Larger simulations can produce different schedules on repeated runs. The simulator uses sets of container objects, so traversal order can affect which container receives a job when choices tie. Compare a new run with the archived measurements before drawing conclusions. No scheduling or tie-breaking rule was changed for this cleanup.

The repository preserves the original workloads, outputs and trained models. The paper contains the formal performance analysis. The plotted maximum queue delay is a workload statistic.

## Exploratory reinforcement learning

The [training script](tradeoff/util/RL_train_all.py) uses Stable-Baselines3 PPO and a [custom environment](tradeoff/util/env_RL_wrapper.py). It requests 400,000 training steps per model. Although filenames vary by reward ratio, the current batch script passes a fixed reward cost ratio of 1 to the environment. Filenames alone cannot establish which settings produced the archived models.

Training writes models and configurations. Use a separate working copy before retraining. The standalone `RL_train_test` experiment also expects its own model and configuration when run in evaluation mode. The lightweight example requires neither.
