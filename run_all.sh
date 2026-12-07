#!/usr/bin/env bash
# End to end: reproduction of arXiv 2611.10694 (Table 6), balanced controls, and GRPO on VisualToM-Gym.
#
#   bash run_all.sh reanalysis   # CPU, ~1 min: Table 6 from the authors' saved responses (3 graders, clustered CIs)
#   bash run_all.sh gpu          # one 80 GB GPU (A100/H100), ~1.5 h: self-hosted re-run + text-only pass + GRPO + eval
#   bash run_all.sh summarize    # CPU: tables from the run logs (downloads them from the Hub if missing)
#   bash run_all.sh all          # everything above, in order
#
# gpu needs HF_TOKEN in the environment (written to /root/hf.env, the path the GPU scripts read; never printed) and
# HF repos you can write to: ART_REPO (run logs, default anugrah55/visual-tom-repro) and MODEL_REPO (the adapter).
# Exact versions: env/uv.lock (environment), repro/env/*.txt (pip freeze of the vLLM and TRL venvs used).
set -eo pipefail
cd "$(dirname "$0")"; ROOT=$PWD
STEP=${1:-all}
PAPER=$ROOT/../perception-not-reasoning; DATA=$ROOT/../hf-perception-not-reasoning
log(){ echo "[run_all $(date -u +%H:%M:%S)] $*"; }

setup_cpu(){
  command -v uv >/dev/null || pip install uv
  [ -x .venv-cpu/bin/python ] || { uv venv -q -p 3.12 .venv-cpu && uv pip install -q -p .venv-cpu/bin/python numpy pillow requests "huggingface_hub>=1.0"; }
  HFCLI=$ROOT/.venv-cpu/bin/hf
  [ -d "$PAPER" ] || { git clone -q https://github.com/KurbanIntelligenceLab/perception-not-reasoning.git "$PAPER"; (cd "$PAPER" && git checkout -q 68d6fb9); }
  [ -f "$DATA/probes.json" ] || $HFCLI download bmrayan/perception-not-reasoning probes.json images.zip --repo-type dataset --local-dir "$DATA" >/dev/null
  [ -d "$DATA/results/reference" ] || $HFCLI download bmrayan/perception-not-reasoning --repo-type dataset --include "results/*" --local-dir "$DATA" >/dev/null
  [ -d "$DATA/images" ] || (cd "$DATA" && unzip -q -o images.zip)
  (cd "$PAPER" && PERCEPTION_DATA_DIR=$DATA $ROOT/.venv-cpu/bin/python analysis/unpack_results.py >/dev/null)
}

reanalysis(){
  setup_cpu
  for g in paper final final_excl_trunc; do
    PERCEPTION_DATA_DIR=$DATA PAPER_CODE=$PAPER .venv-cpu/bin/python scripts/reanalyze_saved.py --grader $g --out results/reanalysis-$g >/dev/null
  done
  PERCEPTION_DATA_DIR=$DATA PAPER_CODE=$PAPER .venv-cpu/bin/python scripts/reanalyze_saved.py --grader paper \
    --models gpt-4o-2024-11-20 qwen-2.5-vl-72b-instruct gpt-4.1-mini ministral-8b-2512 --out results/reanalysis-4-untruncated-models >/dev/null
  log "re-analysis tables in results/reanalysis-*/"
}

gpu(){  # runs on the GPU machine itself (paths under /root, as on the Lor VM used here)
  : "${HF_TOKEN:?set HF_TOKEN}"
  umask 077; printf 'export HF_TOKEN=%s\n' "$HF_TOKEN" > /root/hf.env
  git archive --format=tar.gz -o /root/visual-tom.tgz HEAD 2>/dev/null || tar -czf /root/visual-tom.tgz --exclude .venv --exclude runs --exclude data .
  cp repro/vm_repro.sh /root/vm_repro.sh
  log "self-hosted re-run (Ministral-3-8B, Qwen2.5-VL-72B-AWQ, Qwen2.5-VL-3B)"; bash repro/vm_repro.sh
  log "text-only and full-scaffold pass on the balanced set"; bash repro/vm_extra.sh
  log "GRPO on VisualToM-Gym + evaluation"; STEPS=${STEPS:-300} bash train/vm_train.sh
}

summarize(){
  setup_cpu
  [ -d runs/qwen72 ] || $ROOT/.venv-cpu/bin/hf download ${ART_REPO:-anugrah55/visual-tom-repro} --repo-type dataset --include "runs/*" --include "evals/*" --local-dir . >/dev/null
  [ -f data/balanced/probes.json ] || .venv-cpu/bin/python scripts/build_balanced.py --out data/balanced
  [ -f data/eval600/probes.json ] || .venv-cpu/bin/python scripts/build_split.py --split eval --n 600 --out data/eval600
  .venv-cpu/bin/python scripts/summarize_rerun.py --paper-probes $DATA/probes.json --out results/rerun >/dev/null
  PYTHONPATH=scripts .venv-cpu/bin/python scripts/summarize_grpo.py --paper-probes $DATA/probes.json --out results/grpo >/dev/null
  log "tables in results/rerun/ and results/grpo/"
}

case $STEP in
  reanalysis) reanalysis;; gpu) gpu;; summarize) summarize;;
  all) reanalysis; gpu; summarize;;
  *) echo "usage: bash run_all.sh [reanalysis|gpu|summarize|all]"; exit 2;;
esac
