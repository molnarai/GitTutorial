#!/usr/bin/env python3
"""Platform selection for the DokuWiki export (a filter).

    dokuwiki-platform.py before PLATFORM                 Markdown -> Markdown
    dokuwiki-platform.py after PLATFORM NAMESPACE PAGE   DokuWiki -> DokuWiki

PLATFORM is all, github or gitlab. "before" keeps what belongs to PLATFORM, with the rules
of tools/hugo/static/platforms.js:
    heading with a colored square     the section up to the next heading of that level
    heading with the scales sign      comparison; left out when one platform is chosen
    paragraph, list item, table row that starts with a square
    table column whose header starts with a square
    code block directly below a paragraph that starts with a square
"after" adds links to the other versions of the page and protects inline code from
DokuWiki's typography.
"""
import re
import sys

SQUARE = {"🟦": "github", "🟧": "gitlab"}
LABEL = {"github": "GitHub", "gitlab": "GitLab"}
PLAIN = "console|output|gitignore|markdown"      # shown without highlighting
PIPE = "\ue000"     # an escaped | inside a Markdown table cell


def squares(text):
    return {SQUARE[c] for c in text if c in SQUARE}


def leading(text):
    m = re.match(r"\s*([🟦🟧]+)", text)
    return squares(m.group(1)) if m else set()


def table(rows, platform):
    cells = [[c.strip() for c in re.sub(r"^\||\|$", "", r.strip()).split("|")] for r in rows]
    keep = [platform == "all" or not leading(h) or platform in leading(h) for h in cells[0]]
    out = []
    for n, r in enumerate(cells):
        own = leading(r[0]) if n > 1 else set()
        if platform != "all" and own and platform not in own:
            continue
        # DokuWiki reads an empty cell as a column span, so give it a blank
        out.append("| " + " | ".join(c or "\u00a0" for c, k in zip(r, keep) if k) + " |")
    return out


def before(text, platform):
    lines, out, stack, i = text.replace("\\|", PIPE).split("\n"), [], [], 0
    caption = set()         # platforms of the paragraph above, if it is directly above
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^(#{1,6})\s", line)
        if m:
            while stack and stack[-1][0] >= len(m.group(1)):
                stack.pop()
            own = {"compare"} if "⚖" in line else squares(line)
            if own:
                stack.append((len(m.group(1)), own))
        shown = platform == "all" or not stack or platform in stack[-1][1]
        block = [line]
        i += 1
        own = set()
        if line.startswith("```"):
            fence = re.match(r"`+", line).group(0)
            while lines[i].strip() != fence:
                block.append(lines[i])
                i += 1
            block.append(lines[i])
            i += 1
            shown = shown and (platform == "all" or not caption or platform in caption)
            block[0] = fence + (line[len(fence):].split() or [""])[0]
        elif line.startswith("|"):
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            block = table(block, platform)
        elif line.strip() and not m:
            item = re.match(r"^\s*([-*+]|\d+\.)\s", line)
            while i < len(lines) and lines[i].strip() and not re.match(r"^(```|\||#|\s*([-*+]|\d+\.)\s)", lines[i]):
                block.append(lines[i])
                i += 1
            own = leading(line if not item else line[item.end():])
            shown = shown and (platform == "all" or not own or platform in own)
            if item:
                own = set()
        if line.strip():
            caption = own
        if shown and (line.strip() or (out and out[-1].strip())):      # no double empty lines
            out += block
    return "\n".join(out) + "\n"


def after(text, platform, namespace, page):
    text = re.sub(r"<code (?:%s)>" % PLAIN, "<code text>", text)
    # protect code blocks while the running text is changed
    parts = re.split(r"(<code\b[^>]*>\n.*?\n</code>)", text, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"(\[\[[^\]|]*\|)''(.+?)''\]\]", r"\1\2]]", parts[i])   # no markup in link labels
        parts[i] = re.sub(r"<(https?://[^>\s]+)>", r"\1", parts[i])                 # plain addresses become links
        parts[i] = re.sub(r"''(.+?)''(?!')", lambda m: "''%%" + m.group(1) + "%%''", parts[i])
    text = "".join(parts).replace(PIPE, "|")

    links = []
    for v, label in [("all", "both platforms")] + [(p, f"{s} {LABEL[p]} only") for s, p in SQUARE.items()]:
        target = f"{namespace}:{page}" if v == "all" else f"{namespace}:{v}:{page}"
        links.append(f"**{label}**" if v == platform else f"[[{target}|{label}]]")
    head, sep, rest = text.partition(" ======\n")
    return head + sep + "\nThis page for: " + " · ".join(links) + "\n" + rest


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("before", "after"):
        sys.exit(__doc__)
    source = sys.stdin.read()
    sys.stdout.write(before(source, sys.argv[2]) if sys.argv[1] == "before" else after(source, *sys.argv[2:5]))
