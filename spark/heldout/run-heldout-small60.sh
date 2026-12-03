#!/bin/bash
# Small-set copy (26 Nov: 60 of the 68 tasks, heldout-small60.txt) of: continuous held-out tracking on the Spark (user, 2026-11-24): GRPO 1123a adapters against the base on the 68 iter1
# held-out tasks (never screened or trained on; all 68 sound in the arm64-st sandbox), seeds 1 2.
# Protocol of grpo/heldout/run-heldout.sh: bundle shell36-S1-9min-t6144 with its own sampling (T 0.2, top_p 0.95,
# thinking 6144), vLLM WITHOUT --generation-config vllm (model top_k 64 kept), 15,500-token pass budget applied when
# scoring. Spark differences: docker arm64-st sandboxes, 40-min wall cap (about 3x slower per stream than the pods),
# so only the token rule is comparable. rollout_pilot.py runs seed-major: seed 1 of every task finishes first.
#   bash run-heldout-track.sh LABEL BUNDLE CONCURRENCY ADAPTER     ADAPTER = step_NNN, or "none" for the base
# Output results/heldout-spark/LABEL, log logs/heldout-spark-LABEL.log, flag logs/heldout-spark-LABEL.done
# Run:  nohup setsid bash ~/gemma4/heldout-tools/run-heldout-track.sh ... </dev/null >/dev/null 2>&1 &
set -u
G=$HOME/gemma4
cd "$G"
LABEL=$1; BUNDLE=$2; CONC=$3; ADAPTER=$4
exec >>"$G/logs/heldout-spark-$LABEL.log" 2>&1
NAME=vllm-gemma4-heldout
models() { curl -sf http://127.0.0.1:8000/v1/models; }
if ! models >/dev/null; then
  if docker ps -a --format '{{.Names}}' | grep -qx "$NAME"; then
    echo "=== $(date -u +%FT%TZ) starting existing container $NAME"; docker start "$NAME" >/dev/null
  else
    echo "=== $(date -u +%FT%TZ) creating container $NAME"
    docker run -d --name "$NAME" --gpus all --ipc=host -e VLLM_USE_V2_MODEL_RUNNER=0 \
      -e VLLM_ALLOW_RUNTIME_LORA_UPDATING=True \
      -p 127.0.0.1:8000:8000 -v "$G/models:/models" -v "$G/screen-tools/adapters:/adapters:ro" vllm-gemma4:0.27.1-tf5.13.1 \
      --model /models/gemma-4-31b-it-qat-w4a16-ct --served-model-name gemma-4-31b-it-qat-w4a16-ct \
      --host 0.0.0.0 --port 8000 --tensor-parallel-size 1 --max-model-len 32768 --gpu-memory-utilization 0.55 \
      --max-num-seqs 8 --dtype bfloat16 --enable-auto-tool-choice --tool-call-parser gemma4 --reasoning-parser gemma4 \
      --enable-lora --max-loras 1 --max-cpu-loras 4 --max-lora-rank 16 >/dev/null
  fi
  for i in $(seq 1 120); do models >/dev/null && break; sleep 10; done
fi
models >/dev/null || { echo "vLLM not up"; exit 1; }
if [ "$ADAPTER" != none ] && ! models | grep -q "\"$ADAPTER\""; then
  echo "=== $(date -u +%FT%TZ) loading LoRA $ADAPTER"
  curl -s -o /dev/null -w "load_lora_adapter HTTP %{http_code}\n" -X POST http://127.0.0.1:8000/v1/load_lora_adapter \
    -H 'Content-Type: application/json' -d "{\"lora_name\": \"$ADAPTER\", \"lora_path\": \"/adapters/$ADAPTER\"}"
  models | grep -q "\"$ADAPTER\"" || { echo "vLLM not serving $ADAPTER"; exit 1; }
fi
echo "=== $(date -u +%FT%TZ) heldout-spark $LABEL start ($BUNDLE, adapter $ADAPTER, concurrency $CONC)"
export KAGGLE_SANDBOX_DIR=$G/sandbox-local TMPDIR=$G/tmp
.venv/bin/python "$G/screen-tools/rollout_pilot.py" --root data/factory/iter1 --ids "$G/heldout-tools/heldout-small60.txt" \
    --bundle "$BUNDLE" --out "results/heldout-spark/$LABEL" --seeds 1 2 \
    --max-time-minutes 40 --concurrency "$CONC" --image swebench-sandbox:arm64-st --sandbox docker
echo "=== $(date -u +%FT%TZ) heldout-spark $LABEL exit $?"
date -u +%FT%TZ > "$G/logs/heldout-spark-$LABEL.done"
