#!/usr/bin/env bash
# Convert docs/*.md into DokuWiki pages for the ARC wiki and (optionally) commit and push them.
#
#   tools/publish-dokuwiki.sh                     convert the working tree's docs/
#   tools/publish-dokuwiki.sh --ref main          convert docs/ as committed in a ref
#   tools/publish-dokuwiki.sh --commit            also commit and push the wiki content repo
#
# The conversion itself is done by ~/bin/dokuwiki-converter (Markdown -> DokuWiki).
# Around it this script
#   - writes every page three times: complete, and in <namespace>:github and :gitlab with one
#     platform only (tools/dokuwiki-platform.py),
#   - drops the YAML front matter,
#   - rewrites links between chapters (04-ci-cd.md#x -> tutorials:git:04-ci-cd#x),
#   - renders ```mermaid diagrams to PNG images in media/<namespace>/ (tools/dokuwiki-mermaid.py,
#     mermaid-cli via npx on first use) and shows them as {{tutorials:git:...png}}.
#
# Settings (environment variables):
#   DOKUWIKI_CONVERTER   default ~/bin/dokuwiki-converter
#   DOKUWIKI_REPO        default ~/AnalyticsResearchCluster/dokuwiki-arc-content
#   DOKUWIKI_NAMESPACE   default tutorials:git
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
converter="${DOKUWIKI_CONVERTER:-$HOME/bin/dokuwiki-converter}"
wiki_repo="${DOKUWIKI_REPO:-$HOME/AnalyticsResearchCluster/dokuwiki-arc-content}"
namespace="${DOKUWIKI_NAMESPACE:-tutorials:git}"
out="$wiki_repo/pages/${namespace//://}"
media="$wiki_repo/media/${namespace//://}"

ref=""
commit=false
while [[ $# -gt 0 ]]; do
  case "$1" in
    --ref)    ref="$2"; shift 2 ;;
    --commit) commit=true; shift ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "publish-dokuwiki: unknown argument '$1'" >&2; exit 2 ;;
  esac
done

[[ -x "$converter" ]] || { echo "publish-dokuwiki: converter not found: $converter" >&2; exit 1; }
[[ -d "$wiki_repo/.git" ]] || { echo "publish-dokuwiki: not a git repo: $wiki_repo" >&2; exit 1; }

# Source documents: the working tree, or docs/ as committed in --ref.
src="$root/docs"
tmp=""
if [[ -n "$ref" ]]; then
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  git -C "$root" archive "$ref" docs | tar -x -C "$tmp"
  src="$tmp/docs"
fi

# Bring the wiki repo up to date first: the wiki server commits page edits to it.
if $commit; then
  git -C "$wiki_repo" pull --rebase --autostash --quiet
fi

# This namespace is generated; its pages are overwritten.
# Each chapter is written three times: complete, and once for each platform in a sub-namespace.
# The versions do not depend on each other, so they are converted in parallel.
convert() {
  local v="$1" dir ns f name
  if [[ "$v" == all ]]; then dir="$out"; ns="$namespace"; else dir="$out/$v"; ns="$namespace:$v"; fi
  mkdir -p "$dir"
  for f in "$src"/*.md; do
    name="$(basename "$f" .md | tr '[:upper:]' '[:lower:]')"
    [[ "$name" == "_index" ]] && name="start"
    # Chapter links. DokuWiki drops leading digits from section names and joins words with "_".
    NS="$ns" perl -0pe '
        s/\A---\n.*?\n---\n\n?//s;                                       # front matter
        s{\]\(([A-Za-z0-9_-]+)\.md(?:\#([^)\s]*))?\)}{
            my ($p, $a) = (lc($1), lc($2 // "")); $p = "start" if $p eq "_index";
            $a =~ s/^[0-9-]+//; $a =~ tr/-/_/;
            "](" . $ENV{NS} . ":" . $p . ($a ne "" ? "#$a" : "") . ")"
        }ge;
      ' "$f" \
    | "$root/tools/dokuwiki-platform.py" before "$v" \
    | "$converter" --to-dokuwiki \
    | "$root/tools/dokuwiki-platform.py" after "$v" "$namespace" "$name" \
    | "$root/tools/dokuwiki-mermaid.py" "$name" "$namespace" "$media" \
    > "$dir/$name.txt"
    echo "$dir/$name.txt"
  done
}
convert all                    # first, because it renders the diagrams for all versions
pids=()
for v in github gitlab; do convert "$v" & pids+=($!); done
for pid in "${pids[@]}"; do wait "$pid"; done

# Pages of chapters that were renamed or deleted are reported, not removed.
for page in "$out"/*.txt "$out"/*/*.txt; do
  name="$(basename "$page" .txt)"
  [[ "$name" == "start" ]] && name="_index"
  [[ -e "$src/$name.md" ]] || echo "publish-dokuwiki: no chapter for $page; delete it by hand if it is obsolete" >&2
done

# Remove diagram images that no page uses any more (only files named <page>-<hash>.png).
if [[ -d "$media" ]]; then
  for img in "$media"/*-??????????.png; do
    [[ -e "$img" ]] || continue
    grep -rqF ":$(basename "$img")?" "$out" || rm -f "$img"
  done
fi

if $commit; then
  cd "$wiki_repo"
  rel="pages/${namespace//://}"
  mrel="media/${namespace//://}"
  git add -A -- "$rel" "$mrel"
  if git diff --cached --quiet -- "$rel" "$mrel"; then
    echo "publish-dokuwiki: no changes in $rel"
  else
    source_rev="$(git -C "$root" rev-parse --short "${ref:-HEAD}")"
    git commit --quiet -m "Update Git Tutorial ($namespace) from molnarai/GitTutorial@$source_rev" -- "$rel" "$mrel"
    git push --quiet origin HEAD
    echo "publish-dokuwiki: committed and pushed $rel"
  fi
fi
