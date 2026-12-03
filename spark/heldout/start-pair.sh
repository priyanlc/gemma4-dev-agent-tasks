#!/bin/bash
# Start the step_021 run (brings vLLM up and loads the LoRA), then the base run beside it once the LoRA is served.
T=$HOME/gemma4/heldout-tools/run-heldout-track.sh
bash "$T" s21 bundles/shell36-S1-9min-t6144-s21 4 step_021 &
until curl -sf http://127.0.0.1:8000/v1/models | grep -q "\"step_021\""; do sleep 20; done
bash "$T" base bundles/shell36-S1-9min-t6144 4 none &
wait
