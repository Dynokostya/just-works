#!/usr/bin/env bash
# Run the staged-docs eval suite with `claude plugin eval`.
# Copies the current staged-docs and human-writing skills into skills/ first, so every run tests the latest version.
# Extra arguments pass through, for example: ./run.sh --case T1 --runs 1
set -euo pipefail

SUITE="$(cd "$(dirname "$0")" && pwd)"
SKILLS_SRC="${SKILLS_SRC:-$SUITE/../../.claude/skills}"

for s in staged-docs human-writing; do
  [ -d "$SKILLS_SRC/$s" ] || { echo "run.sh: skill not found: $SKILLS_SRC/$s" >&2; exit 1; }
done

cd "$SUITE"
rm -rf skills
mkdir skills
cp -R "$SKILLS_SRC/staged-docs" "$SKILLS_SRC/human-writing" skills/

claude plugin eval . --scaffold --trust-plugin --ablation none --no-publish \
  --allow-tools Write Edit Bash Agent --json results.json "$@"
