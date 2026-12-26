# Bike share

The example project of the [Git Tutorial](https://git-tutorial.molnar.ai). Copy this folder,
including the hidden files, into a repository of your own to try the pipelines.

| File | Chapter |
|------|---------|
| `rides.py`, `test_rides.py`, `data/rides.csv` | 4: a program and its tests |
| `deploy.sh` | 4: deployment to DEV, UAT, PROD |
| `simulate.py`, `collect.py` | 5: simulation with many parameters |
| `train.py`, `gate.py`, `params.json`, `data/demand.csv` | 5: training a model |
| `.github/workflows/` | the pipelines for GitHub Actions |
| `.gitlab-ci.yml`, `ci/` | the pipelines for GitLab CI/CD |

All data is invented; `make_data.py` wrote `data/demand.csv`.
