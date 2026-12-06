# Experiment Plan — P04 Call Center with Callback Option

How the analysis part of the description is carried out (notebook §8–§10).

## 1. Run settings

| Setting | Value |
|---|---|
| Type | Terminating simulation (ρ > 1 at every factor level) |
| Replication | One 8-hour shift, T = 480 min, start empty, close the doors at T, run until empty |
| Confidence level | 95 % (α = 0.05) |
| Initial estimate | Pilot of n₀ = 10 replications |
| Error margin | β = 2 min (absolute half-width) for the average delay in each queue |
| Master seed | `BASE_SEED = 331` |

## 2. Random numbers

Replication `r` uses `numpy.random.SeedSequence([331, r]).spawn(4)`: independent streams for
arrivals, service times, callback choices and callback delays. Service time and callback choice are drawn
when a call arrives, so call *i* of replication *r* is identical in every configuration
(**common random numbers**). Effects and sensitivity results are therefore paired comparisons.

## 3. Interface

```python
run_replication(n_agents=5, cb_threshold=3, seed=0, *, keep_trace=False, keep_calls=False,
                keep_log=False, **overrides) -> dict
run_many(n_reps, start=0, **cfg) -> pandas.DataFrame        # one row per replication
confidence_interval(x, alpha=0.05) -> dict                   # mean, std, half_width, lower, upper
n_star(s, n0, beta, alpha=0.05) -> int
replicate_until_precise(cfg, targets, beta, start_df=None) -> pandas.DataFrame
```

## 4. Confidence intervals

X̄(n) ± t(n−1, 1−α/2) · S(n)/√n over independent replications, for every queue:
hold queue, callback list, delay before service (all calls, direct, callback); and for the other outputs
(time in system, time averages, utilization, % within 5 min, % callbacks).

## 5. Replications for an error margin β

n*(β) = min { i ≥ n₀ : t(i−1, 1−α/2) · √(S²(n₀)/i) ≤ β }   (equation (9.2) of the course slides)

The slides also give the approximation i ≥ S²(n)(z₁₋α/₂/β)², and the course's M/M/1 notebook and exercises use i ≥ S²(n)(t(n−1,1−α/2)/β)². All three are compared in the notebook (§9): for β = 2 min they give 228, 225 and 300 replications; we use (9.2) and verify the half-widths afterwards.

Sequential procedure: compute n* for each target delay, take the largest, run the missing replications,
recompute; repeat until every half-width ≤ β.

| Result | Value |
|---|---|
| Pilot half-width (delay before service) | 10.9 min |
| Formulas for β = 2 min | (9.2): 228 · slide approximation with z: 225 · M/M/1 notebook with t(n₀−1): 300 |
| n* for β = 0.5 / 1 / 2 / 3 / 5 min | 3597 / 901 / 228 / 103 / 39 |
| Chosen β | 2 min (≈ 3 % of the mean) |
| Base case | 228 replications; all half-widths ≤ 2 min |
| Other configurations | 126 (c = 6) to 364 (c = 4); all run with N = 364 |

## 6. Factor experiments

2² full factorial on c ∈ {4, 6} and K ∈ {3, 5}, plus c = 5 at both thresholds (3 × 2 = 6 configurations),
N = 364 replications each with common random numbers.

Effects per replication (Rᵢ = design point i: 1 = (4,3), 2 = (6,3), 3 = (4,5), 4 = (6,5)):

* e_c = [(R₂ − R₁) + (R₄ − R₃)] / 2
* e_K = [(R₃ − R₁) + (R₄ − R₂)] / 2
* e_cK = [(R₄ − R₃) − (R₂ − R₁)] / 2

then a 95 % t-interval over the replications; significant if the interval excludes 0.

Additional analyses:
* **Sensitivity** (base case, same seeds): callback delay Uniform(8, 12) (A3′); priority for callbacks (A5′).
* **Staffing**: c = 7 and c = 8 with K = 3 as a recommendation.
* **Callback probability** (p = 0, 0.3, 1) for c = 4…8: does the callback option change the total delay?
* **Threshold by arrival period** (c = 6): where the lower threshold helps the 5-minute service level.
* **Live animation** of the running SimPy model (`tools/live_animation.py`).

## 7. Outputs

| File | Content |
|---|---|
| `results/pilot_replications.csv`, `results/pilot_ci.csv` | pilot runs and CIs |
| `results/beta_n_star_table.csv` | n* for several β |
| `results/base_case_replications.csv`, `results/base_case_ci_adjusted.csv` | 228 base-case runs and adjusted CIs |
| `results/factorial_replications.csv`, `results/factorial_ci.csv`, `results/factorial_effects.csv` | factor experiment |
| `results/sensitivity_assumptions.csv`, `results/staffing_c4_to_c8.csv`, `results/callback_probability_effect.csv`, `results/threshold_by_arrival_period.csv`, `results/beta_method_comparison.csv` | extra analyses |
| `figures/ci_pilot.png`, `figures/ci_halfwidth_vs_n.png`, `figures/factor_*.png`, `figures/B_t_Q_t_all_configurations.png` | plots |
