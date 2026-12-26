---
title: "0. Setup"
description: "Install Git, introduce yourself to it, and connect your computer to GitHub or GitLab with an SSH key."
weight: 1
---

# 0. Setup

**Goal.** Git runs on your computer, knows your name, and can talk to GitHub or
GitLab.

## 0.1 Install Git

| System | How |
|--------|-----|
| macOS | `xcode-select --install`, or `brew install git` |
| Windows | [Git for Windows](https://git-scm.com/downloads/win); it includes *Git Bash*, a terminal in which all commands of this tutorial work |
| Ubuntu, Debian | `sudo apt install git` |
| ARC cluster | already installed |

```console no-test
$ git --version
git version 2.49.0
```

Version 2.28 or newer is enough for this tutorial.

## 0.2 Introduce yourself

Git writes a name and an email address into every commit. Set them once per
computer:

```bash
git config --global user.name  "Ana Diaz"
git config --global user.email "ana@example.org"
git config --global init.defaultBranch main     # name of the first branch
git config --global pull.rebase false           # git pull merges
```

The address is visible to everyone who can read the repository.

🟦 GitHub offers a private address for this purpose: *Settings → Emails → Keep my
email addresses private*.

🟧 GitLab offers one as well: *Edit profile → Commit email → Use a private email*.

## 0.3 Create an SSH key

An SSH key identifies your computer, so you need not type a password. It has two
halves: the private key stays with you, the public key goes to the platform.

```bash
ssh-keygen -t ed25519          # press Enter for the file name, choose a passphrase
cat ~/.ssh/id_ed25519.pub      # the public half; copy this line
```

If `~/.ssh/id_ed25519` already exists, keep it and use it. Never copy or send the
file without `.pub`.

🟦 Paste the line at *Settings → SSH and GPG keys → New SSH key*, then test:

```console no-test
$ ssh -T git@github.com
Hi ana! You've successfully authenticated, but GitHub does not provide shell access.
```

🟧 Paste the line at *Edit profile → SSH keys → Add new key*, then test with the
name of your server:

```console no-test
$ ssh -T git@gitlab.com
Welcome to GitLab, @ana!
```

At the first contact, SSH asks whether you trust the server. Compare the
fingerprint with the one the platform publishes, then answer `yes`.

🟧 The ARC GitLab server is reachable only on campus or over the VPN.

## 0.4 Tools around Git

Everything here works with the plain `git` command. These tools use the same
repositories, and you can mix them freely:

- **Editors.** VS Code, JetBrains IDEs and JupyterLab (with an extension) show
  changes and commit with a click.
- 🟦 **`gh`**, the [GitHub CLI](https://cli.github.com), creates repositories and
  pull requests from the terminal.
- 🟧 **`glab`**, the [GitLab CLI](https://docs.gitlab.com/cli/), does the same for
  GitLab.

Next: [Working as a team, or a team of one](01-working-as-a-team.md).
