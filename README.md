# Online scheduling for serverless systems

How long should an idle container stay warm when the next request time is unknown?

Suppose a job finishes at time 4 and the next arrives at time 6. Keeping the container warm costs two idle time units. Shutting it down saves those units, but the next job must wait for a cold start if no other container is available.

```mermaid
flowchart LR
    A["Job finishes at t = 4"] --> B["Keep container warm"]
    A --> C["Shut container down"]
    B --> D["Next job starts at t = 6"]
    C --> E["Next job arrives at t = 6"]
    E --> F["One unit of startup time"]
    F --> G["Job starts at t = 7"]
```

This repository contains a Python discrete-event simulator, scheduling policies and archived experiments. The associated [ICDCN 2026 paper](https://doi.org/10.1145/3772290.3772308) gives online guarantees for cost and worst-case response time under its model assumptions, including competitive bounds of $1+\epsilon$ and $O(1/\epsilon)$ respectively. It also establishes lower bounds. The repository includes a separate exploratory reinforcement learning implementation.

**Authors** · Grady Thompson, Mohammad Shahrad and Sathish Gopalakrishnan

[Paper](https://doi.org/10.1145/3772290.3772308) · [Simulator guide](tradeoff/README.md) · [Scheduling policies](tradeoff/tradeoff/schedulers/) · [Reference tests](tradeoff/tests/test_scripts/test_schedules.py)

## Run a simulation

From the repository root, use Python 3.11 in an activated virtual environment. The following commands install the simulator dependencies, run the FIFO baseline on 341 jobs and check all five conventional policies.

```sh
cd tradeoff
python -m pip install -r requirements-simulator.txt
python -m tradeoff.run FIFO_c10 js2 1 --output-dir runs
python -m unittest discover -s tests/test_scripts -v
```

Open `runs/FIFO_c10_js2.txt`. The first line gives the total container cost, 2,330 time units. Each subsequent line gives a job ID and its queue delay. The largest delay is two time units. Use a separate output directory to preserve the archived experiments.

## What the experiments show

On the saved `js2` workload, [KJD2 with ε = 0.7](tradeoff/result_data/KJD2_e0.7_js2.txt) used 1,189 units of container time. [FIFO](tradeoff/result_data/FIFO_c10_js2.txt) used 2,330. Both had a maximum queue delay of two units. KJD2 uses information about job durations. The comparison describes this workload and these settings.

![Total container time versus maximum queue delay for four scheduling policies and a shared FIFO baseline](docs/comparison.svg)

The figure uses [saved results](tradeoff/result_data/) for nine values of ε per KJD and UJD policy. The simulator measures queue delay as completion time minus arrival time and execution duration. A job’s response time also includes execution. The paper gives the precise theoretical objectives.

[Regenerate the figure](tradeoff/README.md#regenerate-the-figure) · [Reproducibility notes](tradeoff/README.md#reproducibility)

## Read the implementation

| Component | Code |
|---|---|
| Event processing and container accounting | [Controller](tradeoff/tradeoff/system/controller.py), [simulated system](tradeoff/tradeoff/system/simulated_system.py) |
| First-in, first-out baseline | [FIFO](tradeoff/tradeoff/schedulers/FIFO.py) |
| Known job durations | [KJD1](tradeoff/tradeoff/schedulers/KJD1.py), [KJD2](tradeoff/tradeoff/schedulers/KJD2.py) |
| Unknown job durations | [UJD1](tradeoff/tradeoff/schedulers/UJD1.py), [UJD2](tradeoff/tradeoff/schedulers/UJD2.py) |
| Exploratory PPO scheduler | [Policy](tradeoff/tradeoff/schedulers/RL.py), [Gymnasium environment](tradeoff/tradeoff/util/env_RL_wrapper.py) |

## Citation

```bibtex
@inproceedings{thompson2026scheduling,
  title={Job Scheduling in Serverless Systems:
         Cost and Response Time Tradeoffs},
  author={Thompson, Grady and Shahrad, Mohammad
          and Gopalakrishnan, Sathish},
  booktitle={Proceedings of the 27th International
             Conference on Distributed Computing
             and Networking},
  pages={62--70},
  year={2026},
  doi={10.1145/3772290.3772308}
}
```
