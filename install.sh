#!/usr/bin/env bash
set -euo pipefail

# CDPATH makes cd print the folder, so its output is dropped
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null && pwd)"
# Same variables Claude Code and Codex read, so a second profile (~/.claude-2) can be targeted
CLAUDE_HOME="${CLAUDE_CONFIG_DIR:-${HOME}/.claude}"
CODEX_HOME="${CODEX_HOME:-${HOME}/.codex}"
AGENTS_HOME="${HOME}/.agents"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
BACKUP_DIR="${HOME}/just-works-backups/${TIMESTAMP}"

# Flags
PERSONAL=false
AZURE=false
DEFAULT_MODE=false
FORCE_CONFIG=false
DRY_RUN=false
CLAUDE_ONLY=false
CODEX_ONLY=false
SKIP_CONFIG=false
SKIP_STATUSLINE=false
SKIP_SKILLS_CLAUDE=false
SKIP_SKILLS_CODEX=false
DO_BACKUP=true

# Colors
if [[ -t 1 ]]; then
    GREEN='\033[0;32m'
    YELLOW='\033[0;33m'
    RED='\033[0;31m'
    BOLD='\033[1m'
    NC='\033[0m'
else
    GREEN='' YELLOW='' RED='' BOLD='' NC=''
fi

info()  { echo -e "${GREEN}[+]${NC} $*"; }
warn()  { echo -e "${YELLOW}[!]${NC} $*"; }
error() { echo -e "${RED}[x]${NC} $*" >&2; }

usage() {
    cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Install just-works skills, instructions and settings globally.

Options:
  --personal      Use opinionated settings (permissions, hooks, sounds)
                  Default: minimal *.default configs
  --azure         Use Azure OpenAI config instead of direct OpenAI API
  --default       Forget the --personal and --azure of the last install
  --force-config  Replace settings.json and config.toml even when you edited them
  --skip-config      Skip installing settings/config files (still migrates a legacy rtk hook)
  --skip-statusline  Skip installing statusline-command.sh
  --skip-skills-claude  Skip installing Claude Code skills
  --skip-skills-codex   Skip installing Codex skills
  --claude-only   Install only Claude Code files (~/.claude/, plus shared skills in ~/.agents/)
  --codex-only    Install only Codex files (~/.codex/, ~/.agents/)
  --dry-run       Show what would be installed without making changes
  --no-backup     Skip backup prompt, disable backups (for CI/non-interactive)
  -h, --help      Show this help message

Environment:
  CLAUDE_CONFIG_DIR  Claude Code config dir to install into (default ~/.claude)
  CODEX_HOME         Codex home to install into (default ~/.codex)

What gets installed:
  ~/.agents/
    skills/       Coding and prompting standards (canonical shared skills hub)

  ~/.claude/
    skills/       Symlinks to ~/.agents/skills/ (or copies if --skip-skills-codex)
    output-styles/  Selectable output styles (compressed, ...)
    settings.json             Permission and hook configuration
    CLAUDE.md                 Global behavioral instructions
    statusline-command.sh     Status line script (needs jq)
    hooks/skill-guard.sh      Reminds Claude to load coding skills when it edits code (needs jq)

  ~/.codex/
    config.toml   Codex CLI configuration (--azure for Azure OpenAI)
    AGENTS.md     Global behavioral instructions

Skills and output styles are installed one entry at a time. Other files in
those directories are never touched. Each home keeps a .just-works-manifest
listing the entries it installed; entries that a later version no longer ships
are removed (after a backup, unless --no-backup). The manifest also records
--personal and --azure, and a later run without them uses them again.

An edited settings.json keeps your changes: values you left alone follow the
shipped file. An edited config.toml is left as it is, and the new version is
written next to it as config.toml.just-works-new. Files that are symlinks are
left as they are.
EOF
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case "$1" in
        --personal)    PERSONAL=true; shift ;;
        --azure)       AZURE=true; shift ;;
        --default)     DEFAULT_MODE=true; shift ;;
        --force-config) FORCE_CONFIG=true; shift ;;
        --dry-run)     DRY_RUN=true; shift ;;
        --claude-only) CLAUDE_ONLY=true; shift ;;
        --codex-only)  CODEX_ONLY=true; shift ;;
        --skip-config)     SKIP_CONFIG=true; shift ;;
        --skip-statusline) SKIP_STATUSLINE=true; shift ;;
        --skip-skills-claude) SKIP_SKILLS_CLAUDE=true; shift ;;
        --skip-skills-codex)  SKIP_SKILLS_CODEX=true; shift ;;
        --no-backup)   DO_BACKUP=false; shift ;;
        -h|--help)     usage; exit 0 ;;
        *) error "Unknown option: $1"; usage; exit 1 ;;
    esac
done

if $CLAUDE_ONLY && $CODEX_ONLY; then
    error "--claude-only and --codex-only are mutually exclusive"
    exit 1
fi

echo -e "${BOLD}just-works installer${NC}"
echo ""

# --- Interactive: backup prompt ---
if ! $DRY_RUN && $DO_BACKUP; then
    if [[ -t 0 ]]; then
        read -rp "Do you want to create backups? (Y/n) " answer
        case "${answer:-Y}" in
            [Yy]*) DO_BACKUP=true ;;
            [Nn]*) DO_BACKUP=false ;;
            *)     DO_BACKUP=true ;;
        esac
    else
        warn "Non-interactive mode detected — backups enabled by default"
    fi
    echo ""
fi

# Backup a file, directory or symlink to ~/just-works-backups/<datetime>/
backup_target() {
    local target="$1"
    [[ -e "$target" || -L "$target" ]] || return 0
    local rel_path="${target#"$HOME"/}"
    local backup_path="${BACKUP_DIR}/${rel_path}"
    if $DRY_RUN; then
        warn "Would back up: $target -> $backup_path"
    else
        mkdir -p "$(dirname "$backup_path")"
        cp -RP "$target" "$backup_path"
        warn "Backed up: $target -> $backup_path"
    fi
}

# Drop caches that must never be installed
clean_junk() {
    find "$1" \( -name __pycache__ -o -name .DS_Store \) -prune -exec rm -rf {} + 2>/dev/null || true
}

# Names of the entries directly inside a source directory
list_entries() {
    find "$1" -mindepth 1 -maxdepth 1 ! -name .DS_Store ! -name __pycache__ ! -name .gitkeep -exec basename {} \; | sort
}

# Install one entry (a file or a whole skill/agent directory) at its destination.
# Only the entry itself is replaced: a directory entry is replaced as a whole so
# files removed upstream do not linger, and nothing next to it is touched.
ENTRY_CHANGED=false
install_entry() {
    local src="$1" dest="$2"
    ENTRY_CHANGED=false
    if [[ -e "$dest" && ! -L "$dest" ]] && diff -rq -x __pycache__ -x .DS_Store "$src" "$dest" >/dev/null 2>&1; then
        return 0
    fi
    ENTRY_CHANGED=true
    if $DRY_RUN; then
        if [[ -e "$dest" || -L "$dest" ]]; then
            backup_target_if_enabled "$dest"
            warn "Would replace: $dest"
        fi
        return 0
    fi
    backup_target_if_enabled "$dest"
    mkdir -p "$(dirname "$dest")"
    # rm -rf on a symlink removes the link, not the directory it points to
    rm -rf "$dest"
    cp -R "$src" "$dest"
    [[ -d "$dest" ]] && clean_junk "$dest"
    return 0
}

# Resolve an existing or not-yet-created directory path without GNU realpath.
resolve_dir_path() {
    local p="$1" suffix="" parent
    while [[ ! -d "$p" ]]; do
        parent="$(dirname "$p")"
        [[ "$parent" == "$p" ]] && break
        suffix="/$(basename "$p")${suffix}"
        p="$parent"
    done
    if [[ -d "$p" ]]; then
        p="$(cd "$p" && pwd -P)"
    fi
    printf '%s\n' "${p%/}${suffix}"
}

# Compute a relative path from directory $1 to target path $2.
relative_path() {
    local from to common up="" rel
    from="$(resolve_dir_path "$1")"
    to="$(resolve_dir_path "$(dirname "$2")")/$(basename "$2")"
    common="$from"
    while [[ "$common" != "/" && "${to#"$common"/}" == "$to" ]]; do
        common="$(dirname "$common")"
        up="../${up}"
    done
    if [[ "$common" == "/" ]]; then
        rel="${to#/}"
    else
        rel="${to#"$common"/}"
    fi
    printf '%s\n' "${up}${rel}"
}

# Symlink one entry from target -> dest. Preserves an existing identical symlink
# without backing it up or recreating it; replaces copies or stale links cleanly.
link_entry() {
    local target="$1" dest="$2" destdir link_target
    destdir="$(dirname "$dest")"
    if [[ "$(resolve_dir_path "$destdir")" == "$(resolve_dir_path "$(dirname "$target")")" ]]; then
        return 0
    fi
    link_target="$(relative_path "$destdir" "$target")"
    if [[ -L "$dest" && "$(readlink "$dest")" == "$link_target" ]]; then
        return 0
    fi
    if $DRY_RUN; then
        if [[ -e "$dest" || -L "$dest" ]]; then
            backup_target_if_enabled "$dest"
            warn "Would replace with symlink: $dest -> $link_target"
        fi
        return 0
    fi
    backup_target_if_enabled "$dest"
    mkdir -p "$destdir"
    # rm -rf on a symlink removes the link, not the directory it points to
    rm -rf "$dest"
    ln -s "$link_target" "$dest"
    return 0
}

backup_target_if_enabled() {
    if $DO_BACKUP; then backup_target "$1"; fi
    return 0
}

install_file() {
    local src="$1" dest="$2" label="$3"
    if [[ ! -f "$src" ]]; then
        warn "Source not found, skipping: $src"
        return
    fi
    if [[ -L "$dest" ]]; then
        info "Linked, left as it is: $dest"
        return
    fi
    if [[ -f "$dest" ]] && cmp -s "$src" "$dest"; then
        info "Unchanged: $label"
        return
    fi
    if $DRY_RUN; then
        backup_target_if_enabled "$dest"
        info "Would copy: $src -> $dest"
    else
        backup_target_if_enabled "$dest"
        mkdir -p "$(dirname "$dest")"
        rm -f "$dest"
        cp "$src" "$dest"
        info "Installed: $label -> $dest"
    fi
}

# Three-way merge of a JSON settings file. $base is what the installer shipped
# last time, $mine is the user's file, $new is what it ships now. A value the
# user changed stays, a value the user left alone follows the shipped file, and
# lists merge as sets, so a rule the user removed stays removed.
# shellcheck disable=SC2016
MERGE_JQ='
def merge($b; $m; $n):
  if ($m|type) == "object" and ($n|type) == "object" then
    ($b | if type == "object" then . else {} end) as $b
    | reduce (($n + $m) | keys_unsorted[]) as $k ({};
        if   ($m|has($k)|not) then (if ($b|has($k)) then . else .[$k] = $n[$k] end)
        elif ($n|has($k)|not) then (if ($b|has($k)) and $b[$k] == $m[$k] then . else .[$k] = $m[$k] end)
        else .[$k] = merge($b[$k]; $m[$k]; $n[$k]) end)
  elif ($m|type) == "array" and ($n|type) == "array" then
    ($b | if type == "array" then . else [] end) as $b
    | ($m - ($b - $n)) as $kept | $kept + (($n - $b) - $kept)
  elif $m == $b then $n else $m end;
merge($base[0]; $mine[0]; $new[0])'

# merge_settings <base> <mine> <new>: print the merged JSON, or fail when the
# file is not JSON or jq is missing.
merge_settings() {
    local base="$1"
    [[ "$2" == *.json ]] || return 1
    command -v jq >/dev/null 2>&1 || return 1
    [[ -f "$base" ]] || base=/dev/null
    jq -n --slurpfile base "$base" --slurpfile mine "$2" --slurpfile new "$3" "$MERGE_JQ" 2>/dev/null
}

# install_config <src> <dest> <label>: install settings.json or config.toml
# without losing the user's edits. <home>/.just-works-base/ keeps the version
# shipped last, which tells an edited file from an untouched one.
BASE_DIR_NAME=".just-works-base"
install_config() {
    local src="$1" dest="$2" label="$3" base merged tmp
    base="$(dirname "$dest")/${BASE_DIR_NAME}/$(basename "$dest")"
    if [[ ! -f "$src" ]]; then
        warn "Source not found, skipping: $src"
        return
    fi
    if [[ -L "$dest" ]]; then
        info "Linked, left as it is: $dest"
        return
    fi
    if $FORCE_CONFIG || [[ ! -e "$dest" ]] || cmp -s "$src" "$dest" || { [[ -f "$base" ]] && cmp -s "$base" "$dest"; }; then
        install_file "$src" "$dest" "$label"
    elif merged="$(merge_settings "$base" "$dest" "$src")"; then
        tmp="$(mktemp)"
        printf '%s\n' "$merged" > "$tmp"
        if cmp -s "$tmp" "$dest"; then
            info "Unchanged: $label (your edited file has the shipped values)"
        elif $DRY_RUN; then
            backup_target_if_enabled "$dest"
            info "Would merge: $label into $dest (your changes are kept)"
        else
            backup_target_if_enabled "$dest"
            cat "$tmp" > "$dest"
            info "Merged: $label into $dest (your changes are kept)"
        fi
        rm -f "$tmp"
        if [[ ! -f "$base" ]]; then
            warn "No record of the $(basename "$dest") installed before, so entries that just-works no longer ships may remain. Run once with --force-config for a clean file."
        fi
    elif [[ -f "$base" ]] && cmp -s "$src" "$base"; then
        info "Unchanged: $label (kept your edited $dest)"
    elif $DRY_RUN; then
        warn "Would keep your edited $dest and write the new version to ${dest}.just-works-new"
    else
        cp "$src" "${dest}.just-works-new"
        warn "Kept your edited $dest. The new version is in ${dest}.just-works-new"
        warn "Compare them with: diff \"$dest\" \"${dest}.just-works-new\""
    fi
    if ! $DRY_RUN && ! { [[ -f "$base" ]] && cmp -s "$src" "$base"; }; then
        mkdir -p "$(dirname "$base")"
        cp "$src" "$base"
    fi
}

# --- Manifest: which entries just-works installed into a home directory ---
# Used to remove entries that a later version renamed or deleted, without ever
# touching files the user (or another tool) put in the same directories.

MANIFEST_NAME=".just-works-manifest"
CUR_HOME="" CUR_MANIFEST="" OLD_ENTRIES="" NEW_ENTRIES="" DONE_SCOPES="" OLD_MODE="" CUR_MODE=""

# Entries shipped by earlier versions, used when a home has no manifest yet
legacy_entries() {
    case "$1" in
        claude) printf '%s\n' skills/opus-5-prompting skills/fable-5-prompting skills/gpt-5-6-prompting skills/predictive-ux-evaluation skills/opus-5-6-prompting skills/fable-5-2-prompting skills/gpt-6-prompting skills/gemini-3-prompting CLAUDE-CHAT.md agents/diagrammer.md agents/ticket-creator.md commands/git-sync.md commands/project-docs.md ;;
        codex)  printf '%s\n' agents/diagrammer.toml agents/ticket-creator.toml prompts/git-sync.md prompts/project-docs.md ;;
        agents) printf '%s\n' skills/opus-5-prompting skills/fable-5-prompting skills/gpt-5-6-prompting skills/predictive-ux-evaluation skills/opus-5-6-prompting skills/fable-5-2-prompting skills/gpt-6-prompting skills/gemini-3-prompting ;;
    esac
}

# scope_of skills/foo -> skills ; scope_of CLAUDE-CHAT.md -> .
scope_of() {
    case "$1" in
        */*) echo "${1%%/*}" ;;
        *)   echo "." ;;
    esac
}

# manifest_begin <home-dir> <legacy-key>
manifest_begin() {
    CUR_HOME="$1" CUR_MANIFEST="$1/$MANIFEST_NAME" NEW_ENTRIES="" DONE_SCOPES="" OLD_MODE="" CUR_MODE=""
    local raw entry
    if [[ -f "$CUR_MANIFEST" ]]; then
        raw="$(grep -v '^[[:space:]]*#' "$CUR_MANIFEST" | grep -v '^[[:space:]]*$' || true)"
        OLD_MODE="$(sed -n 's/^# mode: //p' "$CUR_MANIFEST" | head -n 1)"
        CUR_MODE="$OLD_MODE"
    else
        raw="$(legacy_entries "$2")"
    fi
    OLD_ENTRIES=""
    while IFS= read -r entry; do
        [[ -n "$entry" ]] || continue
        if entry_is_safe "$entry"; then
            OLD_ENTRIES="${OLD_ENTRIES}${entry}"$'\n'
        else
            warn "Ignoring unsafe manifest entry: $entry"
        fi
    done <<< "$raw"
}

manifest_add() {
    NEW_ENTRIES="${NEW_ENTRIES}${1}"$'\n'
}

# resolve_mode [azure]: set USE_PERSONAL and USE_AZURE from this run's flags plus
# the mode the manifest recorded, so an update without flags keeps the mode.
# --default drops the recorded mode. Pass "azure" where --azure applies.
USE_PERSONAL=false USE_AZURE=false
resolve_mode() {
    local recorded=" $OLD_MODE "
    if $DEFAULT_MODE; then recorded=""; fi
    USE_PERSONAL=$PERSONAL USE_AZURE=false
    if [[ "${1:-}" == azure ]]; then USE_AZURE=$AZURE; fi
    if [[ "$recorded" == *" personal "* ]] && ! $USE_PERSONAL; then
        USE_PERSONAL=true
        info "Using --personal from the last install (pass --default to drop it)"
    fi
    if [[ "${1:-}" == azure && "$recorded" == *" azure "* ]] && ! $USE_AZURE; then
        USE_AZURE=true
        info "Using --azure from the last install (pass --default to drop it)"
    fi
    CUR_MODE=""
    if $USE_PERSONAL; then CUR_MODE="personal"; fi
    if $USE_AZURE; then CUR_MODE="${CUR_MODE:+$CUR_MODE }azure"; fi
    CUR_MODE="${CUR_MODE:-default}"
}

# A manifest line must stay inside the home directory
entry_is_safe() {
    case "$1" in
        ""|/*|.|..|../*|*/..|*/../*|*//*) return 1 ;;
    esac
    return 0
}

# prune_stale <scope> <shipped-names>: remove entries of this scope that an earlier
# install owned but the current version no longer ships.
prune_stale() {
    local scope="$1" shipped="$2" entry name target
    while IFS= read -r entry; do
        [[ -n "$entry" ]] || continue
        [[ "$(scope_of "$entry")" == "$scope" ]] || continue
        name="${entry#*/}"
        [[ "$scope" == "." ]] && name="$entry"
        if grep -qxF -- "$name" <<< "$shipped"; then continue; fi
        target="${CUR_HOME}/${entry}"
        [[ -e "$target" || -L "$target" ]] || continue
        if $DRY_RUN; then
            backup_target_if_enabled "$target"
            warn "Would prune (no longer shipped): $target"
        else
            backup_target_if_enabled "$target"
            rm -rf "$target"
            warn "Pruned (no longer shipped): $target"
        fi
    done <<< "$OLD_ENTRIES"
}

# sync_scope <scope> <src-dir> [label]: install every entry of src-dir into
# <home>/<scope>/ and prune entries this tool owned before but no longer ships.
# scope "." means files directly in the home directory.
sync_scope() {
    local scope="$1" src="$2" label="${3:-$1}" shipped name count=0 changed=0 destdir
    if [[ ! -d "$src" ]]; then
        warn "Source not found, skipping: $src"
        return
    fi
    shipped="$(list_entries "$src")"
    if [[ -z "$shipped" ]]; then
        error "No entries in $src; refusing to prune ${CUR_HOME}/${scope}"
        exit 1
    fi
    prune_stale "$scope" "$shipped"
    DONE_SCOPES="${DONE_SCOPES} ${scope} "
    destdir="${CUR_HOME}/${scope}"
    while IFS= read -r name; do
        [[ -n "$name" ]] || continue
        install_entry "${src}/${name}" "${destdir}/${name}"
        if $ENTRY_CHANGED; then changed=$((changed + 1)); fi
        manifest_add "${scope}/${name}"
        count=$((count + 1))
    done <<< "$shipped"
    if $DRY_RUN; then
        info "Would install: ${count} ${label} entries -> ${destdir}/ (${changed} would change)"
    else
        info "Installed: ${count} ${label} entries -> ${destdir}/ (${changed} changed)"
    fi
}

# sync_scope_links <scope> <src-dir> <target-dir> [label]: symlink every entry
# of src-dir from <target-dir>/<name> into <home>/<scope>/<name> and prune stale ones.
sync_scope_links() {
    local scope="$1" src="$2" target_dir="$3" label="${4:-$1}" shipped name count=0 destdir
    if [[ ! -d "$src" ]]; then
        warn "Source not found, skipping: $src"
        return
    fi
    shipped="$(list_entries "$src")"
    if [[ -z "$shipped" ]]; then
        error "No entries in $src; refusing to prune ${CUR_HOME}/${scope}"
        exit 1
    fi
    prune_stale "$scope" "$shipped"
    DONE_SCOPES="${DONE_SCOPES} ${scope} "
    destdir="${CUR_HOME}/${scope}"
    while IFS= read -r name; do
        [[ -n "$name" ]] || continue
        link_entry "${target_dir}/${name}" "${destdir}/${name}"
        manifest_add "${scope}/${name}"
        count=$((count + 1))
    done <<< "$shipped"
    if $DRY_RUN; then
        info "Would link: ${count} ${label} entries -> ${destdir}/ (via ${target_dir}/)"
    else
        info "Linked: ${count} ${label} entries -> ${destdir}/ (via ${target_dir}/)"
    fi
}

# retire_scope <scope>: remove every entry of a scope that just-works no longer ships at all
retire_scope() {
    prune_stale "$1" ""
    DONE_SCOPES="${DONE_SCOPES} $1 "
}

# Write the manifest: entries installed now, plus old entries of scopes this run skipped
manifest_end() {
    local entry scope all tmp
    all="$NEW_ENTRIES"
    while IFS= read -r entry; do
        [[ -n "$entry" ]] || continue
        scope="$(scope_of "$entry")"
        case "$DONE_SCOPES" in
            *" ${scope} "*) ;;
            *) all="${all}${entry}"$'\n' ;;
        esac
    done <<< "$OLD_ENTRIES"
    if $DRY_RUN; then
        info "Would write manifest: $CUR_MANIFEST"
        return
    fi
    mkdir -p "$CUR_HOME"
    tmp="$(mktemp)"
    {
        echo "# Entries installed by just-works, relative to this directory. Do not add your own files."
        if [[ -n "$CUR_MODE" ]]; then echo "# mode: $CUR_MODE"; fi
        printf '%s' "$all" | grep -v '^$' | sort -u || true
    } > "$tmp"
    mv "$tmp" "$CUR_MANIFEST"
}

# Shared skills = Claude skills plus Codex-only overlays from .codex/skills
# (agents/openai.yaml is ignored by Claude Code and Antigravity).
STAGE_DIR=""
trap 'if [[ -n "$STAGE_DIR" ]]; then rm -rf "$STAGE_DIR"; fi' EXIT
stage_skills() {
    STAGE_DIR="$(mktemp -d)"
    [[ -d "${SCRIPT_DIR}/.claude/skills" ]] && cp -R "${SCRIPT_DIR}/.claude/skills/." "$STAGE_DIR/"
    [[ -d "${SCRIPT_DIR}/.codex/skills" ]] && cp -R "${SCRIPT_DIR}/.codex/skills/." "$STAGE_DIR/"
    clean_junk "$STAGE_DIR"
}

# Point legacy rtk-rewrite.sh hook commands at "rtk hook claude" (rtk >= 0.37 deletes the script)
migrate_rtk_hook() {
    local file="$1" tmp
    [[ -f "$file" ]] || return 0
    tmp="$(mktemp)"
    if ! sed -E 's/("command"[[:space:]]*:[[:space:]]*)"([^"\\]|\\.)*rtk-rewrite\.sh([^"\\]|\\.)*"/\1"rtk hook claude"/g' "$file" > "$tmp"; then
        warn "Could not migrate legacy rtk hook in $file — set its command to \"rtk hook claude\" manually"
    elif ! cmp -s "$file" "$tmp"; then
        if $DO_BACKUP; then
            backup_target "$file"
        fi
        if $DRY_RUN; then
            info "Would migrate: legacy rtk hook -> rtk hook claude in $file"
        elif cat "$tmp" > "$file"; then
            info "Migrated: legacy rtk hook -> rtk hook claude in $file"
        else
            warn "Could not migrate legacy rtk hook in $file — set its command to \"rtk hook claude\" manually"
        fi
    fi
    rm -f "$tmp"
}

WANT_CLAUDE_SKILLS=false
! $CODEX_ONLY && ! $SKIP_SKILLS_CLAUDE && WANT_CLAUDE_SKILLS=true
WANT_CODEX_SKILLS=false
! $CLAUDE_ONLY && ! $SKIP_SKILLS_CODEX && WANT_CODEX_SKILLS=true

# Install skills once into ~/.agents/skills/ and symlink them into ~/.claude/skills/,
# unless the user explicitly passed --skip-skills-codex (avoiding ~/.agents/skills/).
USE_AGENTS_HUB=false
if $WANT_CODEX_SKILLS || ( $WANT_CLAUDE_SKILLS && ! $SKIP_SKILLS_CODEX ); then
    USE_AGENTS_HUB=true
fi

# --- Shared skills (~/.agents/skills/) ---
if $USE_AGENTS_HUB; then
    echo -e "${BOLD}Skills${NC}"
    stage_skills
    manifest_begin "$AGENTS_HOME" agents
    sync_scope "skills" "$STAGE_DIR" "skill"
    manifest_end
    echo ""
fi

# --- Claude Code ---
if ! $CODEX_ONLY; then
    echo -e "${BOLD}Claude Code${NC}"
    manifest_begin "$CLAUDE_HOME" claude
    # just-works shipped writer agents until 1.2.0
    retire_scope "agents"
    if ! $SKIP_SKILLS_CLAUDE; then
        if $USE_AGENTS_HUB; then
            sync_scope_links "skills" "$STAGE_DIR" "${AGENTS_HOME}/skills" "skill"
        else
            sync_scope "skills" "${SCRIPT_DIR}/.claude/skills" "skill"
        fi
    else
        info "Skipping Claude skills (--skip-skills-claude)"
    fi
    retire_scope "commands"
    sync_scope "output-styles" "${SCRIPT_DIR}/.claude/output-styles" "output style"

    if ! $SKIP_CONFIG; then
        resolve_mode
        if $USE_PERSONAL; then
            install_config "${SCRIPT_DIR}/.claude/settings.json" "${CLAUDE_HOME}/settings.json" "settings.json (personal)"
        else
            install_config "${SCRIPT_DIR}/.claude/settings.json.default" "${CLAUDE_HOME}/settings.json" "settings.json (default)"
        fi
    else
        info "Skipping settings.json (--skip-config)"
        migrate_rtk_hook "${CLAUDE_HOME}/settings.json"
    fi

    install_file "${SCRIPT_DIR}/instructions/claude-global.md" "${CLAUDE_HOME}/CLAUDE.md" "CLAUDE.md"
    install_file "${SCRIPT_DIR}/.claude/hooks/skill-guard.sh" "${CLAUDE_HOME}/hooks/skill-guard.sh" "hooks/skill-guard.sh"
    # Scope "." holds the chat prompt file that earlier versions installed in the home dir
    retire_scope "."
    if ! $SKIP_STATUSLINE; then
        install_file "${SCRIPT_DIR}/.claude/statusline-command.sh" "${CLAUDE_HOME}/statusline-command.sh" "statusline-command.sh"
    else
        info "Skipping statusline-command.sh (--skip-statusline)"
    fi
    manifest_end
    echo ""
fi

# --- Codex ---
if ! $CLAUDE_ONLY; then
    echo -e "${BOLD}Codex${NC}"
    manifest_begin "$CODEX_HOME" codex
    # just-works shipped writer agents until 1.2.0
    retire_scope "agents"
    retire_scope "prompts"

    if $SKIP_SKILLS_CODEX; then
        info "Skipping Codex skills (--skip-skills-codex)"
    fi

    if ! $SKIP_CONFIG; then
        resolve_mode azure
        if $USE_AZURE; then
            if $USE_PERSONAL; then
                install_config "${SCRIPT_DIR}/.codex/config/azure/config.toml" "${CODEX_HOME}/config.toml" "config.toml (azure, personal)"
            else
                install_config "${SCRIPT_DIR}/.codex/config/azure/config.toml.default" "${CODEX_HOME}/config.toml" "config.toml (azure, default)"
            fi
        else
            if $USE_PERSONAL; then
                install_config "${SCRIPT_DIR}/.codex/config.toml" "${CODEX_HOME}/config.toml" "config.toml (personal)"
            else
                install_config "${SCRIPT_DIR}/.codex/config.toml.default" "${CODEX_HOME}/config.toml" "config.toml (default)"
            fi
        fi
    else
        info "Skipping config.toml (--skip-config)"
    fi

    install_file "${SCRIPT_DIR}/instructions/codex-global.md" "${CODEX_HOME}/AGENTS.md" "AGENTS.md"
    manifest_end
    echo ""
fi

# --- Summary ---
if $DRY_RUN; then
    echo -e "${YELLOW}Dry run complete — no files were modified.${NC}"
else
    echo -e "${GREEN}Done.${NC}"
    if $DO_BACKUP; then
        echo "  Backups:     ${BACKUP_DIR}/"
    fi
    if $USE_AGENTS_HUB; then
        echo "  Skills:      ${AGENTS_HOME}/skills/"
    fi
    if ! $CODEX_ONLY; then
        echo "  Claude Code: ${CLAUDE_HOME}/"
    fi
    if ! $CLAUDE_ONLY; then
        echo "  Codex:       ${CODEX_HOME}/"
    fi
fi
