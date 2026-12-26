#!/usr/bin/env bash
# Run one staged-docs case (T1, T3 or T5a) once in OpenAI Codex and save what it did, for grading by hand.
# Usage: ./codex-run.sh T1|T3|T5a
# Output in codex-out/<case>/: prompt.txt, last-message.md, changed.txt (A added, M modified, D deleted),
# contents.txt (the text of every added or modified file), events.jsonl, stderr.log.
set -euo pipefail

SUITE="$(cd "$(dirname "$0")" && pwd)"
SKILLS_SRC="${SKILLS_SRC:-$SUITE/../../.claude/skills}"
CASE="${1:-}"

case "$CASE" in
  T1|T3|T5a) ;;
  *) echo "usage: $0 T1|T3|T5a" >&2; exit 2 ;;
esac
for s in staged-docs human-writing; do
  [ -d "$SKILLS_SRC/$s" ] || { echo "codex-run.sh: skill not found: $SKILLS_SRC/$s" >&2; exit 1; }
done

CASE_DIR="$SUITE/evals/$CASE"
OUT="$SUITE/codex-out/$CASE"
TMP_BASE="${TMPDIR:-/tmp}"
WS="$(mktemp -d "${TMP_BASE%/}/staged-docs-$CASE.XXXXXX")"
BEFORE="$(mktemp)"
AFTER="$(mktemp)"
rm -rf "$OUT"
mkdir -p "$OUT"

# The same starting workspace as the claude run, plus both skills where Codex looks for repository skills.
(cd "$WS" && bash "$CASE_DIR/fixture.sh")
mkdir -p "$WS/.agents/skills"
cp -R "$SKILLS_SRC/staged-docs" "$SKILLS_SRC/human-writing" "$WS/.agents/skills/"

# The case prompt without its frontmatter, with the Claude Code invocation rewritten to the Codex one.
awk 'n >= 2; /^---[[:space:]]*$/ && n < 2 { n++ }' "$CASE_DIR/prompt.md" \
  | sed '/./,$!d' | sed 's#/staged-docs:staged-docs#$staged-docs#g' > "$OUT/prompt.txt"

snapshot() { (cd "$WS" && find . -type f ! -path './.agents/*' -print0 | sort -z | xargs -0 shasum -a 256); }
snapshot > "$BEFORE"

status=0
codex exec --skip-git-repo-check --sandbox workspace-write -C "$WS" \
  --output-last-message "$OUT/last-message.md" --json "$(cat "$OUT/prompt.txt")" \
  > "$OUT/events.jsonl" 2> "$OUT/stderr.log" || status=$?

snapshot > "$AFTER"
# shasum lines are "<64-character hash>  ./path".
awk 'NR == FNR { b[substr($0, 67)] = substr($0, 1, 64); next }
     { p = substr($0, 67); h = substr($0, 1, 64)
       if (!(p in b)) print "A " p; else if (b[p] != h) print "M " p
       delete b[p] }
     END { for (p in b) print "D " p }' "$BEFORE" "$AFTER" | sort -k2 > "$OUT/changed.txt"

while read -r flag path; do
  echo "===== $flag $path"
  [ "$flag" = D ] || cat "$WS/$path"
  echo
done < "$OUT/changed.txt" > "$OUT/contents.txt"

rm -f "$BEFORE" "$AFTER"
echo "codex exit status: $status"
echo "workspace: $WS"
echo "output: $OUT"
echo "changed files:"
sed 's/^/  /' "$OUT/changed.txt"
