---
title: "6. Managing repositories for class projects"
description: "Repositories for a whole class: structure, handing out material, automatic tests, submission, grading and team projects, with two courses as examples."
weight: 7
---

# 6. Managing repositories for class projects

**Goal.** As an instructor, you can run a class of any size on Git: hand out
material, test and collect the work, and return feedback. As a student, you know
what happens to your work between "save" and "graded".

## 6.1 Why repositories for a class?

- **Every student starts from the same material**, and corrections reach everybody.
- **Tests answer at once**, also at eleven at night.
- **The submission is a commit.** What was submitted, and when, is not a matter of
  opinion.
- **The history shows the work**, not only the result. For team projects it also
  shows who did what.
- **Students practice** the tools they will use at work.

It costs preparation. For eight students and one assignment, a shared folder is less
trouble. For fifty students and twelve assignments, nothing else scales.

## 6.2 The structure

One private repository for each student, one template for the instructor, all in one
group or organization:

```mermaid
flowchart TD
  T["course-template<br>instructors only"] -->|"release"| A["ifi8410-ana1"]
  T -->|"release"| B["ifi8410-ben2"]
  T -->|"release"| C["ifi8410-team01"]
  A -->|"submission"| G["grading"]
  B -->|"submission"| G
  C -->|"submission"| G
  G -.-> F["feedback, back into<br>each repository"]
```

| Role | In the group | In the own repository | In the others |
|------|--------------|-----------------------|---------------|
| Instructor | owner | | everything |
| Teaching assistant | maintainer | | everything |
| Student | **no role** | may push | no access |

Students must have no role in the group itself. A role there would be inherited by all
repositories, and everyone could read everyone's homework.

Long-running branches exist here as well, but they do not stand for environments:

| Branch | Purpose | Who writes |
|--------|---------|------------|
| `work` | default branch; daily work, and new material from the instructor | student |
| `testing` | a merge into it starts the tests | student |
| `grading` | the submitted version | only through a submission; protected |
| `main` | reserved for the staff; protected | staff |

The idea is the one of [chapter 3](03-dev-uat-prod.md): each branch answers one
question. *What am I doing? Does it work? What counts?*

## 6.3 The life of an assignment

1. **Prepare.** The instructor writes instructions, starter files and tests in the
   template, and tries them with a test account.
2. **Release.** A pipeline copies the new files into the branch `work` of every
   student repository.
3. **Work.** The students commit and push, and merge into `testing` as often as they
   like.
4. **Submit.** The chosen version goes to `grading`. A later submission replaces an
   earlier one.
5. **Grade.** At the deadline, the staff collects the commits in `grading`.
6. **Return.** The feedback comes back into the student's repository.

**Releasing needs care.** A mistake here reaches everybody at once. Rules that have
proved themselves:

- **Divide the folders.** Some belong to the instructor, some to the student. A release
  never writes into a folder of the students.
- **Never overwrite silently.** If a student changed a file of the instructor, keep
  the student's version next to the new one.
- **Plan first.** The pipeline shows what it would change and waits for a click. The
  first real release goes to one repository, then to all.
- **Make it repeatable.** A second run must change nothing. Then a student who joins
  late simply gets the same release again.
- **Keep solutions out of reach.** Solutions and grading material stay in the
  template. Remember that a file removed in a later commit is still in the history.

## 6.4 The student's view

If your course offers its own commands, use them. They do what the Git commands on the
right do, and check for common mistakes on the way. The example shows the commands of
IFI 8410:

| I want to … | Course command | In plain Git, roughly |
|-------------|----------------|-----------------------|
| know where I stand | `ifi8410-status` | `git status`, `git fetch`, `git log` |
| get new material | `ifi8410-update` | `git pull` |
| save and test | `ifi8410-test -m "HW01 done"` | `git add`, `git commit`, `git push`, merge into `testing` |
| submit | `ifi8410-submit` | bring `work` into `grading` |

Advice for every course with repositories:

- **Commit after each solved step**, not once before the deadline.
- **Pushed is not submitted.** Look at the branch `grading` on the platform: is the
  right version there?
- **Submit early.** You can submit again. The last version before the deadline counts.
- **Read the log of a failed test** ([section 4.6](04-ci-cd.md#46-when-a-pipeline-fails)).
- **Leave the instructor's files alone.** Copy the starter file into your own folder
  and change the copy.
- **Do not make your repository public**, and do not copy it to a public place, unless
  the course allows it.

## 6.5 Tests that can be trusted

Students can change everything in their own repository, including tests and the
pipeline file. If the result counts for the grade:

- **Run the instructor's copy of the tests**, not the one in the student repository.
- **Take the pipeline from the template.** The student repository only refers to it.
- **Treat submissions as unknown programs.** Run them in a container without network,
  with limited memory and time, and without any secret.
- **Give no secrets to student repositories.** A secret in a pipeline that a student
  can influence is known to the student. This includes variables of the whole group,
  because the repositories inherit them.

🟧 In GitLab, set *Settings → CI/CD → General pipelines → CI/CD configuration file* of
each student repository to a file in the template, for example
`ci/homework.yml@ifi8410/course-template`. A `.gitlab-ci.yml` in the student repository
is then ignored.

🟦 In GitHub, the workflow file is part of the student repository, so its result is a
help for the student and not a grade. For grading, let the staff collect the submitted
commits and run the tests in a repository of their own.

## 6.6 🟧 Classes on the ARC GitLab server

The ARC cluster creates the repositories of a course automatically. The course is
registered as a project with the resource **CourseGitLab**. A service then compares every
few minutes what should exist with what does exist, and makes the difference disappear:

| Declared | Result |
|----------|--------|
| the lead of the course | owner of the GitLab group |
| the group of assistants | maintainers of the GitLab group |
| the group of students | one repository per student, with the role Developer |

Two files in the home folder of the course lead, in `~/.config/course-gitlab-<course>/`,
describe the repositories. `defaults.yml` defines the branches:

```yaml
visibility: private

branches:
  - main:
      protected: yes
  - grading:
      protected: yes
      merge: developer      # students may merge a request into it, not push
  - testing:
      protected: no
  - work:
      protected: no
      default: yes

readme-file: "default_readme.md"
```

`projects.yml` defines who gets a repository. Teams are listed by hand (the names are
invented):

```yaml
individual-projects:
  create-individual-projects: yes
  title-prefix: "IFI8410"           # repository: ifi8410-<user name>
  role: developer
  template-slug: "course-template"
  template-title: "Course Template"

projects:
  - ifi8410-team01:
      title: "IFI8410 Team 1"
      developers: ana1, ben2, chloe3
```

Good to know:

- Nothing is ever deleted. A student who leaves the course loses the access; the
  repository remains.
- Naming a role for a repository replaces its complete list of members.
- The service creates the template repository, with a protected branch `release`. It
  does not distribute its content; this is the job of a pipeline in the template.
- The repositories are also cloned into the home folders of the students on the
  cluster, and SSH keys are set up for them.

To register a course, contact the ARC administrators before the semester begins.

## 6.7 🟧 Two courses as examples

### IFI 8410: programming with weekly homework

Students who have never used Git learn to program. The course hides Git behind the
four commands of [section 6.4](#64-the-students-view).

```text
Assignments/HW01/
  instructions/   what to do                          instructor
  starter/        files to begin with                 instructor
  test/           tests the students run themselves   instructor
  submission/     the work                            student
```

- `ifi8410-test` saves the work and merges it into `testing`. This starts the pipeline
  of the course. Only the homework that changed is tested.
- The pipeline and its tests come from the template, as described in section 6.5. Each
  submission runs in a container of its own.
- `ifi8410-submit` records the version to be graded in the branch `grading`.
- The feedback arrives as a branch of its own, such as `graded-HW01-Sept-16-2026`, so it
  never disturbs the current work.

**What to take from it:** beginners need few commands and clear messages. Git remains
visible underneath for those who are curious.

### EMBA 8160: Study Buddy

Executives without a programming background design their own AI assistant. They work in
a web application, the *Study Buddy*, and there is no terminal at all.

- The application saves workflows, forms and complete projects into the branch `work` of
  the student's repository when the student presses *Sync*.
- Folders have owners: `starters/` and `starter-projects/` come from the instructor;
  `workflows/`, `forms/`, `projects/` and `documentation/` belong to the student. A release
  that names a student folder is refused as a whole.
- Students hand in with a merge request from `work` into `grading`. The discussion about
  the work takes place there.
- The application itself is developed as in [chapter 3](03-dev-uat-prod.md), without UAT:
  `develop` is deployed to a development address, and `main` to the one the class uses.

**What to take from it:** the students of a class need not know Git to profit from it. The
history, the backup and the submission work in the background.

## 6.8 🟦 Classes on GitHub

GitHub Classroom, for years the usual tool for this purpose, was closed in August 2026.
GitHub refers to
[products of partners](https://docs.github.com/en/education/manage-coursework-with-github-classroom).
A small class can do without them, with an organization and the GitHub CLI:

1. Create an organization for the course. Under *Settings → Member privileges*, set *Base
   permissions* to **No permission**, so that members do not see each other's
   repositories.
2. Create the repository `course-template` and tick *Template repository* in its settings.
   A template is copied without its history, but with all files, so keep solutions in
   another repository.
3. Create the student repositories with a script. `students.txt` contains one GitHub
   user name per line:

```bash
while read -r user; do
  gh repo create "my-course/hw-$user" --private --template my-course/course-template
  gh api --method PUT "repos/my-course/hw-$user/collaborators/$user" -f permission=push
done < students.txt
```

Try the script with one test account first. Later material can be delivered by a pull
request into each repository. A repository made from a template has no common history with
it, so add the new files as an ordinary commit in place of merging the template.

## 6.9 Team projects

For a semester project, the team works as in chapters 1 to 4: issues, short branches,
reviews, `develop` and `main`. Define at the beginning:

- **One repository per team.** All members have the same role.
- **`uat` is for the instructor.** At each milestone the team merges `develop` into `uat`,
  and you look at a fixed version.
- **Every change has a reviewer** from the team.
- **What counts for the individual grade.** Say it in the first week.

**Do not count commits.** The number of commits or lines measures habits, not
contributions. A person who reviews, writes the documentation or programs together with
someone else hardly appears in the statistics. Read the issues, the reviews and some
changes, and talk to the team.

## 6.10 Privacy

- Student repositories are **private**. Work, comments and grades are protected
  education records.
- Do not write grades into places that others can read, such as issues or pipelines of
  a team repository.
- On a public platform, students may use a pseudonym as their user name. Keep the list of
  names outside of Git.
- After the semester, remove the access, and archive or delete the repositories according
  to the rules of your institution.

## 6.11 Exercises

- **E6.1** Why should students have no role in the group of the course, not even one that
  can only read?
- **E6.2** A student pushed the homework before the deadline but forgot to submit it. What
  does the history prove, and what does it not?
- **E6.3** You find a mistake in the instructions of an assignment that was released
  yesterday. Plan the correction.
- **E6.4** You want to test submissions with a paid service that needs a key. Where may the
  key be, and where not?

Solutions are in [appendix B](08-solutions.md#chapter-6).
