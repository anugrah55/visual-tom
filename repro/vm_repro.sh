#!/usr/bin/env bash
# Stage 3 re-run on one GPU (Lor A100-80GB VM), fully self-hosted with vLLM.
# For each model: the paper's 500 probes under the paper's conditions, then the balanced set (true-belief and
# mirrored probes) under A and Bp. Every run is resumable: partial results go to the Hub every 5 minutes and a rerun
# continues from them, because Lor VMs sometimes drop mid-run.
#   MODELS="ministral qwen72 qwen3b" bash repro/vm_repro.sh
# Needs /root/hf.env (export HF_TOKEN=...) and /root/visual-tom.tgz (this repository).
set -eo pipefail
. /root/hf.env
ART_REPO=${ART_REPO:-anugrah55/visual-tom-repro}; PAPER_COMMIT=68d6fb9; DATA_REV=${DATA_REV:-main}
MODELS=${MODELS:-"ministral qwen72 qwen3b"}; CONC=${CONC:-48}
W=/root/work; mkdir -p $W; cd $W
log(){ echo "[repro $(date -u +%H:%M:%S)] $*"; }
export PYTHONUNBUFFERED=1 PAPER_CODE=$W/perception-not-reasoning

if [ ! -f $W/.setup_done ]; then
  log "setup: system deps, venv with vLLM"
  apt-get update -qq && apt-get install -y -qq git unzip curl >/dev/null
  pip install -q --break-system-packages uv 2>/dev/null || pip install -q uv
  uv venv -q --clear -p 3.12 /root/venv
  uv pip install -q -p /root/venv/bin/python vllm==0.34.0 torch==2.14.0 transformers==5.22.2 "huggingface_hub>=1.0" requests pillow numpy imageio  # as run; full list: repro/env/requirements-vllm.lock.txt
  /root/venv/bin/python -c "import vllm,torch,transformers;print('[repro] vllm',vllm.__version__,'torch',torch.__version__,'tf',transformers.__version__)"
  /root/venv/bin/pip freeze > $W/pip-freeze.txt 2>/dev/null || uv pip freeze -p /root/venv/bin/python > $W/pip-freeze.txt
  log "paper code @ $PAPER_COMMIT and data"
  rm -rf perception-not-reasoning && git clone -q https://github.com/KurbanIntelligenceLab/perception-not-reasoning.git
  (cd perception-not-reasoning && git checkout -q $PAPER_COMMIT)
  mkdir -p data/paper && /root/venv/bin/hf download bmrayan/perception-not-reasoning probes.json images.zip \
    --repo-type dataset --revision $DATA_REV --local-dir data/paper >/dev/null
  (cd data/paper && unzip -q -o images.zip)
  rm -rf visual-tom && mkdir visual-tom && tar -xzf /root/visual-tom.tgz -C visual-tom
  (cd visual-tom && /root/venv/bin/python scripts/build_balanced.py --out $W/data/balanced)
  touch $W/.setup_done
fi
VT=$W/visual-tom; PY=/root/venv/bin/python; HF=/root/venv/bin/hf

serve(){  # $1 name: start vLLM for that model on :8001 and wait until it answers
  case $1 in
    ministral) $HF download mistralai/Ministral-3-8B-Instruct-2512 consolidated.safetensors params.json tekken.json >/dev/null
      ARGS="mistralai/Ministral-3-8B-Instruct-2512 --tokenizer-mode mistral --config-format mistral --load-format mistral";;
    qwen72) $HF download Qwen/Qwen2.5-VL-72B-Instruct-AWQ >/dev/null; ARGS="Qwen/Qwen2.5-VL-72B-Instruct-AWQ";;
    qwen3b) $HF download Qwen/Qwen2.5-VL-3B-Instruct >/dev/null; ARGS="Qwen/Qwen2.5-VL-3B-Instruct";;
    *) echo "unknown model $1"; exit 2;;
  esac
  nohup $PY -m vllm.entrypoints.openai.api_server --model $ARGS --served-model-name $1 --host 127.0.0.1 --port 8001 \
    --max-model-len 8192 --gpu-memory-utilization 0.92 --limit-mm-per-prompt '{"image": 1}' --max-num-seqs 64 \
    > $W/vllm-$1.log 2>&1 &
  echo $! > $W/vllm.pid
  for i in $(seq 1 120); do curl -s localhost:8001/v1/models >/dev/null && return 0; sleep 10
    kill -0 $(cat $W/vllm.pid) 2>/dev/null || { tail -30 $W/vllm-$1.log; return 3; }; done
  return 4
}
stop_server(){ [ -f $W/vllm.pid ] && kill $(cat $W/vllm.pid) 2>/dev/null; sleep 15; rm -f $W/vllm.pid; }

for M in $MODELS; do
  OUT=$W/runs/$M; mkdir -p $OUT
  if $HF download $ART_REPO runs/$M/DONE --repo-type dataset --local-dir $W/hubcheck >/dev/null 2>&1; then
    log "skip $M (complete on the Hub)"; continue; fi
  for f in original.jsonl balanced.jsonl; do   # resume from partial results on the Hub
    if [ ! -s $OUT/$f ] && $HF download $ART_REPO runs/$M/$f --repo-type dataset --local-dir $W/hubcheck >/dev/null 2>&1; then
      cp $W/hubcheck/runs/$M/$f $OUT/$f; log "resuming $M/$f from $(wc -l < $OUT/$f) lines"; fi
  done
  log "model $M: serving"
  serve $M || { log "vLLM failed for $M"; stop_server; continue; }
  ( while sleep 300; do $HF upload $ART_REPO $OUT runs/$M --repo-type dataset --commit-message "partial $M" >/dev/null 2>&1; done ) &
  UPLOADER=$!
  if [ $M = qwen3b ]; then ORIG="A B_percept"; else ORIG="A B_percept D_mismatch D_noise D_shuffled"; fi
  set +e
  log "$M smoke test (5 probes, A)"
  $PY $VT/scripts/run_eval.py --probes $W/data/paper/probes.json --data-dir $W/data/paper --model $M \
    --conditions A --limit 5 --out $OUT/smoke.jsonl --concurrency 5 2>&1 | tail -2
  head -c 600 $OUT/smoke.jsonl; echo
  log "$M original probes: $ORIG"
  $PY $VT/scripts/run_eval.py --probes $W/data/paper/probes.json --data-dir $W/data/paper --model $M \
    --conditions $ORIG --out $OUT/original.jsonl --concurrency $CONC >> $OUT/stdout.log 2>&1
  RC1=$?
  log "$M balanced probes: A B_percept"
  $PY $VT/scripts/run_eval.py --probes $W/data/balanced/probes.json --data-dir $W/data/balanced --model $M \
    --conditions A B_percept --out $OUT/balanced.jsonl --concurrency $CONC >> $OUT/stdout.log 2>&1
  RC2=$?
  set -e
  kill $UPLOADER 2>/dev/null || true
  cp $W/vllm-$M.log $OUT/vllm.log; cp $W/pip-freeze.txt $OUT/; cp $VT/repro/vm_repro.sh $OUT/
  grep -rlE 'hf_[A-Za-z0-9]{20,}' $OUT && { log "token found in $OUT; not uploading"; exit 9; } || true
  echo "rc_original=$RC1 rc_balanced=$RC2" > $OUT/rc.txt
  [ $RC1 = 0 ] && [ $RC2 = 0 ] && cp $OUT/rc.txt $OUT/DONE
  $HF upload $ART_REPO $OUT runs/$M --repo-type dataset --commit-message "run $M (rc $RC1/$RC2)" >/dev/null
  log "uploaded $M rc=$RC1/$RC2"
  stop_server
done
log "ALL_RUNS_DONE"; touch /root/DONE
