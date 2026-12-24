#!/usr/bin/env bash
# Exercise real rcwt against a disposable local bare remote; no external Git.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SB="$(mktemp -d)"
trap 'rm -rf "$SB"' EXIT
git init -q -b main "$SB/anchor"
git -C "$SB/anchor" -c user.name=Test -c user.email=test@example.invalid commit --allow-empty -qm seed
git clone -q --bare "$SB/anchor" "$SB/remote.git"
git -C "$SB/anchor" remote add origin "$SB/remote.git"
export RCWT_PRIMARY="$SB/anchor"
export RAVENCLAUDE_WORKTREE_ROOT="$SB/trees"
mkdir "$SB/bin"
printf '#!/bin/sh\nexit 0\n' > "$SB/bin/code"
chmod +x "$SB/bin/code"
export PATH="$SB/bin:$PATH"
rcwt() { bash "$ROOT/bin/rcwt" "$@"; }

n=0
passed() { n=$((n + 1)); printf 'ok %d - %s\n' "$n" "$1"; }
reject() {
  local output="$SB/out"
  if rcwt "$@" >"$output" 2>&1; then
    printf 'Unexpected success: %s\n' "$*" >&2
    exit 1
  else
    test "$?" -eq 2
  fi
}

for bad in Auth-Fix 'fix auth' fix_auth fix.auth fix--auth -leading trailing- 'feature/checkout' x 123456789012345678901234567890123456789012; do
  reject new "$bad" main
  grep -q 'lowercase hyphenated' "$SB/out"
done
test ! -e "$SB/trees"
test "$(git -C "$SB/anchor" worktree list --porcelain | grep -c '^worktree ')" -eq 1
passed 'invalid slugs fail before creating any directory or worktree'

slug=issue-123-fix-auth-refresh
rcwt new "$slug" main >"$SB/out"
test "$(git -C "$SB/trees/$slug" branch --show-current)" = "forge/$slug"
test "$(git -C "$SB/anchor" branch --show-current)" = main
grep -Fq "branch forge/$slug off origin/main" "$SB/out"
passed 'issue slug matches branch and folder and is reported with base'

reject new "$slug" main
grep -q 'already exists' "$SB/out"
passed 'an existing lane is not silently reused'

git -C "$SB/anchor" branch forge/document-retries
reject new document-retries main
test ! -e "$SB/trees/document-retries"
passed 'a branch-only collision stops before creating the worktree'

mkdir "$SB/trees/report-billing"
printf 'keep\n' > "$SB/trees/report-billing/note"
reject new report-billing main
test "$(cat "$SB/trees/report-billing/note")" = keep
passed 'a directory-only collision leaves existing files alone'

git -C "$SB/anchor" worktree add -qb forge/Legacy_Task "$SB/trees/Legacy_Task" main
rcwt ls >"$SB/out"
grep -Fq "[forge/Legacy_Task]" "$SB/out"
rcwt rm Legacy_Task >"$SB/out"
test ! -e "$SB/trees/Legacy_Task"
passed 'list and remove still accept an existing legacy task name'
