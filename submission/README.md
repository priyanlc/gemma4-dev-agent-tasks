# Submission bundle and validation

`shell36-S1-8min-t6144/` is the bundle layout submitted with a GRPO adapter (here as submitted on 24 Nov 2026 with
run 1123a `step_007`). The adapter weights are not in the repository: copy the chosen step's
`adapter_model.safetensors` and `adapter_config.json` into `adapters/<name>/` and set `adapter: <name>` in `agent.yaml`.

`validate_bundle.py` runs the organisers' `validate_directory` and the model check on a bundle folder, prints per-file
sha256, and writes `submission.zip` only on success. It needs the harness packages from the competition's public
wheelhouse (`adk_submission`, `swegemma`).

Inference itself is the competition harness: vLLM on 4 x L4 with `gemma-4-31b-it-qat-w4a16-ct` and the adapter.
