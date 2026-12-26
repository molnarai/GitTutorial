---
title: "2. Core concepts of Git"
description: "Commits, branches, merging, conflicts, .gitignore, local and remote repositories, and the commands for every day."
weight: 3
---

# 2. Core concepts of Git

**Goal.** You can record changes, work in branches, solve a conflict, and
exchange commits with a server. You also know which commands undo what.

Type the examples along. They need nothing but Git, and no account.

## 2.1 Three places on your computer, one on the server

```mermaid
flowchart LR
  subgraph pc["Your computer"]
    W["Working folder<br>the files you edit"] -->|"git add"| S["Staging area<br>the next commit"]
    S -->|"git commit"| L["Local repository<br>all commits"]
  end
  L -->|"git push"| R["Remote repository<br>GitHub, GitLab"]
  R -->|"git fetch, git pull"| L
```

- The **working folder** contains ordinary files.
- The **staging area** holds what the next commit will contain. You choose it
  with `git add`.
- The **local repository** is the hidden folder `.git`. It contains the complete
  history, so most commands work without a network.
- The **remote repository** is a copy on a server, through which people exchange
  commits.

A **commit** is a snapshot of the whole project with an author, a date, a message
and a link to the commit before it. Its name is a long number computed from the
content, such as `3f2a91c…`; the first seven characters are usually enough.

## 2.2 The first repository

```console
$ mkdir bike-share && cd bike-share
$ git init
Initialized empty Git repository in /home/ana/bike-share/.git/
```

Create the file `rides.py` with an editor:

```python file=rides.py save
def average_minutes(rides):
    return sum(rides) / len(rides)


print(average_minutes([12, 7, 25]))
```

Git sees the file but does not track it yet:

```console
$ git status
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	rides.py

nothing added to commit but untracked files present (use "git add" to track)
```

Choose it for the next commit, then commit:

```console
$ git add rides.py
$ git commit -m "Add average duration of rides"
[main (root-commit) cec99c7] Add average duration of rides
 1 file changed, 5 insertions(+)
 create mode 100644 rides.py
$ git log
commit cec99c746bf9bbdb160cab477661eba01d34ebd2
Author: Ana Diaz <ana@example.org>
Date:   Tue Sep 15 08:04:00 2026 -0500

    Add average duration of rides
```

`git status` is the most useful command of all. It says where you are, and it
suggests what to do next. Run it whenever you are unsure.

## 2.3 See what changed

Change the last line of the file, so that the result is rounded:

```python file=rides.py save
def average_minutes(rides):
    return sum(rides) / len(rides)


print(round(average_minutes([12, 7, 25]), 1))
```

```console
$ git diff
diff --git a/rides.py b/rides.py
index 4be5f24..8630956 100644
--- a/rides.py
+++ b/rides.py
@@ -2,4 +2,4 @@ def average_minutes(rides):
     return sum(rides) / len(rides)


-print(average_minutes([12, 7, 25]))
+print(round(average_minutes([12, 7, 25]), 1))
```

A line with `-` was removed, a line with
`+` was added. Read the difference before every commit; it is the cheapest
review there is.

```console
$ git add rides.py
$ git diff --staged --stat
 rides.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git commit -m "Round the average to one digit"
[main 5f03ac2] Round the average to one digit
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git log --oneline
5f03ac2 Round the average to one digit
cec99c7 Add average duration of rides
```

`git diff` compares the working folder with the staging area, and
`git diff --staged` compares the staging area with the last commit.

**Good commits**

- contain one idea. If the message needs the word "and", make two commits;
- have a first line of at most about 50 characters, written like an order: *Add
  map*, *Fix empty file*;
- explain the reason below an empty line, if it is not obvious.

## 2.4 Leave files out: `.gitignore`

Not everything belongs in a repository. The file `.gitignore` lists what Git
should not see:

```gitignore file=.gitignore save
# created by Python
__pycache__/
.venv/

# created by our programs
results/

# secrets: never commit these
.env
```

```console
$ mkdir results && echo "15.2" > results/average.txt && echo "PASSWORD=secret" > .env
$ git status --short
?? .gitignore
$ git check-ignore -v .env
.gitignore:9:.env	.env
$ git add .gitignore && git commit -q -m "Ignore results and secrets"
```

| Pattern | Meaning |
|---------|---------|
| `results/` | the folder `results`, at any depth |
| `/results/` | only at the top of the repository |
| `*.log` | all files that end in `.log` |
| `data/**/*.csv` | CSV files anywhere below `data` |
| `!data/example.csv` | but not this one |

Leave out: files that a program can create again, installed packages, settings of
your own editor, large data, and secrets. Keep: source code, documentation, small
data, and lists of the packages you need. Collections of patterns for many
languages are at [github.com/github/gitignore](https://github.com/github/gitignore).

**`.gitignore` does not affect files that are already tracked.** Remove such a
file from the repository and keep it on the disk with
`git rm --cached notes.txt`, then commit.

**A committed secret is a public secret.** Deleting it in a new commit does not
help, because the old commit still contains it. Change the password or revoke
the key at once.

## 2.5 Branches

A branch is a name that points to a commit and moves forward with each new
commit. Creating one costs nothing. `HEAD` marks where you are.

```console
$ git switch -c ignore-short-rides
Switched to a new branch 'ignore-short-rides'
$ git branch
* ignore-short-rides
  main
```

Now change `rides.py` in this branch:

```python file=rides.py save
def average_minutes(rides):
    rides = [r for r in rides if r >= 1]
    return sum(rides) / len(rides)


print(round(average_minutes([12, 7, 25]), 1))
```

```console
$ git commit -am "Ignore rides under one minute"
[ignore-short-rides 1fd205f] Ignore rides under one minute
 1 file changed, 1 insertion(+)
$ git switch main
Switched to branch 'main'
$ head -3 rides.py
def average_minutes(rides):
    return sum(rides) / len(rides)
```

Back in `main`, the change is gone from the file. It is safe in its branch. The
option `-a` includes all changed files that Git already tracks, but no new files.

Older texts use `git checkout` for switching branches. `git switch` (branches) and
`git restore` (files) divide its two jobs.

## 2.6 Merging

**Fast-forward.** `main` has not moved since the branch began, so Git only moves
the name forward:

```console
$ git merge ignore-short-rides
Updating 74d3b14..1fd205f
Fast-forward
 rides.py | 1 +
 1 file changed, 1 insertion(+)
$ git branch -d ignore-short-rides
Deleted branch ignore-short-rides (was 1fd205f).
```

**Merge commit.** If both branches have new commits, Git combines them in a commit
with two parents:

```console
$ git switch -q -c add-readme
$ echo "# Bike share" > README.md
$ git add README.md && git commit -q -m "Add a README"
$ git switch -q main
$ echo "pytest" > requirements.txt
$ git add requirements.txt && git commit -q -m "List the packages"
$ git merge --no-edit add-readme
Merge made by the 'ort' strategy.
 README.md | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
$ git log --oneline --graph
*   13e75a8 Merge branch 'add-readme'
|\
| * 656ead6 Add a README
* | f870700 List the packages
|/
* 1fd205f Ignore rides under one minute
* 74d3b14 Ignore results and secrets
* 5f03ac2 Round the average to one digit
* cec99c7 Add average duration of rides
```

The graph shows both lines of work and where they meet. The changes are in
different files, so Git needed no help. Changes in different parts of the *same*
file are combined automatically, too.

## 2.7 Conflicts

A conflict arises when both branches change the same lines. It is a question, not
an accident: which version is right?

```console
$ git switch -q -c title
$ echo "# Bike share analysis" > README.md && git commit -qam "Longer title"
$ git switch -q main
$ echo "# Bike share Atlanta" > README.md && git commit -qam "Name the city"
$ git merge title
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
$ cat README.md
<<<<<<< HEAD
# Bike share Atlanta
=======
# Bike share analysis
>>>>>>> title
```

Above the line `=======` is the version of the current branch, below it the one of
the other branch. Edit the file until it is right, and remove the three marker
lines:

```console
$ echo "# Bike share analysis Atlanta" > README.md
$ git add README.md
$ git commit --no-edit
[main 495fda9] Merge branch 'title'
$ git branch -d title
Deleted branch title (was b4df517).
```

- Not sure? `git merge --abort` takes you back to the state before the merge.
- Run the program and its tests afterwards. Git combines text; it does not know
  whether the result makes sense.
- To have fewer conflicts, keep branches short, and take the changes of the
  others into your branch often.

## 2.8 Local and remote

So far everything happened on one computer. A **remote** is a second repository to
which you send commits. Here a folder plays the server, so that you can try it
without an account; on GitHub or GitLab there would be an address instead.

```console
$ git init -q --bare ../server.git
$ git remote add origin ../server.git
$ git push -u origin main
To ../server.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

`origin` is the usual name of the remote. `-u` remembers the connection, so that
later `git push` is enough.

Ben gets his own complete copy with `git clone`, and sends a change:

```console
$ cd .. && git clone server.git ben
Cloning into 'ben'...
done.
$ cd ben && git config user.name "Ben Okafor" && git config user.email "ben@example.org"
$ echo "Run: python rides.py" >> README.md
$ git commit -am "Explain how to run it" && git push
[main af2a7f1] Explain how to run it
 1 file changed, 1 insertion(+)
To /home/ana/server.git
   495fda9..af2a7f1  main -> main
```

Ana does not see this commit yet. **Nothing arrives by itself.**

```console
$ cd ../bike-share
$ git fetch
From ../server
   495fda9..af2a7f1  main       -> origin/main
$ git status
On branch main
Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
  (use "git pull" to update your local branch)

nothing to commit, working tree clean
$ git pull
Updating 495fda9..af2a7f1
Fast-forward
 README.md | 1 +
 1 file changed, 1 insertion(+)
```

| Command | Effect |
|---------|--------|
| `git fetch` | downloads new commits and changes nothing in your files |
| `git pull` | `git fetch`, then merges into the current branch |
| `git push` | uploads your commits |

`origin/main` is your copy of the server's `main`, as of the last contact. If
someone was faster, the server refuses your push:

```console
$ echo "matplotlib" >> requirements.txt && git commit -qam "Add matplotlib"
$ cd ../ben && echo "License: MIT" >> README.md && git commit -qam "Name the license" && git push -q
$ cd ../bike-share && git push
To ../server.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '../server.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

Take the other commits first, then push again:

```console
$ git pull --no-edit
From ../server
   af2a7f1..200a56e  main       -> origin/main
Merge made by the 'ort' strategy.
 README.md | 1 +
 1 file changed, 1 insertion(+)
$ git push
To ../server.git
   200a56e..308a291  main -> main
```

Never answer a refused push with `git push --force`. It would delete the commits
of the others on the server.

## 2.9 🟦 Connect to GitHub

1. Choose **+ → New repository** at the top right. Enter a name, choose *Private*
   or *Public*, and leave the boxes for README, `.gitignore` and license off if
   you already have a local repository.
2. Copy the SSH address and connect:

```bash
git remote add origin git@github.com:ana/bike-share.git
git push -u origin main
```

With the GitHub CLI, one command does both:
`gh repo create bike-share --private --source=. --push`.

After you push a branch, GitHub offers the button *Compare & pull request*.

## 2.10 🟧 Connect to GitLab

1. Choose **+ → New project/repository → Create blank project**. Enter a name,
   choose the group or your own name, and turn *Initialize repository with a
   README* off if you already have a local repository.
2. Copy the SSH address from the button *Code* and connect:

```bash
git remote add origin git@gitlab.com:ana/bike-share.git
git push -u origin main
```

If the project does not exist yet, GitLab creates it as a private project at the
first push.

After you push a branch, the answer contains a link that opens a merge request.

## 2.11 Undo

| Situation | Command | Danger |
|-----------|---------|--------|
| Discard my changes in a file | `git restore FILE` | the changes are lost |
| Take a file out of the staging area | `git restore --staged FILE` | none |
| Correct the last commit, not yet pushed | `git commit --amend` | none, before the push |
| Undo a commit that is already pushed | `git revert COMMIT` | none; adds an opposite commit |
| Look at an old version | `git switch --detach COMMIT`, back with `git switch -` | none |
| Put changes aside for a moment | `git stash`, back with `git stash pop` | none |
| Find a commit that seems lost | `git reflog` | none |

```console
$ git revert --no-edit HEAD~1
[main 0f1384f] Revert "Add matplotlib"
 Date: Tue Sep 15 08:54:00 2026 -0500
 1 file changed, 1 deletion(-)
$ git log --oneline -3
0f1384f Revert "Add matplotlib"
308a291 Merge branch 'main' of ../server
200a56e Name the license
```

**The rule behind the table:** change your own history as you like until you push
it. After that others may have built on it, so only add to it. This is why
`revert` is right after a push, and `amend`, `rebase` and `reset` are not.

Commits are hard to lose. Changes that were never committed are easy to lose. So
commit often.

## 2.12 The day in commands

```bash
git switch main                    # start from the common version
git pull                           # ... as it is now
git switch -c 12-short-rides       # one branch for one task

git status                         # what did I change?
git diff                           # is it what I wanted?
git add rides.py                   # choose
git commit -m "Ignore short rides" # save; repeat these four many times

git push -u origin 12-short-rides  # show it to the others
```

Then open the pull/merge request in the browser. After the merge:

```bash
git switch main && git pull
git branch -d 12-short-rides
```

If the request was merged with *squash*, Git does not recognize the branch as
merged and refuses `-d`. Check that the request really is merged, then use `-D`.

## 2.13 Exercises

- **E2.1** Create a repository with a file `todo.txt` and make three commits. Show the
  history in one line per commit.
- **E2.2** Commit a file `notes.txt`, then decide that it should stay private. How do you
  make Git forget it in future commits without deleting it?
- **E2.3** Produce a conflict on purpose with two branches that change the same line, and
  solve it.
- **E2.4** You changed three files, but only two belong together. How do you make two
  commits?
- **E2.5** What is the difference between `git fetch` and `git pull`? When would you use
  the first?
- **E2.6** You pushed a commit with a mistake an hour ago. Your colleague already pulled
  it. What do you do?

Solutions are in [appendix B](08-solutions.md#chapter-2).
