---
title: "5. Pipelines for experiments and machine learning"
description: "Run simulations with many parameters, train models, keep results traceable, and know when a pipeline is the wrong tool."
weight: 6
---

# 5. Pipelines for experiments and machine learning

**Goal.** You can start a series of simulation runs or a training from the
repository, and for every result you can say which code, data and parameters
produced it.

## 5.1 An experiment is not a test

| | Software pipeline | Experiment pipeline |
|-|-------------------|---------------------|
| Starts | with every push | when you decide, or on a schedule |
| Question | does it still work? | what is the answer? |
| Result | passed or failed | numbers, tables, a model |
| Duration | minutes | minutes to days |
| Repetition | the same every time | many parameters, many random seeds |

The pipeline gives an experiment three things: a clean environment, a record of
what was run, and many runs in parallel.

**The recipe for a reproducible result:**

```text
result = code + parameters + data + environment + random seed
         commit  in Git      version  packages     recorded
```

- The **code** is a commit. Never run an experiment with changes that are not
  committed.
- **Parameters** are in a file in Git, or they are inputs that the program writes
  into its result.
- The **data** has a version or a checksum ([section 5.4](#54-data-and-models-do-not-belong-in-git)).
- The **environment** is a list of packages with versions, or a container image.
- The **random seed** is a parameter like any other. One seed is an anecdote; use
  several and show the spread.

## 5.2 A simulation with many parameters

How many bikes does a station need? The program
[simulate.py](https://github.com/molnarai/GitTutorial/blob/main/examples/bike-share/simulate.py)
simulates customers who arrive at random, and counts those who find no bike. It
takes everything it needs as arguments, and writes one file per run:

```console new no-test
$ python simulate.py --bikes 8 --seed 1
{'bikes': 8, 'days': 100, 'seed': 1, 'customers': 24195, 'lost': 5980}
```

We want three numbers of bikes with three seeds each. A **matrix** makes nine jobs
out of one description. A last job collects the results:

```mermaid
flowchart LR
  B["button:<br>100 days"] --> R1["8 bikes, seed 1"]
  B --> R2["8 bikes, seed 2"]
  B --> R3["…"]
  B --> R9["12 bikes, seed 3"]
  R1 --> C["collect<br>one table"]
  R2 --> C
  R3 --> C
  R9 --> C
```

🟦 `.github/workflows/simulate.yml`

```yaml example=.github/workflows/simulate.yml
name: Simulation
on:
  workflow_dispatch:
    inputs:
      days:
        description: Simulated days per run
        type: number
        default: 100

permissions:
  contents: read

jobs:
  simulate:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    strategy:
      fail-fast: false
      max-parallel: 4
      matrix:
        bikes: [8, 10, 12]
        seed: [1, 2, 3]
    env:
      DAYS: ${{ inputs.days }}
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: >-
          python simulate.py --days "$DAYS"
          --bikes ${{ matrix.bikes }} --seed ${{ matrix.seed }}
      - uses: actions/upload-artifact@v7
        with:
          name: run-${{ matrix.bikes }}-${{ matrix.seed }}
          path: results/

  collect:
    needs: simulate
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/download-artifact@v8
        with:
          pattern: run-*
          path: results
          merge-multiple: true
      - run: python3 collect.py | tee -a "$GITHUB_STEP_SUMMARY"
```

🟧 `ci/simulate.yml`

```yaml example=ci/simulate.yml
simulate:
  stage: test
  needs: [test]
  timeout: 30 minutes
  parallel:
    matrix:
      - BIKES: ["8", "10", "12"]
        SEED: ["1", "2", "3"]
  script:
    - python simulate.py --days "$DAYS" --bikes "$BIKES" --seed "$SEED"
  artifacts:
    paths: [results/]
    expire_in: 30 days
  rules:
    - if: $EXPERIMENT == "simulate"

collect:
  stage: test
  needs: [simulate]
  script:
    - python collect.py | tee summary.md
  artifacts:
    paths: [summary.md, results/]
    expire_in: 90 days
  rules:
    - if: $EXPERIMENT == "simulate"
```

🟧 The main file `.gitlab-ci.yml` includes it, together with the training of section
5.3, and defines the inputs:

```yaml example=.gitlab-ci.yml
variables:
  EXPERIMENT:
    value: "none"
    options: ["none", "simulate", "train"]
    description: "Experiment to run in this pipeline"
  DAYS:
    value: "100"
    description: "Simulated days per run"

include:
  - local: ci/simulate.yml
  - local: ci/train.yml
```

🟧 To allow pipelines started by hand in every branch, add one more line to the rules
of `workflow`: `- if: $CI_PIPELINE_SOURCE == "web"`.

**Start it.**

🟦 *Actions → Simulation → Run workflow*. Choose the branch and the number of days. The
button appears only when the file is in the default branch.

🟧 *Build → Pipelines → New pipeline*. Choose the branch, set `EXPERIMENT` to
`simulate`, and enter the number of days.

The result of the nine runs:

| Bikes | Runs | Lost customers | Lowest | Highest |
|------:|-----:|---------------:|-------:|--------:|
| 8 | 3 | 24.8% | 24.7% | 25.0% |
| 10 | 3 | 12.8% | 12.5% | 13.2% |
| 12 | 3 | 5.2% | 5.1% | 5.3% |

The spread between the seeds is small compared with the difference between the
rows, so the conclusion is safe: twelve bikes lose about one customer in twenty.

- 🟦 The table appears on the page of the run, because it was added to
  `$GITHUB_STEP_SUMMARY`. The files are under *Artifacts*.
- 🟧 The table is in the artifacts of the job `collect`, under *Browse*.
- 🟦 `fail-fast: false` lets the other runs finish when one fails. A failed parameter
  is a result, too.
- **Inputs go through an environment variable into the script**, as `"$DAYS"`. Pasted
  directly into the command, an input could contain another command.
- **Artifacts expire.** Copy results you want to publish to a permanent place.

## 5.3 Training a model

A training is an experiment with one more step: a **gate** that decides whether the
new model is good enough. Our model predicts the rentals per hour from the hour,
the temperature and the day of the week. The parameters are in a file:

`params.json`

```json example=params.json
{
  "seed": 1,
  "test_share": 0.25,
  "trees": 100,
  "max_depth": 8,
  "max_error": 6.0
}
```

`train.py` writes the model and a file `metrics.json` with the error, the error of a
simple baseline, the commit, the checksum of the data and the parameters. `gate.py`
stops the pipeline if the model is worse than the limit or the baseline:

🟦 `.github/workflows/train.yml`

```yaml example=.github/workflows/train.yml
name: Training
on:
  workflow_dispatch:
  schedule:
    - cron: "17 5 * * 1"        # Mondays, 05:17 UTC
  pull_request:
    paths: [train.py, params.json, requirements-train.txt, data/demand.csv]

permissions:
  contents: read

jobs:
  train:
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install -r requirements-train.txt
      - run: python train.py
      - run: python gate.py
      - uses: actions/upload-artifact@v7
        if: always()
        with:
          name: model-${{ github.sha }}
          path: model/
          retention-days: 30
```

🟧 `ci/train.yml`

```yaml example=ci/train.yml
train:
  stage: test
  timeout: 1 hour
  script:
    - pip install -r requirements-train.txt
    - python train.py
    - python gate.py
  artifacts:
    when: always
    name: model-$CI_COMMIT_SHORT_SHA
    paths: [model/]
    expire_in: 30 days
  rules:
    - if: $EXPERIMENT == "train"
    - if: $CI_PIPELINE_SOURCE == "schedule"
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
      changes: [train.py, params.json, requirements-train.txt, data/demand.csv]
```

The log ends with:

```text
error 2.96, baseline 7.59
error 2.96, limit 6.0, baseline 7.59
The model passes.
```

**An experiment as a pull/merge request.** Change `max_depth` in a branch and open a
request. The pipeline trains with the new value. The page then shows the changed
parameter next to the result, colleagues can comment, and the decision is recorded.
Close requests that did not help without merging; they are a record of what you
tried.

**On a schedule.** Training again every week shows whether the model still fits new
data.

- 🟦 The schedule is in the file and runs only in the default branch. In a public
  repository it is turned off after 60 days without activity.
- 🟧 The schedule is created under *Build → Pipeline schedules*, for one branch.

**From model to product.** Use the environments of
[chapter 3](03-dev-uat-prod.md): a model that passes the gate goes to DEV, is
compared with the current one in UAT, and reaches PROD after an approval.
**Deploy the model that was tested.** Do not train again for PROD, or you deliver a
model that nobody has examined.

## 5.4 Data and models do not belong in Git

Git keeps every version forever, and every clone downloads all of them. A file of
500 MB that changes ten times makes a repository of 5 GB. GitHub warns above 50 MiB
and refuses files above 100 MiB.

| Size and kind | Place |
|---------------|-------|
| Small tables, a few MB, rarely changed | Git |
| Images, slides, single large files | [Git LFS](https://git-lfs.com): Git keeps a pointer, the server the file |
| Large data with versions | [DVC](https://doc.dvc.org): Git keeps a checksum, a storage of your choice the data |
| Very large or confidential data | a file system or an object store near the computer; note path, date and checksum |
| Models and metrics | artifacts for a while, then a model registry |

Confidential data, for instance about persons, does not go to the machines of a
public platform at all, not even for the duration of a job. Use a runner of your
organization.

## 5.5 Long runs and GPUs

The machines of the platforms are made for tests. They have few cores, usually no
GPU, and a time limit.

| Need | Solution |
|------|----------|
| More than the time limit | save checkpoints and continue in the next run, or use your own runner |
| A GPU | your own runner on a machine with a GPU, or paid runners |
| Hundreds of runs, many hours | a cluster with a scheduler such as SLURM |

**With a cluster, the pipeline only gives the order.** A runner that may submit jobs
executes a short job, and the scheduler does the work:

```bash
sbatch --parsable --export=ALL,COMMIT="$COMMIT" train.sbatch
```

Do not let the pipeline wait for hours until the cluster job ends; it occupies a
runner only to wait. Let the cluster job report when it is done: it writes the
results and the commit to the shared storage, and a small second pipeline collects
them.

**Do not waste.** Try with a tiny configuration first (`--days 1`). Set a time limit
on every job. Limit the number of parallel jobs, because others use the same
machines.

## 5.6 Tracking tools

With ten runs, a table in the summary is enough. With hundreds, use a tool that
records parameters, metrics and models and draws the comparisons.

- **[MLflow](https://mlflow.org/docs/latest/)** is open source and runs on your own
  server.
- 🟧 GitLab contains [model experiments](https://docs.gitlab.com/user/project/ml/experiment_tracking/)
  and a model registry, which understand the MLflow client.
- **[CML](https://cml.dev)** writes metrics and plots as a comment into the
  pull/merge request.

Whatever you use: record the commit id with every run. It is the link between a
number in your paper and the code that produced it.

## 5.7 ⚖️ Similarities and differences

| | 🟦 GitHub Actions | 🟧 GitLab CI/CD |
|-|-------------------|-----------------|
| Start by hand | `workflow_dispatch` with typed inputs | *New pipeline* with variables |
| Matrix | `strategy: matrix`, up to 256 jobs | `parallel: matrix`, up to 200 jobs |
| Limit parallel runs | `max-parallel` | number of runners, or `resource_group` |
| Results between jobs | upload and download an artifact | passed on automatically |
| Summary on the page | `$GITHUB_STEP_SUMMARY` | as a file in the artifacts |
| Built-in experiment tracking | none | model experiments, model registry |

## 5.8 Common mistakes

- **The result cannot be repeated.** The seed was not set, or a package got a new
  version. Print seed and versions at the start of each run.
- **All runs overwrite the same file.** Put the parameters into the file name, as
  `bikes8-seed1.json`.
- **The pipeline commits results into the repository.** The history fills with
  numbers, and each commit can start the next pipeline. Use artifacts.
- **The gate looks at the training data.** Then every model passes. Measure with data
  the model has never seen.
- **The limit is raised until the model passes.** Changes of `max_error` deserve a
  review of their own.

## 5.9 Exercises

- **E5.1** Extend the matrix by 14 and 16 bikes. How many jobs will run?
- **E5.2** Your colleague sends a plot: "made with the new version". What do you need to
  know in order to repeat it?
- **E5.3** Set `max_depth` to 1 in a branch and open a pull/merge request. Does the model
  pass the gate?
- **E5.4** One run takes nine hours. Name two ways to do it in spite of a limit of six.
- **E5.5** The training data is 40 GB and grows daily. Where do you keep it, and what do you
  commit?

Solutions are in [appendix B](08-solutions.md#chapter-5).
