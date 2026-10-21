# Forecasting research prototype (internal codename withheld)

- slug: acme-forecasting-rnd
- employer: Acme Analytics
- type: r&d
- public_name: none
- period: 2025-01 – 2025-04
- stack: Python, PyTorch, scikit-learn
- repos:
  - path: ~/code/forecast-lab
    last_logged: e41f0d2
- confidentiality: never use the codename; never imply production

## Entries

### Forecast evaluation harness (2025-03)
- id: acme-forecasting-rnd-2025-03-eval-harness
- status: approved
- source: commits
- problem: model comparisons were done by hand in notebooks and couldn't be reproduced
- action: built a backtesting harness that runs every candidate model on the same 18 months of history and reports MAPE per segment
- result: model comparisons became reproducible and went from days of notebook work to one command | source: own workflow
- evidence: forecast-lab, commits a0b1c2d..e41f0d2
- tags: roles=[ml, ai], keywords=[Machine Learning, PyTorch, scikit-learn, Model Evaluation, Python]
- bullet: Made forecasting model comparisons reproducible, turning **days of notebook work into one command**, by building a backtesting harness that scores every candidate model on 18 months of history.
- bullet_short: Turned days of notebook model comparisons into **one command** with a backtesting harness.
- interview: walk-forward splits; MAPE per customer segment. Expect: "Why MAPE and not RMSE?"
