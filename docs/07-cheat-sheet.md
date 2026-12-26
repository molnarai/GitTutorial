---
title: "A. Cheat sheet"
description: "The commands of the tutorial on one page."
weight: 8
---

# A. Cheat sheet

Words in capitals are placeholders.

## Start

| Command | Effect |
|---------|--------|
| `git init` | make the current folder a repository |
| `git clone ADDRESS` | copy a repository from a server |
| `git remote add origin ADDRESS` | connect a local repository to a server |

## Every day

| Command | Effect |
|---------|--------|
| `git status` | where am I, what has changed, what can I do? |
| `git diff` | changes that are not in the staging area |
| `git diff --staged` | changes that the next commit will contain |
| `git add FILE` | choose a file for the next commit |
| `git add -p` | choose single changes within files |
| `git commit -m "MESSAGE"` | save the chosen changes |
| `git log --oneline --graph --all` | the history of all branches |
| `git log -p FILE` | the history of one file, with changes |
| `git blame FILE` | who changed each line last, and in which commit |

## Branches

| Command | Effect |
|---------|--------|
| `git branch` | list the branches |
| `git switch BRANCH` | go to a branch |
| `git switch -c BRANCH` | create a branch and go there |
| `git merge BRANCH` | bring a branch into the current one |
| `git merge --abort` | give up a merge with conflicts |
| `git branch -d BRANCH` | delete a merged branch |

## With the server

| Command | Effect |
|---------|--------|
| `git fetch` | download commits, change no files |
| `git pull` | download and merge |
| `git push` | upload the commits of the current branch |
| `git push -u origin BRANCH` | the same, for the first time |
| `git push origin --delete BRANCH` | delete a branch on the server |
| `git fetch --prune` | forget branches that were deleted on the server |

## Undo

| Command | Effect |
|---------|--------|
| `git restore FILE` | discard changes; they are lost |
| `git restore --staged FILE` | take a file out of the staging area |
| `git commit --amend` | replace the last commit; only before the push |
| `git revert COMMIT` | undo a commit with a new one |
| `git stash`, `git stash pop` | put changes aside and bring them back |
| `git rm --cached FILE` | stop tracking a file, but keep it |
| `git reflog` | find commits that seem lost |

## Development cycle

```bash
git switch develop && git pull           # 1. start from the common version
git switch -c 12-short-task              # 2. one branch per task
git add FILE && git commit -m "MESSAGE"  # 3. small commits
git fetch && git merge origin/develop    # 4. stay up to date
git push -u origin 12-short-task         # 5. then open a pull/merge request
```

| Merge | How |
|-------|-----|
| feature → `develop` | squash or merge commit; delete the branch |
| `develop` → `uat` → `main` | merge commit, **never squash**; keep the branches |
| emergency → `main` | then merge `main` back into `uat` and `develop` |

## Pipelines

| | 🟦 GitHub Actions | 🟧 GitLab CI/CD |
|-|-------------------|-----------------|
| File | `.github/workflows/*.yml` | `.gitlab-ci.yml` |
| Start by hand | *Actions → workflow → Run workflow* | *Build → Pipelines → New pipeline* |
| Secrets | *Settings → Secrets and variables → Actions* | *Settings → CI/CD → Variables* |
| Protect branches | *Settings → Rules → Rulesets* | *Settings → Repository → Protected branches* |
| Skip the pipeline for a commit | `[skip ci]` in the message | `[skip ci]` in the message |
