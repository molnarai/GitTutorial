# Git Tutorial

Git for teams and for teams of one: from the first commit to CI/CD, experiments and class
projects. Readers choose between 🟦 GitHub and 🟧 GitLab, or read both.

- Website: https://git-tutorial.molnar.ai (Hugo, GitHub Pages)
- ARC wiki: namespace `tutorials:git` (DokuWiki)
- Example project: [examples/bike-share](examples/bike-share)

## Parts

1. **Working as a team, or a team of one:** the development cycle; Git goes beyond version
   control and lets team members collaborate on a project
2. **Core concepts of Git:** local and remote, branches, merging, `.gitignore`, the commands
   for daily use
3. **Software development:** DEV, UAT (optional) and PROD with the long-running branches
   `develop`, `uat` and `main`; short-lived feature branches; no squashing between
   long-running branches; protected branches
4. **CI/CD pipelines** for GitHub Actions and GitLab, with references to external systems
   such as Jenkins
5. **Pipelines for experiments:** simulations and training of machine learning models
6. **Repositories for class projects:** CourseGitLab on ARC, with IFI 8410 and Study Buddy
   (EMBA 8160) as examples

## Layout

| Path | Content |
|------|---------|
| `docs/` | The chapters in plain Markdown, the source of the website and the wiki |
| `examples/bike-share/` | The example project with its pipelines for both platforms |
| `tools/` | Building, testing and publishing |

## Writing

`docs/` is plain Markdown without shortcodes or HTML. These conventions decide what belongs to
a platform, on the website (`tools/hugo/static/platforms.js`) and in the wiki export
(`tools/dokuwiki-platform.py`):

| Markdown | Effect |
|----------|--------|
| Heading with 🟦 or 🟧 | The whole section belongs to GitHub or GitLab |
| Heading with ⚖️ | Comparison; hidden when only one platform is chosen |
| Paragraph, list item or table row that starts with a square | Belongs to that platform |
| Table column whose header starts with a square | Hidden with its platform |
| Code block directly below a paragraph that starts with a square | Belongs to that platform; the paragraph is its caption, and neighbors stand side by side |
| Fenced `console` block | `$ command` lines with their real output |

After a change:

```bash
tools/test-docs.py                # run all examples, check links
tools/test-docs.py --update 02    # write the real output into chapter 2
tools/test-docs.py --schemas      # also check the pipelines of the example project
tools/build-hugo.sh serve         # preview on http://localhost:1313
```

`tools/test-docs.py --help` lists the words that control a test. It needs `git` and
[uv](https://docs.astral.sh/uv/).

## Look of the website

Layouts and styles come from the shared theme
[molnar-hugo-theme](https://github.com/molnarai/molnar-hugo-theme); `tools/hugo` holds only the settings and
the GitHub/GitLab switch. `tools/hugo/go.mod` pins the theme's version. The first build downloads it, which needs
[Go](https://go.dev). To take the newest version:

```bash
cd tools/hugo && hugo mod get -u github.com/molnarai/molnar-hugo-theme && hugo mod tidy
```

## Publishing

Pushing `main` to GitHub builds the site. The pre-push hook also converts `docs/` for the ARC
wiki and pushes to `dokuwiki-arc-content`; this needs the campus network or the VPN. The wiki
has no switch, so each page is written three times: complete, and once per platform in
`:github` and `:gitlab`. These namespaces are generated; do not edit them in the wiki. Pages of
renamed or deleted chapters are reported and have to be removed by hand.

```bash
git config core.hooksPath tools/git-hooks           # once per clone
SKIP_DOKUWIKI=1 git push                            # push without the wiki
DOKUWIKI_REPO=/path/to/any/git/repo tools/publish-dokuwiki.sh   # dry run
```
