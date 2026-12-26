---
title: "C. Troubleshooting and further reading"
description: "Frequent error messages with their causes, and good sources for more."
weight: 10
---

# C. Troubleshooting and further reading

## Messages of Git

| Message | Cause | Solution |
|---------|-------|----------|
| `fatal: not a git repository` | you are in the wrong folder | `cd` into the project |
| `Please tell me who you are` | name and email are missing | [section 0.2](00-setup.md#02-introduce-yourself) |
| `nothing added to commit` | the staging area is empty | `git add` first |
| `Permission denied (publickey)` | the server does not know your key | [section 0.3](00-setup.md#03-create-an-ssh-key) |
| `Updates were rejected because the remote contains work` | someone pushed before you | `git pull`, then `git push` |
| `The current branch has no upstream branch` | first push of a new branch | `git push -u origin BRANCH` |
| `Your local changes … would be overwritten` | changes that are not committed | commit them, or `git stash` |
| `CONFLICT (content)` | both sides changed the same lines | [section 2.7](02-core-concepts.md#27-conflicts) |
| `You are in 'detached HEAD' state` | you are looking at a commit, not at a branch | `git switch BRANCH`; to keep new commits, `git switch -c NAME` |
| `refusing to merge unrelated histories` | the repository on the server was created with its own first commit | clone it and copy your files into it |
| `protected branch`, `GH013` | direct pushes are not allowed | push a branch and open a pull/merge request |

## Situations

**An editor opened and I cannot get out.** Git wants a message for a commit. In Vim, type
`:wq` and press Enter to accept, or `:q!` to leave without saving. Choose another editor
with `git config --global core.editor nano`.

**I committed to the wrong branch.** If nothing was pushed: `git switch -c RIGHT-BRANCH`
keeps the commits in a new branch. Then set the wrong one back with
`git branch -f WRONG-BRANCH origin/WRONG-BRANCH`.

**I deleted a branch that I still need.** `git reflog` lists the commits you visited.
`git switch -c NAME COMMIT` brings the branch back.

**I pushed a password.** Change the password or revoke the key first. Then remove it from
the files. Cleaning the history is possible with
[git-filter-repo](https://github.com/newren/git-filter-repo), but does not replace the
first step.

**The repository has become huge.** Somebody committed large files. See
[section 5.4](05-experiments-and-ml.md#54-data-and-models-do-not-belong-in-git).

**Every line of a file counts as changed.** Windows and other systems end lines
differently. A file `.gitattributes` with the line `* text=auto` settles it for everybody.

**Notebooks cause conflicts.** A Jupyter notebook also stores its outputs. Clear them
before you commit, or automate it with [nbstripout](https://github.com/kynan/nbstripout).

## Further reading

- [Pro Git](https://git-scm.com/book) by Scott Chacon and Ben Straub, the standard book,
  free online
- [Reference of all commands](https://git-scm.com/docs)
- [Learn Git Branching](https://learngitbranching.js.org), a game with pictures
- 🟦 [Documentation of GitHub](https://docs.github.com), with a part on
  [Actions](https://docs.github.com/en/actions)
- 🟧 [Documentation of GitLab](https://docs.gitlab.com), with a part on
  [CI/CD](https://docs.gitlab.com/ci/)
