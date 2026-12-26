#!/bin/bash
# Tests .claude/hooks/skill-guard.sh with sample hook input and a throwaway
# state folder. Usage: bash tests/skill-guard.sh
set -u
guard="$(cd "$(dirname "$0")/.." && pwd)/.claude/hooks/skill-guard.sh"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export TMPDIR="$work/tmp"
mkdir -p "$TMPDIR"
failed=0

# check NAME EXPECTED INPUT_JSON: EXPECTED is "pass" for no output, or a list
# of words that must all appear in the hook's answer. A word that starts with
# "!" must not appear.
check() {
  local name=$1 expected=$2 out word ok=1
  out=$(bash "$guard" <<<"$3")
  if [[ $expected == pass ]]; then
    [[ -z $out ]] || ok=0
  else
    [[ -n $out ]] || ok=0
    for word in $expected; do
      if [[ $word == '!'* ]]; then [[ $out != *"${word#!}"* ]] || ok=0; else [[ $out == *"$word"* ]] || ok=0; fi
    done
  fi
  if [[ $ok -eq 1 ]]; then echo "ok   $name"; else echo "FAIL $name: $out"; failed=1; fi
}

# write SESSION FILE [AGENT_ID AGENT_TYPE]: PreToolUse input for a Write call.
write() {
  jq -cn --arg s "$1" --arg f "$2" --arg t "$work/$1.jsonl" --arg a "${3:-}" --arg at "${4:-}" \
    '{hook_event_name: "PreToolUse", session_id: $s, transcript_path: $t, tool_input: {file_path: $f}}
     + (if $a == "" then {} else {agent_id: $a, agent_type: $at} end)'
}

# bash_edit SESSION FILE...: PostToolUse input for a Bash call that changed FILEs.
bash_edit() {
  local s=$1
  shift
  jq -cn --arg s "$s" --arg t "$work/$s.jsonl" '{hook_event_name: "PostToolUse", session_id: $s,
    transcript_path: $t, tool_response: {bashEditDiff: {changedFiles: $ARGS.positional}}}' --args "$@"
}

skill_call() { printf '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Skill","input":{"skill":"%s"}}]}}\n' "$1"; }
boundary='{"type":"system","subtype":"compact_boundary"}'
attached() { printf '{"attachment":{"type":"invoked_skills","skills":[{"name":"%s","path":"userSettings:%s"}]}}\n' "$1" "$1"; }

check "other file types pass" pass "$(write s1 /p/README.md)"
check "first .py write is refused" "deny python-coding minimal-coding a.py" "$(write s1 /p/a.py)"
check "retry passes" pass "$(write s1 /p/a.py)"
check "first .tsx write asks for the React and TypeScript skills" "deny react-coding typescript-coding !minimal-coding" "$(write s1 /p/App.tsx)"
check "a .jsx write asks for no TypeScript skill" "deny react-coding !typescript-coding" "$(write s1j /p/Old.jsx)"
check "a .mts write asks for the TypeScript skill" "deny typescript-coding" "$(write s1m /p/mod.mts)"

{ skill_call python-coding; skill_call minimal-coding; } > "$work/s2.jsonl"
check "loaded skills pass" pass "$(write s2 /p/a.py)"

echo '{"message":{"content":"<command-name>/python-coding</command-name>"}}' > "$work/s3.jsonl"
check "slash command counts as loaded" "deny minimal-coding !python-coding" "$(write s3 /p/a.py)"

{ skill_call python-coding; skill_call minimal-coding; echo "$boundary"; attached minimal-coding; } > "$work/s4.jsonl"
check "only the skill dropped at compaction is asked for again" "deny python-coding !minimal-coding" "$(write s4 /p/a.py)"

{ skill_call python-coding; skill_call minimal-coding; } > "$work/s5.jsonl"
check "before compaction: loaded" pass "$(write s5 /p/a.py)"
echo "$boundary" >> "$work/s5.jsonl"
check "after compaction: asked again" "deny python-coding minimal-coding" "$(write s5 /p/a.py)"

mkdir -p "$work/s6/subagents/workflows/run1"
: > "$work/s6.jsonl"
printf '%s\n' '{"message":{"content":"<command-name>python-coding</command-name>"}}' \
  '{"message":{"content":"<command-name>minimal-coding</command-name>"}}' > "$work/s6/subagents/agent-a1.jsonl"
check "agent with preloaded skills passes" pass "$(write s6 /p/a.py a1 python-helper)"
skill_call python-coding > "$work/s6/subagents/workflows/run1/agent-w1.jsonl"
check "workflow agent is checked on its own transcript" "deny minimal-coding !python-coding" "$(write s6 /p/a.py w1 workflow)"
check "agent without a transcript is asked once" "deny python-coding" "$(write s6 /p/a.py a2 general-purpose)"
check "an agent's refusal leaves the main session's reminder" "deny python-coding" "$(write s6 /p/a.py)"

{ skill_call python-coding; skill_call minimal-coding; } > "$work/s7.jsonl"
check "fork uses the main transcript" pass "$(write s7 /p/a.py f1 fork)"

check "shell edit of a code file gets a reminder" "block typescript-coding minimal-coding" "$(bash_edit s8 /p/a.ts /p/notes.md)"
check "second shell edit passes" pass "$(bash_edit s8 /p/a.ts)"
check "shell command without code changes passes" pass "$(bash_edit s9 /p/notes.md)"
check "shell command without a change list passes" pass \
  '{"hook_event_name":"PostToolUse","session_id":"s9","tool_response":{"stdout":""}}'

exit "$failed"
