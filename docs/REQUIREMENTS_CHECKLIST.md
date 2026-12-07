# Requirements Checklist — P04

Every requirement of the project description, where it is satisfied, and who owns it.
**H** = Hüseyin, **A** = Arda. "§" = section of `notebooks/P04_Call_Center_Callback.ipynb`.

## General deliverables

| ID | Requirement | How it is satisfied | Where | Owner | Done |
|---|---|---|---|---|---|
| G1 | Draw the event graph of the problem | 8 events in the notation of the course slides (Week 3–4): S = available agents, {Q++} / {Q--, S--}, delay near the tail, wavy line with condition, dashed cancelling edge; event and edge tables; process flowchart per event | §3, `figures/event_graph.png` (+ `.svg`, `.drawio`), `figures/event_flowcharts.png` | H | ☑ |
| G2 | Implement the discrete-event program in Python with SimPy | `CallCenter` class, `simpy.Resource` for the agents, processes for arrivals and calls | §5 | H | ☑ |
| G3 | Jupyter notebook with proper comments and explanations | Every one of the code cells is preceded by a markdown explanation and contains comments (checked automatically); executed with all outputs saved | whole notebook | H + A | ☑ |
| G4 | The notebook includes both the event graph and the SimPy code | Event graph and flowcharts stored as cell **attachments** (visible even if only the .ipynb is opened); all SimPy code inside the notebook, including the code of the live animation (`%%writefile`) | §3, §5 | H | ☑ |
| G5 | Present the design and the implementation in class | 15 slides with speaker notes, animation | `presentation/` | H + A | ☑ |

## Outputs required for every project

| ID | Requirement | For P04 | Where | Owner | Done |
|---|---|---|---|---|---|
| O1 | Average delay in each queue | Hold queue and callback list; also by call type; additionally the hold-queue delay of waiting calls only (course M/M/1 notebook definition) | §6, §8, §9, §10.2 | H | ☑ |
| O2 | Average time in system | departure − original arrival | §6, §8, §10.2 | H | ☑ |
| O3 | Time-average number in each queue | Q̄ (hold queue), P̄ (callback list) | §6, §8, §10.2 | H | ☑ |
| O4 | Time-average number in system | avg(Q + B) and avg(Q + B + P) | §6, §8, §10.2 | H | ☑ |
| O5 | Server utilization for each servicing point | Agent pool, and each agent individually | §6, §8, §10.2 | H | ☑ |
| O6 | B(t) plot for each servicing point | B(t) base case; B(t) for all 6 configurations | §6.1, §10.2 | H | ☑ |
| O7 | Q(t) plot for each queue | Q(t) and P(t); Q(t) for 4, 5, 6 agents; all configurations | §6.2, §6.3, §10.2 | H | ☑ |

## Analysis required for every project

| ID | Requirement | For P04 | Where | Owner | Done |
|---|---|---|---|---|---|
| E1 | Multiple replications with an initial estimate; CIs for the average delay in each queue at a stated level | n₀ = 10, 95 % t-CIs for every queue delay | §8 | A | ☑ |
| E2 | Best number of replications for an error margin β; adjusted CIs | β = 2 min, n* by equation (9.2) of the slides compared with the two approximations used in the course, sequential procedure, 228 replications, adjusted CIs | §9 | A | ☑ |
| E3 | Impact of the selected factors on key outcomes | 2² factorial + base, effects with CIs, interaction plots, interpretation | §10 | A | ☑ |

## P04-specific items

| ID | Requirement | How | Where | Owner | Done |
|---|---|---|---|---|---|
| P1 | 5 agents, one caller each; FCFS queue | `simpy.Resource(capacity=5)` | §4, §5 | H | ☑ |
| P2 | Arrivals exponential, mean 1.2 min | `rng.exponential(1.2)`; KS test in V4 | §5, §7 | H | ☑ |
| P3 | Service Uniform(5, 10) min | `rng.uniform(5, 10)`; KS test in V4 | §5, §7 | H | ☑ |
| P4 | 30 % opt for callback if queue > 3 | `state.Q > K` and Bernoulli(0.30) | §5, §7 | H | ☑ |
| P5 | Callbacks returned after ~10 min | 10 min (A3); Uniform(8, 12) tested | §5, §10.4 | H / A | ☑ |
| P6 | Output: avg. delay before service (queue + callback) | start − original arrival (A8) | §6, §8, §9, §10 | H / A | ☑ |
| P7 | Output: utilization of agents | time average of B(t) / c | §6, §8, §10 | H / A | ☑ |
| P8 | Output: % of calls served within 5 min | delay ≤ 5 (A9), also hold-queue wait alone ≤ 5; histogram | §6, §6.4, §8, §10 | H / A | ☑ |
| P9 | Factor: number of agents (4, 6) | design points 1–4 | §10 | A | ☑ |
| P10 | Factor: callback threshold (queue > 3 vs. > 5) | K = 3, 5 | §10 | A | ☑ |

## Bonus and logistics

| ID | Requirement | How | Where | Owner | Done |
|---|---|---|---|---|---|
| B1 | +10 % bonus: 2D or 3D animation | Two 2D animations: a replay (`figures/animation.gif`) and a live window that runs the SimPy model step by step (`tools/live_animation.py`) | §11.1, §11.2, slide 14 | A | ☑ |
| L1 | E-mail group and project title to the research assistants (cc the instructor) | see `docs/TEAM_RESPONSIBILITIES.md` | — | H | ☐ |
| L2 | Delivery on the announced date | tag `v1.0` + GitHub Release | GitHub | H + A | ☐ |
| L3 | Demo in the last two weeks of term | slides + rehearsal | — | H + A | ☐ |

## Quality items we added

| ID | Item | Where | Owner | Done |
|---|---|---|---|---|
| Q1 | All assumptions listed with reasons | §2, `docs/MODEL_SPEC.md` | H | ☑ |
| Q2 | Overload (ρ > 1) analysis and terminating-simulation design (course bank example, Week 7–8) | §1.1, §2, §6.3, check V6 | H | ☑ |
| Q3 | 18 automatic verification and validation checks, incl. an exact event-graph legality check of every logged event and Erlang C | §7 | H | ☑ |
| Q4 | Reproducible: one master seed, `requirements.txt`, Restart & Run All | §4 | H + A | ☑ |
| Q5 | Sensitivity of the open assumptions A3, A5 | §10.4 | A | ☑ |
| Q6 | Staffing recommendation (7–8 agents) | §10.5 | A | ☑ |
| Q9 | Effect of the callback option itself (p = 0, 0.3, 1) and of the threshold by arrival period | §10.6, §10.7 | A | ☑ |
| Q10 | Process flowcharts of all events (course Week 3–4) | §3.3, `figures/event_flowcharts.png` | H | ☑ |
| Q7 | HTML and PDF export of the executed notebook | `exports/` | A | ☑ |
| Q8 | Names and student IDs in the notebook title, README and slides | §0, README, slide 1 | H + A | ☑ |
