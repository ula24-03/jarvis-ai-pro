#!/usr/bin/env bash
# Run only from the existing public repository, never force-push.
set -euo pipefail
cd "$(dirname "$0")/.."
archive="${1:-$HOME/storage/downloads/JARVIS-AI-PRO-v4.0-GitHub.zip}"
[[ -f "$archive" ]] || { echo 'Release ZIP not found'; exit 1; }
[[ "$(git branch --show-current)" == main ]] || { echo 'Switch to main first'; exit 1; }
owner=$(gh api user --jq .login)
repo="$owner/jarvis-ai-pro"
origin=$(git remote get-url origin)
case "$origin" in "https://github.com/$repo"|"https://github.com/$repo.git"|"git@github.com:$repo.git") ;; *) echo 'Unexpected remote; stopped'; exit 1;; esac
[[ -z "$(git diff --cached --name-only)" ]] || { echo 'Review pre-existing staged changes first'; exit 1; }
bash scripts/check.sh
git add -- jarvis/server.py jarvis/features.py jarvis/static/index.html jarvis/static/style.css jarvis/static/app.js tests/test_features.py scripts/publish.sh README.md CHANGELOG.md docs/README.uz.md docs/architecture.md SECURITY.md
# Never stage model weights, history, environment files or logs.
git diff --cached --stat
if ! git diff --cached --quiet; then git commit -m 'Release JARVIS AI PRO v4.0.0'; fi
git push origin main
if git rev-parse -q --verify refs/tags/v4.0.0 >/dev/null; then
  [[ "$(git rev-list -n 1 v4.0.0)" == "$(git rev-parse HEAD)" ]] || { echo 'Existing version tag points elsewhere; stopped'; exit 1; }
else git tag -a v4.0.0 -m 'JARVIS AI PRO v4.0.0'; fi
git push origin v4.0.0
if gh release view v4.0.0 --repo "$repo" >/dev/null 2>&1; then
  gh release upload v4.0.0 "$archive" --repo "$repo"
else
  gh release create v4.0.0 "$archive" --repo "$repo" --verify-tag --title 'JARVIS AI PRO v4.0.0 — Hybrid Workspace' --generate-notes
fi
 gh run list --repo "$repo" --limit 5
printf '\nRepository: https://github.com/%s\n' "$repo"
