#!/bin/bash
# Tests install.sh and bin/cli.mjs in throwaway home folders. Each case runs
# with both installers, and the two must leave identical files behind.
# Usage: bash tests/installers.sh
set -u
repo="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
failed=0

ok()   { echo "ok   $1"; }
fail() { echo "FAIL $1"; failed=1; }
# expect NAME COMMAND...: the command must succeed.
expect() { local name=$1; shift; if "$@" >/dev/null 2>&1; then ok "$name"; else fail "$name"; fi; }

# A copy of the shipped files that a case may change.
copy_repo() {
    mkdir -p "$1"
    cp -R "$repo/.claude" "$repo/.codex" "$repo/instructions" "$repo/bin" "$repo/install.sh" "$repo/package.json" "$1/"
    rm -rf "$1/.claude/plans" "$1/.claude/settings.local.json"
}

# run KIND SOURCE HOME ARGS...: run one installer (sh or mjs) with HOME as the home folder.
run() {
    local kind=$1 src=$2 home=$3
    shift 3
    mkdir -p "$home"
    if [[ $kind == sh ]]; then set -- bash "$src/install.sh" "$@"; else set -- node "$src/bin/cli.mjs" "$@"; fi
    HOME="$home" CLAUDE_CONFIG_DIR="$home/.claude" CODEX_HOME="$home/.codex" "$@" </dev/null
}

src="$work/src"
copy_repo "$src"

# 1. Both installers build the same tree.
while IFS= read -r flags; do
    for kind in sh mjs; do
        # shellcheck disable=SC2086
        run $kind "$src" "$work/parity/$kind" --no-backup $flags >/dev/null 2>&1 || fail "install with '$flags' ($kind)"
    done
    expect "same tree: ${flags:-(no flags)}" diff -r "$work/parity/sh" "$work/parity/mjs"
    rm -rf "$work/parity"
done <<'FLAGS'

--personal
--azure --personal
--azure
--skip-skills-codex
--claude-only --skip-config
--codex-only
FLAGS

for kind in sh mjs; do
    home="$work/$kind"

    # 2. Unknown options are an error.
    if run $kind "$src" "$home-opt" --no-backup --no-such-option >/dev/null 2>&1; then fail "unknown option is refused ($kind)"; else ok "unknown option is refused ($kind)"; fi

    # 3. A first install, then an update that drops a skill and the agents.
    run $kind "$src" "$home" --no-backup --personal >/dev/null 2>&1 || fail "first install ($kind)"
    expect "skills are installed ($kind)" test -f "$home/.claude/skills/minimal-coding/SKILL.md"
    expect "instructions are installed ($kind)" cmp "$src/instructions/claude-global.md" "$home/.claude/CLAUDE.md"
    expect "Codex instructions are installed ($kind)" cmp "$src/instructions/codex-global.md" "$home/.codex/AGENTS.md"
    expect "the mode is recorded ($kind)" grep -qx '# mode: personal' "$home/.claude/.just-works-manifest"

    mkdir -p "$home/.claude/agents" "$home/.claude/skills/my-own"
    echo mine > "$home/.claude/agents/my-agent.md"
    echo mine > "$home/.claude/skills/my-own/SKILL.md"
    echo old > "$home/.claude/agents/python-code-writer.md"
    echo "agents/python-code-writer.md" >> "$home/.claude/.just-works-manifest"

    # The user edits both config files.
    jq '.theme = "dark" | .permissions.defaultMode = "auto" | del(.hooks.Notification)
        | .permissions.deny -= ["Read(**/uv.lock)"]' "$home/.claude/settings.json" > "$home/s.json" && mv "$home/s.json" "$home/.claude/settings.json"
    echo '# my edit' >> "$home/.codex/config.toml"

    # The next version drops a skill and changes both shipped config files.
    next="$work/next-$kind"
    copy_repo "$next"
    rm -rf "$next/.claude/skills/rest-api"
    jq '.env.NEW_SHIPPED_KEY = "1" | .permissions.deny += ["Read(**/new-rule)"]' "$next/.claude/settings.json" > "$next/s.json" && mv "$next/s.json" "$next/.claude/settings.json"
    echo '# shipped change' >> "$next/.codex/config.toml"

    run $kind "$next" "$home" --no-backup > "$home.log" 2>&1 || fail "update ($kind)"
    expect "an update without flags keeps the personal mode ($kind)" grep -q 'Using --personal from the last install' "$home.log"
    expect "a dropped skill is pruned ($kind)" test ! -e "$home/.claude/skills/rest-api"
    expect "a retired agent is pruned ($kind)" test ! -e "$home/.claude/agents/python-code-writer.md"
    expect "the user's own agent stays ($kind)" test -f "$home/.claude/agents/my-agent.md"
    expect "the user's own skill stays ($kind)" test -f "$home/.claude/skills/my-own/SKILL.md"
    s="$home/.claude/settings.json"
    expect "settings: the user's new key stays ($kind)" jq -e '.theme == "dark"' "$s"
    expect "settings: the user's changed value stays ($kind)" jq -e '.permissions.defaultMode == "auto"' "$s"
    expect "settings: a hook the user removed stays removed ($kind)" jq -e '.hooks | has("Notification") | not' "$s"
    expect "settings: a rule the user removed stays removed ($kind)" jq -e '.permissions.deny | index("Read(**/uv.lock)") | not' "$s"
    expect "settings: a new shipped key arrives ($kind)" jq -e '.env.NEW_SHIPPED_KEY == "1"' "$s"
    expect "settings: a new shipped rule arrives ($kind)" jq -e '.permissions.deny | index("Read(**/new-rule)")' "$s"
    expect "config.toml: the edited file is kept ($kind)" grep -qx '# my edit' "$home/.codex/config.toml"
    expect "config.toml: the new version is written beside it ($kind)" cmp "$next/.codex/config.toml" "$home/.codex/config.toml.just-works-new"

    # 4. A second run of the same version changes nothing.
    before="$(cd "$home" && find . -type f -exec cksum {} + | sort)"
    run $kind "$next" "$home" --no-backup > "$home.log2" 2>&1 || fail "second run ($kind)"
    after="$(cd "$home" && find . -type f -exec cksum {} + | sort)"
    if [[ $before == "$after" ]]; then ok "a second run changes nothing ($kind)"; else fail "a second run changes nothing ($kind)"; fi

    # 5. --default goes back to the default settings, --force-config replaces an edited file.
    run $kind "$next" "$home" --no-backup --default --force-config >/dev/null 2>&1 || fail "--default ($kind)"
    expect "--default --force-config installs the default settings ($kind)" cmp "$next/.claude/settings.json.default" "$home/.claude/settings.json"
    expect "--default is recorded ($kind)" grep -qx '# mode: default' "$home/.claude/.just-works-manifest"

    # 6. A source without skills is refused, and the installed skills stay.
    rm -rf "$next/.claude/skills" "$next/.codex/skills"
    if run $kind "$next" "$home" --no-backup >/dev/null 2>&1; then fail "an empty source is refused ($kind)"; else ok "an empty source is refused ($kind)"; fi
    expect "the installed skills stay ($kind)" test -f "$home/.claude/skills/minimal-coding/SKILL.md"

    # 7. A settings file from before this installer kept a record: the user's values stay, shipped keys arrive.
    legacy="$work/legacy-$kind"
    mkdir -p "$legacy/.claude"
    echo '{"theme": "dark", "permissions": {"deny": ["Read(my-rule)"]}}' > "$legacy/.claude/settings.json"
    run $kind "$src" "$legacy" --no-backup --claude-only >/dev/null 2>&1 || fail "install over an older settings file ($kind)"
    expect "older settings: the user's values stay ($kind)" jq -e '.theme == "dark" and (.permissions.deny | index("Read(my-rule)"))' "$legacy/.claude/settings.json"
    expect "older settings: shipped keys arrive ($kind)" jq -e '.hooks.PreToolUse and (.permissions.deny | index("Read(//**/.env)"))' "$legacy/.claude/settings.json"

    # 8. Files that are symlinks are left as they are.
    linked="$work/linked-$kind"
    mkdir -p "$linked/.claude" "$linked/elsewhere"
    echo "my rules" > "$linked/elsewhere/CLAUDE.md"
    ln -s "$linked/elsewhere/CLAUDE.md" "$linked/.claude/CLAUDE.md"
    run $kind "$src" "$linked" --no-backup --claude-only >/dev/null 2>&1 || fail "install over a link ($kind)"
    expect "a linked CLAUDE.md stays a link ($kind)" test -L "$linked/.claude/CLAUDE.md"
    expect "the file behind the link is untouched ($kind)" grep -qx 'my rules' "$linked/elsewhere/CLAUDE.md"
done

# 9. After the same steps, both installers leave the same settings behind.
expect "both installers merge settings the same way" cmp "$work/legacy-sh/.claude/settings.json" "$work/legacy-mjs/.claude/settings.json"

exit "$failed"
