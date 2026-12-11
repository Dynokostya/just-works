---
description: Sync the root repo and all submodules to their default branch and pull latest
allowed-tools: Bash(git:*)
---

# Git Sync

Switch the root repository and each submodule to its default branch and pull. Process the root first, then submodules in the order `git submodule status` lists them. If the current directory is not inside a git repository, tell the user and stop.

Detect each default branch from `origin/HEAD`. If that ref is missing, ask the remote, then fall back to a local `main` or `master`, preferring `main`. If none of these gives a branch, report the error for that repository and skip it.

A repository with uncommitted changes is skipped and reported: do not stash, reset, or discard anything, because the changes are the user's. Do not modify submodule references in the parent repo; each repository syncs independently. Stop work on a repository at its first failing command and report the error.

Finish with one line per repository: its path, the branch, the commits pulled or the reason it was skipped, and what the user needs to resolve.
