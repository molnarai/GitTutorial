---
title: "1. Working as a team, or a team of one"
description: "The development cycle around Git: issues, branches, reviews and releases, for teams and for people who work alone."
weight: 2
---

# 1. Working as a team, or a team of one

**Goal.** You know the cycle in which a change travels from an idea to the
finished product, and why it pays off even when you work alone.

## 1.1 More than version control

Without version control, a project folder soon looks like this:

```text
report.docx
report_final.docx
report_final_ana.docx
report_final_ana_v2_REALLY_FINAL.docx
```

Git replaces the copies with a history. For each change it records what changed,
who changed it, when, and why. This is *version control*, and it answers
questions about the past.

The greater benefit concerns the present. Git lets several people change the same
project at the same time, each in a separate line of work called a **branch**,
and it combines the results. Around this ability, GitHub and GitLab add the tools
of a team:

| Question | Tool |
|----------|------|
| What needs to be done, and who does it? | issues and boards |
| Can I try something without disturbing the others? | branches |
| Is this change good? | pull/merge requests with a review |
| Does everything still work? | automated tests in a pipeline |
| What is the current official version? | a protected main branch, releases |

## 1.2 The development cycle

```mermaid
flowchart LR
  I["Issue<br>what and why"] --> B["Branch<br>one task"]
  B --> C["Commits<br>small steps"]
  C --> P["Pull/merge<br>request"]
  P --> R{"Review<br>and tests"}
  R -->|"changes needed"| C
  R -->|"good"| M["Merge"]
  M --> D["Release"]
  D -->|"feedback"| I
```

1. **Issue.** Somebody describes a task or a bug. The team discusses it, and one
   person takes it.
2. **Branch.** That person creates a branch for this one task.
3. **Commits.** The work is saved in small steps, each with a message, and pushed
   to the server, where the others can see it.
4. **Pull/merge request.** "Please take my branch into the common version." The
   page shows every changed line.
5. **Review and tests.** A colleague reads the change and comments. A pipeline
   runs the tests. Corrections are further commits on the same branch.
6. **Merge.** The change becomes part of the common version. The branch has done
   its job and is deleted.
7. **Release.** From time to time the common version is given to its users. Their
   feedback becomes new issues.

One round takes hours or days, not months. Short rounds keep the changes small,
and small changes are easy to review and rarely collide.

## 1.3 A team at work

Ana, Ben and Chloe analyze bike rides. On Tuesday this happens:

| Time | Ana | Ben | Chloe |
|------|-----|-----|-------|
| 9:00 | takes issue 12, *Ignore rides under one minute* | takes issue 14, *Add a map* | |
| 9:05 | creates the branch `12-ignore-short-rides` | creates the branch `14-map` | |
| 11:00 | pushes two commits, asks Chloe for a review | still working | |
| 11:30 | | | asks: "What about exactly one minute?" |
| 11:45 | adds a test for this case | | approves |
| 11:50 | merges; issue 12 closes itself | | |
| 14:00 | | brings Ana's change into the branch and goes on | |

Nobody waited, nobody sent files around, and Ana's question about the limit is
answered in writing for whoever asks next year.

## 1.4 A team of one

You are never quite alone: you work with yourself of three months ago, who does
not answer email. The same cycle helps, in a lighter form:

| Step | Alone | What you gain |
|------|-------|---------------|
| Issue | one line is enough | a to-do list next to the code |
| Branch | for anything that takes longer than an hour | the main version always works |
| Commits | the same as in a team | you can go back, and you know why |
| Pull/merge request | open it and read your own change | you find mistakes you overlooked in the editor |
| Tests | let the pipeline run them | "works on my computer" is no longer the only proof |
| Push | every day | a backup, and access from another computer |

And when a second person joins, nothing has to be reorganized.

## 1.5 Issues and boards

A good issue can be understood by someone who was not in the meeting:

```markdown
**Title:** Average duration is too low

**What happens:** The report says 11.2 minutes. By hand I get 14.8.
**How to see it:** run `python rides.py data/may.csv`
**Expected:** rides under one minute are not counted
**Done when:** a test with a 20-second ride passes
```

The last line matters most. It tells everybody when to stop.

A **board** shows the issues as cards in columns such as *Open*, *In progress*
and *Done*. It answers "who is doing what?" without a meeting.

🟦 Issues are in the tab *Issues*. Boards belong to *Projects*, which can collect
issues of several repositories.

🟧 Issues are under *Plan → Issues*, the board under *Plan → Issue boards*. Each
column of the board is a label.

**Connect the change to the issue.** Write `Closes #12` into the description of
the pull/merge request. On both platforms, the issue closes when the change
reaches the default branch.

## 1.6 Pull/merge requests and reviews

For the author:

- **One topic.** A bug fix and a new color scheme are two requests.
- **Small.** Two hundred changed lines get a careful review. Two thousand get
  "looks good".
- **Say why.** The changed lines show what you did. Only you know the reason.
- **Early.** Mark it as a *draft* and ask for opinions before everything is done.

For the reviewer:

- **Answer soon.** A waiting change blocks its author and collects conflicts.
- **Review the code, not the person.** "This fails for an empty file" helps;
  "you forgot again" does not.
- **Say what matters.** Distinguish a must from a suggestion.
- **Ask.** If you do not understand a line, the next reader will not either.

## 1.7 ⚖️ The same idea, different words

| | 🟦 GitHub | 🟧 GitLab |
|-|-----------|-----------|
| Request to merge a branch | pull request, `#15` | merge request, `!15` |
| Container of a project's code | repository | project |
| Container of several of these | organization | group, with subgroups |
| Automation | Actions, workflow | CI/CD, pipeline |
| Board | Projects | issue board |
| Snippet of code | gist | snippet |
| Own server | GitHub Enterprise Server | GitLab Self-Managed |

## 1.8 Exercises

- **E1.1** Your team sends files by email. Name three questions that the history in Git
  answers and the mailbox does not.
- **E1.2** Rewrite this issue so that a stranger can work on it: "Map broken!!"
- **E1.3** You work alone on a thesis. Which steps of the cycle do you keep, and which do
  you leave out?
- **E1.4** Ben's pull/merge request changes 1,900 lines: a new map, renamed variables and
  a bug fix. What do you propose?

Solutions are in [appendix B](08-solutions.md#chapter-1).
