#!/bin/bash
# Skill guard. Reminds Claude to load the coding skills for a file type when it
# changes a code file.
#   PreToolUse on Write and Edit: refuses the write once and names the skills.
#   PostToolUse on Bash: after a command changed code files, asks Claude to load
#   the skills and check the change. This needs "bashEditDiffEnabled": true.
# A skill counts as loaded when the transcript shows it after the last
# compaction: a Skill call, a slash command, a skill an agent preloads, or a
# skill Claude Code attached again after the compaction. Each agent is asked
# once per skill between two compactions, so a plain retry passes.
# Needs jq; without it, nothing is refused.
input=$(cat)
files=$(jq -r 'if .hook_event_name == "PostToolUse"
  then .tool_response.bashEditDiff.changedFiles[]?
  else .tool_input.file_path // empty end' <<<"$input")
want=()
while IFS= read -r file; do
  case "$file" in
    *.py) want+=(python-coding) ;;
    *.ts|*.mts|*.cts) want+=(typescript-coding) ;;
    *.tsx) want+=(react-coding typescript-coding) ;;
    *.jsx) want+=(react-coding) ;;
    *.swift) want+=(swift-coding) ;;
    *.cs) want+=(csharp-coding) ;;
  esac
done <<<"$files"
[[ ${#want[@]} -eq 0 ]] && exit 0

session=$(jq -r '.session_id // empty' <<<"$input")
transcript=$(jq -r '.transcript_path // empty' <<<"$input")
# A fork starts with the main conversation, so it is checked like the main
# session. Any other subagent has a transcript of its own.
agent=$(jq -r 'select(.agent_type != "fork") | .agent_id // empty' <<<"$input")
if [[ -n $agent ]]; then
  transcript=$(find "${transcript%.jsonl}/subagents" -name "agent-$agent.jsonl" 2>/dev/null | head -n 1)
fi
start=1
if [[ -f $transcript ]]; then
  start=$(grep -n '"subtype":"compact_boundary"' "$transcript" | tail -n 1 | cut -d: -f1)
  start=${start:-1}
fi

state="${TMPDIR:-/tmp}/just-works-skill-guard"
mkdir -p "$state"
missing=()
for skill in $(printf '%s\n' "${want[@]}" minimal-coding | sort -u); do
  mark="$state/$session-${agent:-main}-$start-$skill"
  [[ -e $mark ]] && continue
  touch "$mark"
  [[ -f $transcript ]] && tail -n "+$start" "$transcript" | grep -qE \
    "\"name\":\"Skill\",\"input\":\{\"skill\":\"$skill\"|<command-name>/?$skill</command-name>|\{\"name\":\"$skill\",\"path\":\"" \
    && continue
  missing+=("$skill")
done
[[ ${#missing[@]} -eq 0 ]] && exit 0

list=$(printf '%s and ' "${missing[@]}")
list=${list% and }
if [[ $(jq -r '.hook_event_name' <<<"$input") == PostToolUse ]]; then
  jq -n --arg reason "This command changed code files. Load $list with the Skill tool and check the change against them." \
    '{decision: "block", reason: $reason}'
else
  jq -n --arg reason "Before writing ${files##*/}, load $list with the Skill tool, then retry this write." \
    '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $reason}}'
fi
