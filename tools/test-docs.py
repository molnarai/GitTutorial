#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml", "jsonschema"]
# ///
"""Run the examples of the tutorial and compare them with docs/.

    tools/test-docs.py                 check all chapters
    tools/test-docs.py 02 03           check some chapters
    tools/test-docs.py --update [02]   write the real output into the console blocks
    tools/test-docs.py --schemas       also check the pipelines against the published schemas (network)

    ```console                 "$ command" lines with their output, run in one sandbox per chapter
    ```console new             start again in an empty sandbox
    ```console no-test         not run
    ```LANG file=NAME save     write the block to NAME in the current folder of the sandbox
    ```LANG example=PATH       must be a part of examples/bike-share/PATH

The sandbox has its own home folder and a clock that advances one minute per git command, so
commit ids are always the same. Links between chapters are checked as well.
Needs git and uv (https://docs.astral.sh/uv/).
"""
import argparse
import difflib
import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS, EXAMPLE = ROOT / "docs", ROOT / "examples/bike-share"
SCHEMAS = {
    "github": "https://json.schemastore.org/github-workflow.json",
    "gitlab": "https://gitlab.com/gitlab-org/gitlab/-/raw/master/app/assets/javascripts/editor/schema/ci.json",
}
CONFIG = """[user]
    name = Ana Diaz
    email = ana@example.org
[init]
    defaultBranch = main
[pull]
    rebase = false
"""
SHIM = """#!/bin/sh
t=$(($(cat "$SANDBOX/clock") + 60)); echo $t > "$SANDBOX/clock"
export GIT_AUTHOR_DATE="$t -0500" GIT_COMMITTER_DATE="$t -0500"
exec {git} "$@"
"""


class Sandbox:
    def __init__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="git-tutorial-")).resolve()
        self.home = self.dir / "home"
        self.cwd = self.home
        (self.dir / "bin").mkdir()
        self.home.mkdir()
        (self.home / ".gitconfig").write_text(CONFIG)
        (self.dir / "clock").write_text("1789477200\n")          # 2026-09-15 08:00 -0500
        shim = self.dir / "bin/git"
        shim.write_text(SHIM.replace("{git}", shutil.which("git")))
        shim.chmod(0o755)
        keep = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env = keep | {
            "HOME": str(self.home), "SANDBOX": str(self.dir), "PATH": f"{self.dir}/bin:{os.environ['PATH']}",
            "GIT_CONFIG_NOSYSTEM": "1", "XDG_CONFIG_HOME": str(self.home / ".config"), "LC_ALL": "C", "TZ": "EST5",
            "GIT_PAGER": "cat", "GIT_EDITOR": "true", "GIT_TERMINAL_PROMPT": "0", "PYTHONDONTWRITEBYTECODE": "1"}

    def run(self, command):
        script = f"{command}\nr=$?; pwd > \"$SANDBOX/cwd\"; exit $r"
        p = subprocess.run(["bash", "-c", script], cwd=self.cwd, env=self.env, text=True,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        self.cwd = Path((self.dir / "cwd").read_text().strip())
        lines = p.stdout.replace(str(self.home), "/home/ana").rstrip("\n").split("\n")
        return [x.rstrip() for x in lines] if p.stdout.strip() else []

    def close(self):
        shutil.rmtree(self.dir)


def console(sandbox, body):
    out, i = [], 0
    while i < len(body):
        if not body[i].startswith("$ "):
            i += 1                                  # old output
            continue
        command = [body[i][2:]]
        out.append(body[i])
        i += 1
        while i < len(body) and body[i].startswith("> "):
            command.append(body[i][2:])
            out.append(body[i])
            i += 1
        out += sandbox.run("\n".join(command))
    return out


def chapter(path, update):
    lines, out, problems, i = path.read_text().split("\n"), [], [], 0
    sandbox = Sandbox()
    while i < len(lines):
        out.append(lines[i])
        if not lines[i].startswith("```"):
            i += 1
            continue
        start, words = i + 1, lines[i][3:].split()
        i += 1
        body = []
        while lines[i] != "```":
            body.append(lines[i])
            i += 1
        i += 1
        options = dict(w.partition("=")[::2] for w in words[1:])
        lang = words[0] if words else ""
        if lang == "yaml":
            try:
                yaml.safe_load("\n".join(body))
            except yaml.YAMLError as e:
                problems.append(f"{path.name}:{start}: {e}")
        if "example" in options:
            source = (EXAMPLE / options["example"]).read_text()
            if "\n" + "\n".join(body) + "\n" not in "\n" + source:
                problems.append(f"{path.name}:{start}: differs from examples/bike-share/{options['example']}")
        if "save" in options:
            target = sandbox.cwd / options["file"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("\n".join(body) + "\n")
        if lang == "console" and "no-test" not in options:
            if "new" in options:
                sandbox.close()
                sandbox = Sandbox()
            real = console(sandbox, body)
            if real != body and not update:
                diff = "\n".join(difflib.unified_diff(body, real, "docs", "real", lineterm=""))
                problems.append(f"{path.name}:{start}:\n{diff}")
            body = real
        out += body + ["```"]
    sandbox.close()
    if update:
        path.write_text("\n".join(out))
    return problems


def slug(heading):
    text = re.sub(r"[`*]", "", heading.strip().lower())
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def links():
    text = {p.name: re.sub(r"^```.*?^```", "", p.read_text(), flags=re.M | re.S) for p in DOCS.glob("*.md")}
    anchors = {n: {slug(h) for h in re.findall(r"^#+ (.*)$", t, re.M)} for n, t in text.items()}
    return [f"{n}: broken link {file}{'#' + a if a else ''}" for n, t in text.items()
            for file, a in re.findall(r"\]\(([\w-]+\.md)(?:#([^)]*))?\)", t)
            if file not in anchors or (a and a not in anchors[file])]


def report(level, text):
    """Print a message; on GitHub also as an annotation, which is readable without the log."""
    print(f"{level}: {text}", flush=True)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        escaped = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::{level}::{escaped}", flush=True)


def schemas():
    import jsonschema
    files = [("github", p) for p in (EXAMPLE / ".github/workflows").glob("*.yml")]
    files += [("gitlab", EXAMPLE / ".gitlab-ci.yml")] + [("gitlab", p) for p in (EXAMPLE / "ci").glob("*.yml")]
    problems = []
    for kind, url in SCHEMAS.items():
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                validator = jsonschema.Draft7Validator(json.load(r))
        except (OSError, ValueError, http.client.HTTPException) as e:      # the site is down or refuses us
            report("warning", f"{kind} pipelines not checked, no schema from {url}: {e}")
            continue
        for k, p in files:
            if k == kind:
                data = {("on" if key is True else key): v for key, v in yaml.safe_load(p.read_text()).items()}
                problems += [f"{p.relative_to(ROOT)}: {'/'.join(map(str, e.path))}: {e.message[:200]}"
                             for e in validator.iter_errors(data)]
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chapters", nargs="*")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--schemas", action="store_true")
    args = ap.parse_args()
    paths = [p for p in sorted(DOCS.glob("*.md")) if not args.chapters or p.name[:2] in args.chapters]
    with ThreadPoolExecutor() as pool:
        jobs = [pool.submit(chapter, p, args.update) for p in paths] + ([pool.submit(schemas)] if args.schemas else [])
        problems = [x for j in jobs for x in j.result()]
    problems += links()
    for problem in problems:
        report("error", problem)
    if not problems:
        print(f"{len(paths)} files, no problems")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
