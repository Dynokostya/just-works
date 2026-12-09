#!/bin/bash
# Claude Code status line. Reads JSON on stdin. Needs jq.
# Line 1: model | clock | context · cost | path git:(branch) ✗   (robbyrussell colours)
# Line 2: 5h -> used% reset in … | 7d -> used% reset in …
input=$(cat)
j() { echo "$input" | jq -r "$1 // empty" 2>/dev/null; }

RESET=$'\033[0m'; DIM=$'\033[2m'
BGREEN=$'\033[1;32m'; BCYAN=$'\033[1;36m'; BBLUE=$'\033[1;34m'
RED=$'\033[31m'; BRED=$'\033[1;31m'; YELLOW=$'\033[33m'; GREEN=$'\033[32m'
SEP=" ${DIM}|${RESET} "

# Model name only, plus clock
model=$(j '.model.display_name'); model="${model% (*context)}"
line1="${BGREEN}${model}${RESET}${SEP}$(date +%H:%M)"

cost=$(j '.cost.total_cost_usd'); [ -n "$cost" ] && cost=$(env LC_ALL=C printf ' %s· $%.2f%s' "$DIM" "$cost" "$RESET")

# Context: current window = last request's input incl. cache (total_input_tokens is the session sum)
used=$(echo "$input" | jq -r '.context_window.current_usage | if . then (.input_tokens + .cache_creation_input_tokens + .cache_read_input_tokens) else empty end' 2>/dev/null)
if [ -n "$used" ]; then
  k=$((used / 1000))
  # red from 150k, compact at 200k
  if [ "$used" -ge 150000 ]; then line1="$line1$SEP${BRED}!! ctx ${k}k/200k${RESET}$cost"
  elif [ "$used" -ge 100000 ]; then line1="$line1$SEP${YELLOW}ctx ${k}k/200k${RESET}$cost"
  else line1="$line1${SEP}${GREEN}ctx ${k}k/200k${RESET}$cost"; fi
fi

# Path and git, robbyrussell style
dir=$(j '.workspace.current_dir'); [ -z "$dir" ] && dir=$(j '.cwd')
if [ -n "$dir" ]; then
  full="$dir"
  case "$dir" in "$HOME"*) dir="~${dir#"$HOME"}";; esac
  line1="$line1$SEP${BCYAN}${dir}${RESET}"
  branch=$(git --no-optional-locks -C "$full" symbolic-ref --short HEAD 2>/dev/null \
    || git --no-optional-locks -C "$full" rev-parse --short HEAD 2>/dev/null)
  if [ -n "$branch" ]; then
    line1="$line1 ${BBLUE}git:(${RED}${branch}${BBLUE})${RESET}"
    [ -n "$(git --no-optional-locks -C "$full" status --porcelain 2>/dev/null | head -1)" ] \
      && line1="$line1 ${YELLOW}✗${RESET}"
  fi
fi

# Line 2: rate limits
pct_color() {
  if [ "$1" -ge 90 ]; then printf '%s' "$BRED"
  elif [ "$1" -ge 70 ]; then printf '%s' "$YELLOW"
  else printf '%s' "$GREEN"; fi
}
left() {
  s=$(( $1 - $(date +%s) )); [ "$s" -lt 0 ] && s=0
  d=$((s / 86400)); h=$((s % 86400 / 3600)); m=$((s % 3600 / 60))
  if [ "$d" -gt 0 ]; then echo "${d}d ${h}h"
  elif [ "$h" -gt 0 ]; then echo "${h}h ${m}m"
  else echo "${m}m"; fi
}
limit() {
  p=$(j ".rate_limits.$1.used_percentage"); r=$(j ".rate_limits.$1.resets_at")
  [ -z "$p" ] && return
  p=${p%.*}
  out="$2 -> $(pct_color "$p")${p}%${RESET}"
  [ -n "$r" ] && out="$out ${DIM}reset in $(left "${r%.*}")${RESET}"
  printf '%s' "$out"
}
five=$(limit five_hour 5h); week=$(limit seven_day 7d)
line2=""
for part in "$five" "$week"; do
  [ -z "$part" ] && continue
  [ -n "$line2" ] && line2="$line2$SEP"
  line2="$line2$part"
done

printf '%s' "$line1"
[ -n "$line2" ] && printf '\n%s' "$line2"
exit 0
