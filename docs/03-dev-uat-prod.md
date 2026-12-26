---
title: "3. Software development: DEV, UAT, PROD"
description: "Two or three environments with the long-running branches develop, uat and main, short-lived feature branches, and protected branches."
weight: 4
---

# 3. Software development: DEV, UAT, PROD

**Goal.** You can organize a project with a version for developers, one for
review and one for users, and you know why some branches must never be squashed.

## 3.1 Environments and branches

An **environment** is a place where the software runs. Most projects need two or
three:

| Environment | Who uses it | Branch | Contains |
|-------------|-------------|--------|----------|
| **DEV**, development | the developers | `develop` | the latest work, combined |
| **UAT**, user acceptance testing (optional) | reviewers, customers, the instructor | `uat` | a snapshot for review |
| **PROD**, production | everybody | `main` | the final product |

Each environment has one branch. What is in the branch is what runs in the
environment, so the question "which version do the users have?" has an exact
answer.

```mermaid
flowchart LR
  F1["12-short-rides"] -->|"pull/merge request"| D["develop<br>DEV"]
  F2["14-map"] -->|"pull/merge request"| D
  D -->|"snapshot for review"| U["uat<br>UAT"]
  U -->|"approved"| M["main<br>PROD"]
  D -.->|"without UAT"| M
```

**Do you need UAT?** Yes, if someone outside the development team must approve a
version while the developers go on working. Otherwise merge `develop` directly
into `main`. You can add `uat` later.

## 3.2 Two kinds of branches

| | Long-running | Short-lived |
|-|--------------|-------------|
| Names | `develop`, `uat`, `main` | `12-short-rides`, `fix-empty-file` |
| Life | as long as the project | hours to a few days |
| Belongs to | the team | one developer, one task |
| Starts from | | `develop` |
| Ends | never | merged into `develop`, then deleted |
| Direct commits | no, only through pull/merge requests | yes |
| Squash when merging | **never** | allowed |

Set up the long-running branches once:

```bash
git switch main
git switch -c develop && git push -u origin develop
git switch -c uat     && git push -u origin uat
```

Make `develop` the default branch of the repository. New clones then start there,
and new pull/merge requests propose it as their target. One consequence: "closes
the issue" (section 1.5) then happens at the merge into `develop`.

🟦 *Settings → General → Default branch*

🟧 *Settings → Repository → Branch defaults*

## 3.3 A feature from start to end

```bash
git switch develop && git pull          # start from the latest common version
git switch -c 12-short-rides            # one task, one developer
# ... edit, git add, git commit, repeat ...
git push -u origin 12-short-rides       # then open a request into develop
```

While you work, others merge into `develop`. Take their changes into your branch
every day, and certainly before the review:

```bash
git fetch
git merge origin/develop                # solve conflicts here, in your own branch
```

After the review, merge the request and delete the branch. Both platforms offer
the deletion next to the merge button. Nothing is lost: its changes
are in `develop`.

If a branch lives longer than a week, the task was too big. Split it.

## 3.4 From DEV to UAT to PROD

**To UAT.** When `develop` is in a state worth showing, open a pull/merge request
from `develop` into `uat` and merge it. The reviewers now see a fixed snapshot,
while work in `develop` goes on.

**Problems found in UAT.** Correct them like any other task: a branch from
`develop`, a request into `develop`, then `develop` into `uat` again. Do not repair
anything in `uat` directly, or the correction will be missing in the next version.

**To PROD.** When the reviewers approve, merge `uat` into `main`. Give the version a
name with a **tag**, a label that does not move:

```bash
git switch main && git pull
git tag -a v1.2.0 -m "Map and corrected averages"
git push origin v1.2.0
```

In a common scheme, `v1.2.0` counts incompatible changes, new functions and
corrections, in this order.

🟦 *Releases → Draft a new release* adds a description and files to a tag.

🟧 *Deploy → Releases → New release* adds a description and files to a tag.

**Emergency in PROD.** If a serious error cannot wait for the normal way, create a
branch from `main`, correct it, and merge it into `main`. Then merge `main` back
into `uat` and `develop` at once, so that the error does not return with the next
release.

## 3.5 Never squash between long-running branches

Three ways of merging are on offer in a pull/merge request:

| Way | What arrives in the target | Good for |
|-----|----------------------------|----------|
| Merge commit | all commits, and one commit that joins the two histories | `develop` → `uat` → `main` |
| Squash | one new commit with the sum of the changes | feature → `develop` |
| Rebase | copies of all commits, in a straight line | feature → `develop`, if the team wants it |

Squash and rebase create **new** commits. Git no longer knows that both branches
contain the same work. For a feature branch this does not matter, because it is
deleted. A long-running branch goes on, and trouble begins with the second
release. Try it:

```console
$ mkdir squash && cd squash && git init -q
$ echo "version 1" > app.txt && git add app.txt && git commit -qm "Version 1"
$ git switch -q -c develop
$ echo "version 2" > app.txt && git commit -qam "Version 2"
$ git switch -q main
$ git merge -q --squash develop && git commit -qm "Release 2 (squashed)"
Squash commit -- not updating HEAD
```

The first release worked. Now the second one:

```console
$ git switch -q develop
$ echo "version 3" > app.txt && git commit -qam "Version 3"
$ git switch -q main
$ git merge --squash develop
Auto-merging app.txt
CONFLICT (content): Merge conflict in app.txt
Squash commit -- not updating HEAD
Automatic merge failed; fix conflicts and then commit the result.
```

A conflict, although nobody ever changed `main` by hand. Git compares both
branches with their last common commit, and that is still *Version 1*. From
there, `main` went to 2 and `develop` went to 3: two different changes of the
same line. Every further release repeats this, with more and more files.

The same steps with real merges:

```console new
$ mkdir merge && cd merge && git init -q
$ echo "version 1" > app.txt && git add app.txt && git commit -qm "Version 1"
$ git switch -q -c develop
$ echo "version 2" > app.txt && git commit -qam "Version 2"
$ git switch -q main
$ git merge -q --no-ff -m "Release 2" develop
$ git switch -q develop
$ echo "version 3" > app.txt && git commit -qam "Version 3"
$ git switch -q main
$ git merge --no-ff -m "Release 3" develop
Merge made by the 'ort' strategy.
 app.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git log --oneline --graph
*   422ee65 Release 3
|\
| * c171d4f Version 3
* | 9e83352 Release 2
|\|
| * ae4b68f Version 2
|/
* aa1e6fc Version 1
```

No conflict. After the merge commit *Release 2*, the last common commit is
*Version 2*, and only the new change is left to combine.

**If it has already happened:** merge `main` into `develop` once with a real merge
commit, and solve the conflicts there, usually in favor of `develop`. From then on
the histories are connected again.

**"This branch is 1 commit behind `main`."** You will see this about `develop` after
each release. The one commit is the merge commit itself. It contains no change
that `develop` lacks, so you can ignore the message.

## 3.6 Protect the long-running branches

Rules that depend on memory are broken on a Friday evening. Let the platform
enforce them. The aim for `develop`, `uat` and `main`:

- nobody commits or pushes directly;
- changes arrive through pull/merge requests;
- tests have passed, and a second person has approved;
- nobody can delete the branch or overwrite its history.

### 🟦 On GitHub

*Settings → Rules → Rulesets → New ruleset → New branch ruleset*

1. Name it, for example *Long-running branches*, and set *Enforcement status* to
   *Active*.
2. Under *Target branches*, add `develop`, `uat` and `main`.
3. Keep *Restrict deletions* and *Block force pushes* on.
4. Turn on *Require a pull request before merging* and choose the number of
   approvals. Alone, choose 0: you cannot approve your own request.
5. Turn on *Require status checks to pass* and add your test job, once the pipeline
   of [chapter 4](04-ci-cd.md) has run for the first time.

Then create a second ruleset only for `uat` and `main`. Among the options of
*Require a pull request before merging*, allow *Merge* as the only merge method.
The button for squashing is then no longer offered there.

For private repositories, rulesets need a paid plan such as GitHub Team. In a
public repository they are free.

### 🟧 On GitLab

*Settings → Repository → Protected branches* (newer versions: *Branch rules*).
The default branch is protected from the start. Add the other two:

| Branch | Allowed to merge | Allowed to push and merge | Allowed to force push |
|--------|------------------|---------------------------|-----------------------|
| `develop` | Developers + Maintainers | No one | off |
| `uat` | Maintainers | No one | off |
| `main` | Maintainers | No one | off |

Then open *Settings → Merge requests*:

- *Merge method*: **Merge commit**.
- *Squash commits when merging*: **Allow**. The box is then off unless somebody
  ticks it. Leave it off for requests into `uat` and `main`.
- *Merge checks*: turn on **Pipelines must succeed**, once you have a pipeline.

Protected branches are part of the free version. To *require* an approval you need
the Premium version; in the free one, agree that nobody merges their own request.

## 3.7 ⚖️ Similarities and differences

| | 🟦 GitHub | 🟧 GitLab |
|-|-----------|-----------|
| Protection | rulesets | protected branches, by role |
| Merge method | per branch, in a ruleset | per project |
| Required review | in rulesets | Premium and Ultimate |
| Roles that matter | Write, Maintain, Admin | Developer, Maintainer, Owner |
| Free of charge for private projects | no | yes, without required approvals |

## 3.8 Common mistakes

- **A feature branch was created from `main`.** It lacks the latest work. Merge
  `origin/develop` into it before you open the request.
- **The request goes to the wrong branch.** Look at the target branch at the top of
  the page. It can be changed there.
- **You committed to `develop` on your computer, and the push is refused.** Save the
  work in a branch and set your `develop` back to the server's version:

```bash
git switch -c 15-my-work                    # keeps the commits
git branch -f develop origin/develop        # resets only your copy of develop
```

- **`develop` was deleted after a release.** The option "delete the source branch"
  was ticked for a request from `develop`. Protect the branch against deletion.
- **UAT receives new work every hour.** Then nobody can review it. Merge into `uat`
  only at agreed times.

## 3.9 Exercises

- **E3.1** A two-person project publishes a website. Which environments and branches do
  you propose?
- **E3.2** The reviewers find a spelling mistake in UAT. Describe the way of the
  correction to PROD.
- **E3.3** Repeat the first experiment of section 3.5, but merge `main` into `develop`
  directly after the squashed release. Does the second release work now? Why?
- **E3.4** Protect `main` in a repository of your own, then try to push to it. What is the
  answer?
- **E3.5** Production fails on Friday at 17:00, and `develop` is full of unfinished work.
  What do you do?

Solutions are in [appendix B](08-solutions.md#chapter-3).
