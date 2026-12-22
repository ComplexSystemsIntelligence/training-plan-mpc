<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/training-plan-mpc/main/docs/_static/banner.png" alt="planmpc: keeping a periodized training plan on course, one day at a time"></p>

# Executing periodized training plans under uncertainty

[![tests](https://github.com/ComplexSystemsIntelligence/training-plan-mpc/actions/workflows/tests.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/training-plan-mpc/actions/workflows/tests.yml)
[![docs](https://img.shields.io/badge/docs-method%20%2B%20gallery-285780)](https://complexsystemsintelligence.github.io/training-plan-mpc)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ComplexSystemsIntelligence/training-plan-mpc/blob/main/notebooks/training_plan_mpc.ipynb)
[![code: MIT](https://img.shields.io/badge/code-MIT-009E73.svg)](LICENSE)
[![data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-D55E00.svg)](https://creativecommons.org/licenses/by/4.0/)

A periodized training plan is written for an expected athlete but executed by the real one: sessions are
missed, loads are not executed exactly, and the athlete may adapt differently than assumed. **planmpc** keeps
the plan on course. The coach's periodization defines the target trajectory of a fitness–fatigue model, and
model predictive control (MPC) adjusts the next day's load so that the athlete stays close to it.

This repository holds the method, its Python implementation, the simulation data and the results of the article

> J. Abonyi. *Executing periodized training plans under uncertainty: constrained receding-horizon control of a
> fitness–fatigue model.* Manuscript, 2026.

**Documentation, method and example gallery:** https://complexsystemsintelligence.github.io/training-plan-mpc

## Results

<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/training-plan-mpc/main/docs/_static/fig3_benefit_and_cost.png" alt="Benefit and price of daily feedback" width="95%"></p>

- **Feedback is redundant when nothing goes wrong.** With perfect execution, MPC and an equally informed fixed
  plan give the same result.
- **It pays off as soon as something does.** Under combined execution error, missed sessions and model mismatch,
  the deviation from the plan was 56% lower on average, and 75% lower in the final four weeks.
- **The benefit has a price.** Part of it comes from replacing missed work. Two weights set how much is repaid and
  how much the daily prescription may fluctuate.
- **One to two weeks of look-ahead are enough.** Horizons of one to three days fail, and horizons beyond two weeks
  bring no further gain in this setting.

The study is a simulation with a simple model. It describes the behavior of the controller, not the training of
real athletes, and the limits are not medical thresholds.

## Installation and quick start

```bash
pip install git+https://github.com/ComplexSystemsIntelligence/training-plan-mpc
```

```python
import planmpc as pm

season = pm.run_season("Combined", pm.primary_seed("Combined", 26))   # same disturbances for both strategies
season["MPC"]["command"]        # daily prescriptions with feedback
season["OpenLoop"]["executed"]  # loads executed under the fixed plan

few = pm.run_experiment("primary", reps=5)                            # five seasons per scenario
pm.summarize(few)
```

## Repository

| Path | Content |
|---|---|
| [`src/planmpc/`](src/planmpc) | the package: `model` (fitness–fatigue model), `plan` (macrocycle and settings), `controller` (MPC and fixed plan), `simulate`, `study` (scenarios and experiments), `plots` |
| [`results/`](results) | season-level outputs and summaries (CSV), settings and package versions (`config.json`) |
| [`figures/`](figures) | result figures of the article (PDF, PNG) |
| [`notebooks/`](notebooks) | the reproduction notebook with the complete implementation |
| [`examples/`](examples), [`docs/`](docs) | the example gallery and the documentation site |
| [`tools/`](tools) | `reproduce_results.py`, `make_figures.py`, `make_notebook.py`, `make_brand.py` |

## Reproducing the article

```bash
git clone https://github.com/ComplexSystemsIntelligence/training-plan-mpc && cd training-plan-mpc
pip install -r requirements-article.txt && pip install -e .
python tools/reproduce_results.py     # all simulations
python tools/make_figures.py
```

All random seeds are fixed. Computation times depend on the machine; all other results are reproducible.

## Author and funding

János Abonyi, HUN-REN–PE Complex Systems Monitoring Research Group, University of Pannonia, Veszprém, Hungary.

This work was supported by the National Research, Development and Innovation Office (NKFIH) of Hungary under
grant ADVANCED_26 – 157695.

## Citation and licence

Please cite the article and this repository ([`CITATION.cff`](CITATION.cff)). Code: MIT. Data: CC BY 4.0.
