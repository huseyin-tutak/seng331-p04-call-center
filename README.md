# SENG 331 Term Project — P04: Call Center with Callback Option

Discrete-event simulation of a customer-support call center in which callers who find a long queue
may ask to be **called back** instead of waiting on hold. The model is specified as an **event graph**,
implemented in **Python + SimPy**, and delivered as one executed **Jupyter notebook** that contains the
event graph, all SimPy code, every required output, the statistical analysis and a 2D animation.

| | |
|---|---|
| **Main deliverable** | [`notebooks/P04_Call_Center_Callback.ipynb`](notebooks/P04_Call_Center_Callback.ipynb) |
| Same notebook as a web page / PDF | [`exports/P04_Call_Center_Callback.html`](exports/P04_Call_Center_Callback.html) · [`exports/P04_Call_Center_Callback.pdf`](exports/P04_Call_Center_Callback.pdf) |
| Event graph (course notation) | [`figures/event_graph.png`](figures/event_graph.png) (editable: [`event_graph.drawio`](figures/event_graph.drawio), [`tools/draw_event_graph.py`](tools/draw_event_graph.py)) |
| Process flowchart of each event | [`figures/event_flowcharts.png`](figures/event_flowcharts.png) |
| Presentation | [`presentation/P04_Presentation.pptx`](presentation/P04_Presentation.pptx) · [PDF](presentation/P04_Presentation.pdf) |
| Animations (bonus) | replay: [`figures/animation.gif`](figures/animation.gif) · live window on the running SimPy model: [`tools/live_animation.py`](tools/live_animation.py) |
| Requirement checklist | [`docs/REQUIREMENTS_CHECKLIST.md`](docs/REQUIREMENTS_CHECKLIST.md) |

## Team

| Member | Student ID | Responsibility |
|---|---|---|
| Hüseyin Tutak | 230205042 | Event graph, SimPy model, output statistics, B(t)/Q(t) plots, verification and validation (notebook §1–§7), final notebook, presentation |
| Arda Servet Usta | 230204050 | Replications and confidence intervals, replication count for β, factor experiments, sensitivity analysis, animation (notebook §8–§11), exports, results |

Responsibilities and upload order: [`docs/TEAM_RESPONSIBILITIES.md`](docs/TEAM_RESPONSIBILITIES.md).

## Key results

| Configuration (95 % CI, 364 replications) | Avg. delay before service (min) | Agent utilization | % served ≤ 5 min | % choosing callback |
|---|---|---|---|---|
| 4 agents, callback if queue > 3 | 134.4 ± 2.0 | 0.992 | 2.9 ± 0.1 | 28.8 |
| 4 agents, callback if queue > 5 | 134.4 ± 2.0 | 0.992 | 2.8 ± 0.1 | 28.4 |
| **5 agents, queue > 3 (base case)** | **61.2 ± 1.5** | **0.986** | **6.7 ± 0.4** | **27.7** |
| 5 agents, queue > 5 | 61.2 ± 1.5 | 0.986 | 6.1 ± 0.4 | 26.9 |
| 6 agents, queue > 3 | 17.6 ± 0.9 | 0.966 | 26.2 ± 1.7 | 21.9 |
| 6 agents, queue > 5 | 17.5 ± 0.9 | 0.966 | 23.9 ± 1.6 | 19.6 |

* **The system is overloaded in every configuration** (offered load 6.25 Erlang, ρ = 1.56 / 1.25 / 1.04), so it is modelled as a **terminating simulation** of an 8-hour shift with independent replications.
* **Replications:** pilot n₀ = 10; for an error margin **β = 2 min**, n* = 228 replications (base case) and up to 364 (other configurations).
* **Agents dominate:** 4 → 6 agents reduces the average delay by 116.8 ± 1.2 min. The **callback threshold** changes the total delay by only ≈ 1 second, and the callback option itself by less than 0.03 min for 4–5 agents (p = 0, 0.3, 1): callbacks redistribute the waiting, they do not add capacity.
* **Recommendation:** at least **7 agents** (≈ 3 min average delay, ≈ 80 % served within 5 min).
* **Verification:** 18 / 18 automatic checks pass, including a check that all 44,992 logged events of 24 runs follow the event graph, exact Little's-law identities and a comparison with the exact M/M/c (Erlang C) result.

| B(t): busy agents | Q(t) for 4, 5, 6 agents |
|---|---|
| ![B(t)](figures/B_t_base.png) | ![Q(t)](figures/Q_t_by_agents.png) |

![Animation](figures/animation.gif)

| Live animation of the running SimPy model |
|---|
| ![Live animation](figures/live_animation.png) |

## Problem (P04 inputs)

| Item | Value |
|---|---|
| Agents | 5, one caller at a time |
| Queue | FCFS |
| Interarrival time | Exponential, mean 1.2 min |
| Service time | Uniform(5, 10) min |
| Callback | 30 % of arriving callers opt for a callback if queue > 3; returned after ~10 min |
| Outputs | Avg. delay before service (queue + callback) · agent utilization · % served within 5 min |
| Factors | Number of agents (4, 6) · callback threshold (queue > 3 vs. > 5) |

All modelling assumptions (A1–A10) are listed in the notebook §2 and in [`docs/MODEL_SPEC.md`](docs/MODEL_SPEC.md).

## Event graph

![Event graph](figures/event_graph.png)

## Repository structure

```
├── notebooks/P04_Call_Center_Callback.ipynb   main deliverable (executed, with all outputs)
├── exports/                                   HTML and PDF of the executed notebook
├── figures/                                   event graph, B(t)/Q(t)/P(t), CI, factor plots, animation
├── results/                                   CSV tables of every experiment
├── presentation/                              slides (PPTX + PDF)
├── tools/                                     event graph and flowchart drawing, live_animation.py
├── docs/                                      model specification, experiment plan, checklist, team plan
├── requirements.txt
└── README.md
```

## How to run

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter lab
```

macOS / Linux:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter lab
```

Live animation (opens a window): `python tools/live_animation.py` (options `--agents`, `--threshold`, `--seed`, `--speed`; keys: space pause, +/- speed, R restart, Esc quit). It needs `tkinter`, which is part of Python on Windows and macOS (Linux: `sudo apt install python3-tk`).

Open `notebooks/P04_Call_Center_Callback.ipynb` and choose **Kernel → Restart Kernel and Run All Cells** (about 2–4 minutes depending on the computer; the GIF takes the longest). All random numbers derive from one seed, so every number and figure is reproduced exactly. Tested with Python 3.14 (SimPy 4.1.2, NumPy 2.5, pandas 3.1, SciPy 1.18, Matplotlib 3.11) and Python 3.13 (SimPy 4.1.1, NumPy 2.1, pandas 2.2, SciPy 1.14, Matplotlib 3.9): identical results. The notebook also runs on its own, without the rest of the repository (it creates the folders it needs and contains the event graph and the animation GIF).

## References

* SENG-331 Term Projects: Discrete-Event Simulation using SimPy (course handout; not included here).
* A. M. Law, *Simulation Modeling and Analysis*, McGraw-Hill.
* Course slides and notebooks SENG 331 (Week 2 DES, Weeks 3–4 event graphs, Weeks 7–8 output analysis).
* L. Schruben, "Simulation modeling with event graphs", *Communications of the ACM*, 26(11), 1983.
* SimPy documentation — https://simpy.readthedocs.io
