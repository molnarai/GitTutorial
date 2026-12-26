---
title: "B. Solutions to the exercises"
description: "Solutions and hints for the exercises of all chapters."
weight: 9
---

# B. Solutions to the exercises

Many exercises have more than one good answer.

## Chapter 1

**E1.1** For example: which version is the current one? What exactly changed between two
versions? Why was this line changed, and by whom?

**E1.2** For example: "Map shows no stations in Firefox. *What happens:* the map is empty.
*How to see it:* open the page `/map` in Firefox 140. *Expected:* 38 stations, as in
Chrome. *Done when:* the stations appear in both browsers."

**E1.3** Commits and pushes always. Branches for larger changes, such as a rewritten
chapter. A pull/merge request if your advisor should comment. Issues can be a simple list.

**E1.4** Three requests: the bug fix first, because it is small and urgent; then the
renamed variables, which are easy to check on their own; then the map.

## Chapter 2

**E2.1** The commit ids will differ:

```console
$ mkdir todo && cd todo && git init -q
$ echo "Buy bread" > todo.txt && git add todo.txt && git commit -qm "Start the list"
$ echo "Call Ben" >> todo.txt && git commit -qam "Add a call"
$ echo "Read chapter 3" >> todo.txt && git commit -qam "Add homework"
$ git log --oneline
458e772 Add homework
37fec6e Add a call
00a5d08 Start the list
```

**E2.2** Remove it from the repository only, and ignore it from now on:

```console
$ echo "private" > notes.txt && git add notes.txt && git commit -qm "Add notes"
$ git rm --cached notes.txt
rm 'notes.txt'
$ echo "notes.txt" >> .gitignore && git add .gitignore && git commit -qm "Stop tracking notes"
$ ls
notes.txt
todo.txt
```

The old commit still contains the file. If it was a secret and already pushed, treat it as
known.

**E2.3** As in section 2.7. The steps are: two branches, the same line, two commits,
`git merge`, edit, `git add`, `git commit`.

**E2.4** `git add` the two files and commit. Then `git add` the third one and commit again.
If the changes are within one file, `git add -p` asks for each part.

**E2.5** `git pull` is `git fetch` followed by a merge into your current branch. Use
`git fetch` to look first: `git log HEAD..origin/main` then shows what is new.

**E2.6** `git revert COMMIT`, then `git push`. It adds an opposite commit, and your
colleague receives it with the next `git pull`. Changing the published history would
bring the two copies apart.

## Chapter 3

**E3.1** DEV and PROD, thus `develop` and `main`. UAT is worthwhile when a customer
approves each version.

**E3.2** A branch from `develop`, a request into `develop`, then `develop` into `uat`, a
second look by the reviewers, and `uat` into `main`. If `develop` already contains work that
must not go to UAT yet, the branch can start from `uat` and be merged into `uat`; then merge
`uat` back into `develop` at once.

**E3.3** Yes, it works:

```console new
$ mkdir repair && cd repair && git init -q
$ echo "version 1" > app.txt && git add app.txt && git commit -qm "Version 1"
$ git switch -q -c develop
$ echo "version 2" > app.txt && git commit -qam "Version 2"
$ git switch -q main
$ git merge -q --squash develop && git commit -qm "Release 2 (squashed)"
Squash commit -- not updating HEAD
$ git switch -q develop
$ git merge -q -m "Connect the histories" main
$ echo "version 3" > app.txt && git commit -qam "Version 3"
$ git switch -q main
$ git merge --squash develop
Updating 0729b2a..6e1a368
Fast-forward
Squash commit -- not updating HEAD
 app.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

The merge made the squashed commit a common ancestor of both branches. But you have to
think of it after every release. A merge commit does it by itself.

**E3.4** The server refuses the push. GitHub answers with *GH013: Repository rule violations
found*, GitLab with *You are not allowed to push code to protected branches on this
project*.

**E3.5** Create a branch from `main`, correct the error, let the pipeline test it, merge
into `main`. Then merge `main` into `uat` and `develop`. The unfinished work in `develop`
is not touched.

## Chapter 4

**E4.1** Create the repository, copy the folder including the hidden files, and push both
branches. Without `DEPLOY_URL`, the deployment only prints the report.

**E4.2** On the page of the request, below the description. Whether you can merge depends on
the rules: without a required check, a red pipeline is only a warning.

**E4.3** Add a second job next to `test`:

🟦 `.github/workflows/ci.yml`

```yaml
jobs:
  style:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: pip install ruff
      - run: ruff check .
```

🟧 `.gitlab-ci.yml`

```yaml
style:
  stage: test
  script:
    - pip install ruff
    - ruff check .
```

Should the deployment wait for it as well?

- 🟦 Write `needs: [test, style]` in the job `deploy`.
- 🟧 It does so already, because of the order of the stages.

**E4.4** Everyone who can read the repository, now or later, has the token, and it stays in
the history after its removal. Besides, all environments would share it, and you could not
change it without a commit.

**E4.5** The branch `uat`, its environment, and its lines in the pipeline:

- 🟦 `uat` in the list `branches` and in the two expressions that choose the environment
- 🟧 the rule for `uat` in `workflow`

## Chapter 5

**E5.1** Five numbers of bikes with three seeds: 15 jobs, and one that collects.

**E5.2** The commit, the parameters, the seed, the version of the data and the versions of
the packages.

**E5.3** No. The error rises to about 6.9, above the limit of 6.0, although it is still
better than the baseline:

```text
error 6.86, limit 6.0, baseline 7.59
The model is not good enough.
```

**E5.4** Save checkpoints and continue in a second run; split the work into independent
parts with a matrix; use your own runner; or hand the run to a cluster.

**E5.5** In a file system or object store close to the computer. Commit the program that
reads it, and a small file with path, date and checksum of the version you used, by hand or
with DVC.

## Chapter 6

**E6.1** Roles in a group are inherited by its repositories. Every student could read the
work of all others.

**E6.2** The commit ids prove what was pushed, and the server has a record of when. The date
inside a commit proves nothing, because it comes from the clock of the student's
computer. Whether a pushed but not submitted version counts is a question for the
syllabus.

**E6.3** Correct it in the template, release it to one test repository, then to all, and
tell the class what changed. Students who edited the file keep their version next to the
new one.

**E6.4** Only where no student can influence the pipeline: in a repository of the staff
that collects the submissions. Never in the student repositories, nor as a variable of the
whole group. And the submissions themselves must run without access to it.
