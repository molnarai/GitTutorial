---
title: "Git Tutorial"
description: "Git for teams and for teams of one: core concepts, development and production branches, CI/CD, experiments and class projects, with GitHub and GitLab."
weight: 0
---

# Git tutorial: from the first commit to the pipeline

Git keeps every version of a project. That is only the beginning. Around Git,
teams plan work, review each other's changes, test them automatically and
publish them. This tutorial teaches the whole cycle, for teams and for people
who work alone.

| Platform | What it is |
|----------|------------|
| 🟦 GitHub | The largest hosting service for Git repositories, at github.com |
| 🟧 GitLab | A platform with the same purpose, at gitlab.com or on a server of your own organization, such as the ARC GitLab server |

**Choose your platform first.** On the website, use the switch at the top of
every page. It hides sections, examples and table columns of the platform you
did not choose, and it remembers your choice. In the wiki, each page links to
versions for a single platform. Git itself is the same on both.

## Chapters

| Chapter | Topic |
|---------|-------|
| 0 | [Setup](00-setup.md) |
| 1 | [Working as a team, or a team of one](01-working-as-a-team.md) |
| 2 | [Core concepts of Git](02-core-concepts.md) |
| 3 | [Software development: DEV, UAT, PROD](03-dev-uat-prod.md) |
| 4 | [CI/CD pipelines](04-ci-cd.md) |
| 5 | [Pipelines for experiments and machine learning](05-experiments-and-ml.md) |
| 6 | [Managing repositories for class projects](06-class-projects.md) |
| A | [Cheat sheet](07-cheat-sheet.md) |
| B | [Solutions to the exercises](08-solutions.md) |
| C | [Troubleshooting and further reading](09-troubleshooting.md) |

## Reading paths

- **New to Git:** chapters 0, 1 and 2, with the exercises. Keep the
  [cheat sheet](07-cheat-sheet.md) open.
- **Joining a software project:** chapters 1 to 4.
- **Researcher or data scientist:** chapters 2, 4 and 5.
- **Student in a class with GitLab repositories:** chapter 2, then
  [the student's view](06-class-projects.md#64-the-students-view).
- **Instructor:** chapters 3 and 6.

## Conventions

- Colored squares mark content for one platform: 🟦 GitHub, 🟧 GitLab. The sign
  ⚖️ marks a comparison.
- Lines beginning with `$` are typed in a terminal, without the `$`. A line
  beginning with `>` continues the one above. The other lines are the real
  output. Your commit ids and dates will differ.
- GitHub says *pull request* and GitLab says *merge request* for the same thing.
  Where both are meant, we write **pull/merge request**.
- The examples build one small Python project, a summary of bike rides. You need
  not know Python. The finished project is in the folder
  [examples/bike-share](https://github.com/molnarai/GitTutorial/tree/main/examples/bike-share)
  of the repository.
