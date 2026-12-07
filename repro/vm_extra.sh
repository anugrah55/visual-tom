#!/usr/bin/env bash
# Extra pass after vm_repro.sh: text-only narration (C) and the full scaffold (B_full) on the balanced set, to test
# whether models fail true-belief probes even when perception is not involved. Reuses vm_repro.sh's setup.
#   MODELS="ministral qwen72 qwen3b" bash repro/vm_extra.sh
set -eo pipefail
. /root/hf.env
ART_REPO=${ART_REPO:-anugrah55/visual-tom-repro}; MODELS=${MODELS:-"ministral qwen72 qwen3b"}; CONC=${CONC:-48}
W=/root/work; VT=$W/visual-tom; PY=/root/venv/bin/python; HF=/root/venv/bin/hf
export PYTHONUNBUFFERED=1 PAPER_CODE=$W/perception-not-reasoning
log(){ echo "[extra $(date -u +%H:%M:%S)] $*"; }
eval "$(sed -n '/^serve(){/,/^}/p;/^stop_server(){/p' /root/vm_repro.sh)"   # the same serve()/stop_server() as the main run
for M in $MODELS; do
  OUT=$W/runs/$M; mkdir -p $OUT
  log "$M: serving"; serve $M || { log "vLLM failed for $M"; stop_server; continue; }
  set +e
  $PY $VT/scripts/run_eval.py --probes $W/data/balanced/probes.json --data-dir $W/data/balanced --model $M \
    --conditions C B_full --out $OUT/balanced_text.jsonl --concurrency $CONC >> $OUT/stdout_extra.log 2>&1
  RC=$?; set -e
  grep -rlE 'hf_[A-Za-z0-9]{20,}' $OUT && { log "token in $OUT"; exit 9; } || true
  $HF upload $ART_REPO $OUT/balanced_text.jsonl runs/$M/balanced_text.jsonl --repo-type dataset --commit-message "extra $M rc=$RC" >/dev/null
  $HF upload $ART_REPO $OUT/stdout_extra.log runs/$M/stdout_extra.log --repo-type dataset >/dev/null
  log "uploaded $M rc=$RC"; stop_server
done
log "ALL_EXTRA_DONE"
