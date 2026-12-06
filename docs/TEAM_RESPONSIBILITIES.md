# Team Responsibilities — P04 (Hüseyin & Arda)

This file shows which team member presents and answers questions on which part of the project, and who uploads
which files. Technical details: [MODEL_SPEC.md](MODEL_SPEC.md), [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md); every
requirement of the project description: [REQUIREMENTS_CHECKLIST.md](REQUIREMENTS_CHECKLIST.md).

## 1. Areas of responsibility

| | Hüseyin — **Design and model** | Arda — **Experiments and results** |
|---|---|---|
| Notebook | §1 Problem and load analysis · §2 Assumptions · §3 Event graph and event flowcharts · §4 Setup · §5 SimPy model · §6 Single replication, B(t)/Q(t)/P(t) · §7 Verification (18 checks) · Abstract and §12 Conclusions | §8 Replications and confidence intervals · §9 Number of replications for β · §10 Factor experiments, effects, sensitivity, staffing, additional experiments · §11 Animations (bonus: replay and live window) |
| Files | `figures/event_graph.*`, `figures/event_flowcharts.*`, `tools/draw_event_graph.py`, `tools/draw_flowcharts.py`, `docs/MODEL_SPEC.md`, presentation | `results/*.csv`, `tools/live_animation.py`, `figures/animation.gif`, `exports/`, results table in the README |
| Presentation | Slides 1–9 (problem, overload, assumptions, event graph, flowcharts, SimPy, verification, base case) | Slides 10–16 (confidence intervals, β, factors, effects, staffing, animation, conclusions) |
| Review | Reads Arda's analysis sections | Compares Hüseyin's model with the event graph |

The two parts are connected by a single function: `run_replication(...)` (see EXPERIMENT_PLAN §3).

## 2. Order of the uploads

The files are uploaded in the following order, which follows the sections of the notebook and the person
responsible for them.

| Step | Uploaded by | Content | Commit message |
|---|---|---|---|
| 1 | Hüseyin | README, requirements, .gitignore, docs | `Add project documentation and model specification` |
| 2 | Hüseyin | Event graph, event flowcharts, drawing scripts | `Add event graph and event flowcharts` |
| 3 | Hüseyin | Notebook §1–§7, base-case figures, verification | `Add SimPy model, output statistics and verification` |
| 4 | Arda | Notebook §8–§9, confidence intervals, β analysis | `Add replications, confidence intervals and beta analysis` |
| 5 | Arda | Notebook §10, factor experiments | `Add factor experiments and sensitivity analysis` |
| 6 | Arda | Notebook §11, animations | `Add 2D animations (bonus)` |
| 7 | Hüseyin | Final notebook (abstract + conclusions) | `Add abstract and conclusions; final notebook` |
| 8 | Arda | HTML/PDF export | `Add HTML and PDF exports` |
| 9 | Hüseyin | Presentation | `Add presentation` |
| 10 | Arda | Results in the README, completed checklist | `Add results to README; complete checklist` |
| 11 | Hüseyin | `v1.0` tag and release | — |

## 3. Working rules

1. The repository is **private**; the instructor or the research assistants are added as collaborators if they ask.
2. Each member uploads his own steps with his own GitHub account.
3. The main notebook is never edited by two people **at the same time**; it is uploaded in turn (steps 3 → 4 → 5 → 6 → 7). The intermediate versions are the same final notebook executed up to that section.
4. The notebook is uploaded with its outputs (the figures must be visible); `nbstripout` is not used.
5. No file above 50 MB (the largest files are the HTML/PDF exports and the notebook, ≈ 4–5 MB; the animation GIF is ≈ 2 MB).

## 4. Information for the research assistants

As required by the project description, the group members and the project title are sent to the research
assistants by e-mail, with the instructor in cc. To be confirmed: the delivery and demo dates (the description
shows 2025 dates), the way of delivery (e-mail, LMS or GitHub link) and the length of the presentation.
