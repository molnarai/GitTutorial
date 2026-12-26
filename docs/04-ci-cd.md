---
title: "4. CI/CD pipelines"
description: "Test every change and deploy to DEV, UAT and PROD automatically, with GitHub Actions and GitLab CI/CD."
weight: 5
---

# 4. CI/CD pipelines

**Goal.** Every push is tested without your help, and a merge into a long-running
branch updates its environment.

## 4.1 Concepts

- **Continuous integration (CI):** every change is combined with the common version
  soon and tested automatically.
- **Continuous delivery or deployment (CD):** what passed the tests is brought to an
  environment, either at the push of a button (*delivery*) or fully automatically
  (*deployment*).

A **pipeline** is the program that does this. It is described in a YAML file in the
repository, so it has a history and is reviewed like the code.

```mermaid
flowchart LR
  P["push or<br>pull/merge request"] --> T["test"]
  T -->|"failed"| X["stop, tell the author"]
  T -->|"passed"| Q{"which branch?"}
  Q -->|"feature"| N["nothing more"]
  Q -->|"develop"| D["deploy to DEV"]
  Q -->|"uat"| U["deploy to UAT"]
  Q -->|"main"| A["approval"] --> M["deploy to PROD"]
```

| Word | Meaning |
|------|---------|
| Job | a list of commands that run on one machine; it fails if a command fails |
| Runner | the machine or program that executes jobs |
| Trigger | the event that starts the pipeline: a push, a request, a clock, a button |
| Artifact | a file that a job leaves behind for people or for later jobs |
| Cache | files kept to save time, such as downloaded packages; they may vanish |
| Secret | a password or key that the pipeline needs and nobody should see |

Each job starts with a fresh machine or container that knows nothing about your
computer. That is the point: if it works there, it works elsewhere.

## 4.2 The first pipeline: test

Our project has two tests:

```python example=test_rides.py
from rides import average_minutes, read_rides


def test_average():
    rides = [{"minutes": 10.0}, {"minutes": 20.0}]
    assert average_minutes(rides) == 15.0


def test_read_rides():
    rides = read_rides("data/rides.csv")
    assert rides[0] == {"station": "Library", "minutes": 12.0}
```

On your computer you run `pip install -r requirements.txt` and `python -m pytest`.
The pipeline does the same:

🟦 `.github/workflows/ci.yml`

```yaml example=.github/workflows/ci.yml
name: CI
on:
  pull_request:
  push:
    branches: [develop, uat, main]

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install -r requirements.txt
      - run: python -m pytest
```

🟧 `.gitlab-ci.yml`

```yaml
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == "develop"
    - if: $CI_COMMIT_BRANCH == "uat"
    - if: $CI_COMMIT_BRANCH == "main"

default:
  image: python:3.13

test:
  stage: test
  variables:
    PIP_CACHE_DIR: $CI_PROJECT_DIR/.cache/pip
  cache:
    key:
      files: [requirements.txt]
    paths: [.cache/pip]
  script:
    - pip install -r requirements.txt
    - python -m pytest
```

Commit the file in a feature branch, push, and open a pull/merge request. The
result appears on its page within a minute or two.

🟦 **How to read it.** `on` lists the triggers. A job is a list of `steps`: `uses`
takes a prepared action, `run` executes a command. The machine is empty at first,
so `actions/checkout` has to fetch your repository.

🟧 **How to read it.** `workflow: rules` decides when there is a pipeline at all.
`image` names the container in which the commands run. Your repository is already
there. Every other top-level name, here `test`, is a job.

**When does it run?** For every pull/merge request, and after each merge into a
long-running branch. The second run is not superfluous: two changes that are
correct on their own can fail together.

**Make it count.** Now tell the platform that a request may be merged only after
this job has passed ([section 3.6](03-dev-uat-prod.md#36-protect-the-long-running-branches)).

## 4.3 Deploy to the environments

What "deploy" means depends on the project: copy files to a web server, install a
package, start a container. Keep it in a script. Then you can test it by hand, and
the pipeline stays short:

```bash example=deploy.sh
#!/bin/sh
# Build the report and upload it to the environment named in $TARGET.
set -eu
python rides.py data/rides.csv > report.txt
if [ -z "${DEPLOY_URL:-}" ]; then
  echo "DEPLOY_URL is not set for ${TARGET}; the report was built but not uploaded:"
  cat report.txt
  exit 0
fi
curl --fail --silent --show-error \
  --header "Authorization: Bearer ${DEPLOY_TOKEN}" \
  --upload-file report.txt "${DEPLOY_URL}/report.txt"
echo "Uploaded to ${TARGET}"
```

The pipeline chooses the environment from the branch:

🟦 `.github/workflows/ci.yml`, second job

```yaml example=.github/workflows/ci.yml
  deploy:
    needs: test
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    environment: ${{ github.ref_name == 'main' && 'prod' || github.ref_name == 'uat' && 'uat' || 'dev' }}
    concurrency: deploy-${{ github.ref_name }}
    env:
      TARGET: ${{ github.ref_name == 'main' && 'prod' || github.ref_name == 'uat' && 'uat' || 'dev' }}
      DEPLOY_URL: ${{ vars.DEPLOY_URL }}
      DEPLOY_TOKEN: ${{ secrets.DEPLOY_TOKEN }}
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: ./deploy.sh
```

🟧 `.gitlab-ci.yml`, additional job

```yaml example=.gitlab-ci.yml
deploy:
  stage: deploy
  environment:
    name: $TARGET
  resource_group: $TARGET
  script:
    - ./deploy.sh
  rules:
    - if: $CI_PIPELINE_SOURCE != "push"
      when: never
    - if: $TARGET == "prod"
      when: manual
    - if: $TARGET
```

🟧 The rules at the top of the file now also set `TARGET`:

```yaml example=.gitlab-ci.yml
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == "develop"
      variables:
        TARGET: dev
    - if: $CI_COMMIT_BRANCH == "uat"
      variables:
        TARGET: uat
    - if: $CI_COMMIT_BRANCH == "main"
      variables:
        TARGET: prod
```

What to notice:

- 🟦 `needs: test` holds the deployment back until the tests have passed.
- 🟧 The stages `build`, `test` and `deploy` exist by default and run in this
  order, so the deployment waits for the tests.
- 🟦 `concurrency` prevents two deployments to the same place at the same time.
- 🟧 `resource_group` prevents two deployments to the same place at the same time.
- **The same script serves all three environments.** Only the settings differ. A
  script of its own for PROD would be the one that nobody has tested.
- **PROD waits for a person.** The table shows how.

| | 🟦 GitHub | 🟧 GitLab |
|-|-----------|-----------|
| Environments are at | *Settings → Environments* | *Operate → Environments* |
| Approval for PROD | *Required reviewers* in the environment `prod` | `when: manual`; a Maintainer presses ▶ in the pipeline |
| Limits | on the plans Free, Pro and Team only in public repositories | restricting who may press it: `main` is protected, so only those allowed to merge there |

🟦 Without required reviewers, the approval of the pull request from `uat` into
`main` is your last gate. That is enough for many projects.

## 4.4 Settings and secrets

The script needs an address and a token. Neither belongs into the repository.

🟦 *Settings → Environments → prod → Environment secrets* for `DEPLOY_TOKEN`, and
*Environment variables* for `DEPLOY_URL`. Values that are the same everywhere go to
*Settings → Secrets and variables → Actions*.

🟧 *Settings → CI/CD → Variables → Add variable*. Choose the *Environment scope*, for
example `prod`, so that each environment has its own value of the same variable.
Mark tokens as **Masked and hidden**, and as **Protected**.

🟧 **Protected** variables reach only pipelines on protected branches and tags. This is
what you want for a deployment, and it is also the most frequent cause of an empty
variable in a feature branch.

Rules for secrets:

- Never print them. Both platforms replace known secrets by `***` in the log, but
  not a changed form of them, such as Base64.
- Whoever may change the pipeline file on a branch that receives a secret can read
  that secret. Restrict it to the protected branches.
- Create a token for this one purpose, with the smallest rights and an end date.
- 🟦 Pull requests from forks receive no secrets. Do not work around this with
  `pull_request_target`, unless you know exactly what you are doing.

## 4.5 Runners

🟦 `ubuntu-latest` is a virtual machine of GitHub. For your own hardware, install a
*self-hosted runner*. Use one only with private repositories: in a public one,
strangers could run their code on your machine through a pull request.

🟧 gitlab.com offers shared runners. On a server of your organization, the
administrators provide them, and a job chooses one by `tags`.

🟧 **On the ARC GitLab server** every job needs a tag, or it stays *pending* forever:
`classes` for courses, `research` for research projects. The runners execute the
commands directly in a shell, so `image` has no effect. Start a container yourself:

```yaml
test:
  stage: test
  tags: [classes]
  script:
    - podman run --rm -v "$CI_PROJECT_DIR":/work:Z -w /work docker.io/library/python:3.13
      sh -c "pip install -r requirements.txt && python -m pytest"
```

## 4.6 When a pipeline fails

1. Open the failed job and read the log **from the first error**, not from the end.
2. Run the same command on your computer. If it fails there too, it is an ordinary
   bug.
3. If it works on your computer, look for a difference: a file you did not commit, a
   package missing in `requirements.txt`, another version, upper and lower case in
   file names, an empty variable.
4. Correct it, commit, push. The pipeline starts again by itself.

| Symptom | Likely cause |
|---------|--------------|
| No pipeline at all | the file has the wrong name or place, or no trigger fits |
| 🟧 Job stays *pending* | no runner has the tags of the job |
| *Permission denied* for a script | `git add --chmod=+x deploy.sh` is missing |
| A secret is empty | wrong environment, or the branch is not protected |
| Fails only sometimes | the test depends on time, order or the network |

🟦 The extension *GitHub Actions* for VS Code, or the program
[actionlint](https://github.com/rhysd/actionlint), finds mistakes before you push.

🟧 *Build → Pipeline editor* checks the file while you type and shows the resulting
jobs.

A red pipeline on `develop` comes before all other work. If the team gets used to
red, the tests are worthless.

## 4.7 ⚖️ Similarities and differences

| | 🟦 GitHub Actions | 🟧 GitLab CI/CD |
|-|-------------------|-----------------|
| File | any number in `.github/workflows/` | `.gitlab-ci.yml`, which can `include` others |
| Order of jobs | parallel, unless `needs` says otherwise | by `stage`, or `needs` |
| Prepared parts | actions, `uses:` | components, templates, `include:` |
| Repository is checked out | by a step | automatically |
| Condition of a job | `if:` | `rules:` |
| Branch name | `github.ref_name` | `$CI_COMMIT_BRANCH` |
| Commit | `github.sha` | `$CI_COMMIT_SHA` |
| Limit per job | 6 hours on GitHub's machines, 5 days on your own | 60 minutes by default, can be changed |

Actions of other people are programs with access to your repository. Prefer those of
known publishers. For strict safety, name the exact commit in place of a version:
`uses: owner/action@3f2a91c…`.

## 4.8 Other systems

Pipelines need not come from the platform that hosts the repository. An external
system is told about each push, does its work and reports the result back to the
pull/merge request. You meet them in larger organizations and in older projects.
The concepts of this chapter apply to all of them; for the details, see their own
documentation:

| System | Documentation |
|--------|---------------|
| Jenkins, runs on your own server | [jenkins.io/doc/book/pipeline](https://www.jenkins.io/doc/book/pipeline/) |
| CircleCI | [circleci.com/docs](https://circleci.com/docs/) |
| Azure Pipelines | [learn.microsoft.com/azure/devops/pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/) |
| Buildkite | [buildkite.com/docs](https://buildkite.com/docs) |

For a new project, begin with the system that is built into your platform. It needs
no second account and no second place for secrets.

## 4.9 Exercises

- **E4.1** Copy the folder `examples/bike-share` into a repository of your own, with the
  branches `develop` and `main`, and let the first pipeline run.
- **E4.2** Break a test on purpose in a feature branch and open a pull/merge request. Where
  do you see the failure? Can you still merge?
- **E4.3** Add a job that checks the style of the code with `ruff check .`, parallel to the
  tests.
- **E4.4** A colleague suggests writing the deployment token into the pipeline file, "the
  repository is private anyway". Give two reasons against it.
- **E4.5** Your project has no UAT. What do you delete?

Solutions are in [appendix B](08-solutions.md#chapter-4).
