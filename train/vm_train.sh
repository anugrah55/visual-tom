#!/usr/bin/env bash
# GRPO on VisualToM-Gym + evaluation of base vs trained, on one GPU (Lor A100-80GB VM).
#   1. train:  TRL GRPO with LoRA on Qwen2.5-VL-3B-Instruct; checkpoints pushed to $MODEL_REPO (every 50 steps)
#   2. eval:   vLLM serves the base model with the trained adapter; run_eval.py on
#              - eval600:  600 fresh VisualToM-Gym eval episodes (held-out seeds; 2 held-out templates), condition A
#              - the paper's 500 probes (A, Bp) and the balanced set (A, Bp)
#              the base model is evaluated on eval600 too (paper + balanced base runs come from repro/vm_repro.sh)
# Logs go to $ART_REPO under runs/grpo-*/ while training (every 5 min).
# Needs /root/hf.env, /root/visual-tom.tgz; the repro setup (/root/venv with vLLM, /root/work/data) already done.
set -eo pipefail
. /root/hf.env
ART_REPO=${ART_REPO:-anugrah55/visual-tom-repro}; MODEL_REPO=${MODEL_REPO:-anugrah55/visualtom-qwen2.5-vl-3b-grpo}
BASE=${BASE:-Qwen/Qwen2.5-VL-3B-Instruct}; STEPS=${STEPS:-300}; RUN_ID=${RUN_ID:-grpo-3b-s$STEPS}
W=/root/work; T=/root/train; mkdir -p $T; cd $T
log(){ echo "[train $(date -u +%H:%M:%S)] $*"; }
export PYTHONUNBUFFERED=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
HF=/root/venv/bin/hf; OUT=$T/out/$RUN_ID; mkdir -p $OUT

rm -rf $T/code && mkdir -p $T/code && tar -xzf /root/visual-tom.tgz -C $T/code
if [ ! -f $T/.setup_done ]; then
  log "setup: TRL venv"
  uv venv -q --clear -p 3.12 /root/tvenv
  uv pip install -q -p /root/tvenv/bin/python trl==1.19.0 vllm==0.34.0 torch==2.14.0 transformers==5.22.2 peft==0.22.0 datasets pillow numpy requests "huggingface_hub>=1.0" accelerate
  uv pip freeze -p /root/tvenv/bin/python > $T/pip-freeze-train.txt
  /root/tvenv/bin/python -c "import trl,vllm,torch,transformers,peft;print('[train] trl',trl.__version__,'vllm',vllm.__version__,'torch',torch.__version__,'tf',transformers.__version__,'peft',peft.__version__)"
  touch $T/.setup_done
fi
cp $T/pip-freeze-train.txt $OUT/ 2>/dev/null || true

if ! $HF download $ART_REPO runs/$RUN_ID/TRAIN_DONE --repo-type dataset --local-dir $T/hubcheck >/dev/null 2>&1; then
  ( while sleep 300; do $HF upload $ART_REPO $OUT runs/$RUN_ID --repo-type dataset --exclude "checkpoint-*/*" \
      --commit-message "partial $RUN_ID" >/dev/null 2>&1; done ) & UPLOADER=$!
  log "GRPO $BASE for $STEPS steps -> $MODEL_REPO"
  set +e
  (cd $T/code && /root/tvenv/bin/python train/grpo_visualtom.py --model $BASE --max-steps $STEPS \
     --output-dir $OUT --push-to $MODEL_REPO ${TRAIN_ARGS:-}) > $OUT/train.log 2>&1
  RC=$?; set -e; kill $UPLOADER 2>/dev/null || true
  log "train rc=$RC"; tail -5 $OUT/train.log
  rm -rf $OUT/checkpoint-*
  echo "rc=$RC" > $OUT/train_rc.txt; [ $RC = 0 ] && cp $OUT/train_rc.txt $OUT/TRAIN_DONE
  grep -rlE 'hf_[A-Za-z0-9]{20,}' $OUT && { log "token in $OUT; not uploading"; exit 9; } || true
  $HF upload $ART_REPO $OUT runs/$RUN_ID --repo-type dataset --exclude "*.safetensors" --commit-message "train $RUN_ID rc=$RC" >/dev/null
  [ $RC = 0 ] || exit $RC
fi

log "eval: build eval600"
(cd $T/code && PAPER_CODE= /root/venv/bin/python scripts/build_split.py --split eval --n 600 --out $W/data/eval600)
$HF download $MODEL_REPO --local-dir $T/adapter >/dev/null
nohup /root/venv/bin/python -m vllm.entrypoints.openai.api_server --model $BASE --served-model-name qwen3b \
  --enable-lora --lora-modules qwen3b-grpo=$T/adapter --max-lora-rank 64 --host 127.0.0.1 --port 8001 \
  --max-model-len 8192 --gpu-memory-utilization 0.92 --limit-mm-per-prompt '{"image": 1}' > $T/vllm-eval.log 2>&1 &
VPID=$!
for i in $(seq 1 90); do curl -s localhost:8001/v1/models >/dev/null && break; sleep 10; done
E=$T/eval/$RUN_ID; mkdir -p $E
RE="env PAPER_CODE=$W/perception-not-reasoning /root/venv/bin/python $T/code/scripts/run_eval.py --concurrency 48"
set +e
$RE --probes $W/data/eval600/probes.json --data-dir $W/data/eval600 --model qwen3b --conditions A --out $E/base-eval600.jsonl
$RE --probes $W/data/eval600/probes.json --data-dir $W/data/eval600 --model qwen3b-grpo --conditions A B_percept --out $E/grpo-eval600.jsonl
$RE --probes $W/data/paper/probes.json --data-dir $W/data/paper --model qwen3b-grpo --conditions A B_percept --out $E/grpo-original.jsonl
$RE --probes $W/data/balanced/probes.json --data-dir $W/data/balanced --model qwen3b-grpo --conditions A B_percept --out $E/grpo-balanced.jsonl
set -e
kill $VPID 2>/dev/null || true; cp $T/vllm-eval.log $E/
grep -rlE 'hf_[A-Za-z0-9]{20,}' $E && { log "token in $E; not uploading"; exit 9; } || true
$HF upload $ART_REPO $E evals/$RUN_ID --repo-type dataset --commit-message "eval $RUN_ID" >/dev/null
log "ALL_TRAIN_DONE"; touch /root/DONE_TRAIN
