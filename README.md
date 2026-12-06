# SENG 331 Term Project — P04: Call Center with Callback Option

Discrete-event simulation of a customer-support call center in which callers who find a long queue
may ask to be **called back** instead of waiting on hold. The model is specified as an **event graph**,
implemented in **Python + SimPy**, and delivered as one executed **Jupyter notebook** that contains the
event graph and the SimPy code.

> Work in progress — results, exports and slides are added in later commits.

## Team

| Member | Student ID | Responsibility |
|---|---|---|
| Hüseyin Tutak | 230205042 | Event graph, SimPy model, output statistics, B(t)/Q(t) plots, verification and validation (notebook §1–§7), final notebook, presentation |
| Arda Servet Usta | 230204050 | Replications and confidence intervals, replication count for β, factor experiments, sensitivity analysis, animation (notebook §8–§11), exports, results |

Responsibilities and upload order: [`docs/TEAM_RESPONSIBILITIES.md`](docs/TEAM_RESPONSIBILITIES.md).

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

**Key modelling note.** The offered load is λ·E[S] = (1/1.2)·7.5 = 6.25 Erlang, so 4, 5 and 6 agents give
ρ = 1.56, 1.25 and 1.04: the system is overloaded in every configuration and has no steady state. We
therefore model a **terminating simulation** of one 8-hour shift and analyse independent replications.
Details: [`docs/MODEL_SPEC.md`](docs/MODEL_SPEC.md) and [`docs/EXPERIMENT_PLAN.md`](docs/EXPERIMENT_PLAN.md).

## What the project delivers

Every requirement of the project description and where it is satisfied: [`docs/REQUIREMENTS_CHECKLIST.md`](docs/REQUIREMENTS_CHECKLIST.md).

## Repository structure

```
├── notebooks/        main deliverable: P04_Call_Center_Callback.ipynb
├── figures/          event graph and all plots
├── results/          CSV tables of every experiment
├── exports/          HTML and PDF of the executed notebook
├── presentation/     slides
├── tools/            helper scripts (event graph, flowcharts, live animation)
├── docs/             model specification, experiment plan, checklist, team plan
├── requirements.txt
└── README.md
```

## How to run

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter lab
```

Then open the notebook and choose **Kernel → Restart Kernel and Run All Cells**.
