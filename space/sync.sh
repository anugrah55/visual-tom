#!/usr/bin/env bash
# Assemble the Space in a staging folder (code, results, figures, logs) and upload it.  bash space/sync.sh [--dry]
set -eo pipefail
cd "$(dirname "$0")/.."; ROOT=$PWD; S=${STAGE:-$ROOT/.space-stage}; SPACE=${SPACE:-anugrah55/visual-tom}
rm -rf "$S"; mkdir -p "$S/logs"
cp space/index.html space/README.md LICENSE REPRO.md run_all.sh results.json "$S/"
cp -r scripts repro train results "$S/"; mkdir -p "$S/docs" && cp -r docs/assets "$S/docs/"
rsync -a --exclude .venv --exclude __pycache__ --exclude .pytest_cache env/ "$S/env/"
# logs: every run (model calls, server logs, training and eval logs); weights and tokenizer files stay in the model repo
rsync -a --exclude "*.safetensors" --exclude "tokenizer*" --exclude "completions/" --exclude "*.bin" runs "$S/logs/"
rsync -a evals "$S/logs/"
find "$S" -name "__pycache__" -prune -exec rm -rf {} +
# refuse to upload tokens, home paths or the local login name
if grep -rlE "hf_[A-Za-z0-9]{20,}|/Users/|$(id -un)" "$S" 2>/dev/null; then echo "private string found; not uploading"; exit 9; fi
du -sh "$S"
[ "$1" = "--dry" ] && exit 0
hf upload "$SPACE" "$S" . --repo-type space --commit-message "sync from GitHub $(git rev-parse --short HEAD)"
