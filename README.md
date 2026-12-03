# gemma4-dev-agent-tasks

Task-dataset creation and rollout code for the Gemma 4 31B coding-agent work: turning public SWE-rebench issues into
graded, sandboxed tasks, screening them for difficulty, and running the agent on them to produce graded episodes for
training (GRPO) and held-out evaluation.

> **Related (2026-12-01):** the GRPO trainer, the eight adapter stages and the current SFT tooling live in [`priyanlc/gemma4-dev-agent-training`](https://github.com/priyanlc/gemma4-dev-agent-training) (split from `autoresearch-agent-config`). Scripts under `factory/` here may be older copies of the same files.

Copied on 27 Nov 2026 from the live machines and from `autoresearch-agent-config` (the former `grpo` branch; since 1 Dec `gemma4-dev-agent-training`), which stay the
working copies. The training code (reward, trainer) is not here; it is in `gemma4-dev-agent-training/grpo`.
No data, model weights, adapters or credentials are in this repository.

## Layout

| Folder | What it holds | Deployed as |
|---|---|---|
| `factory/` | Task creation and the rollout engine (Python) | `/workspace/gemma4/factory/` on the CPU node, `~/gemma4/factory/` on the Spark |
| `cpu-node/` | Launch scripts for the 32-vCPU CPU node | `/workspace/gemma4/` on the CPU node |
| `pool1122/` | How the 22 Nov training pool was selected, built and screened (see its README) | CPU node and Spark |
| `spark/` | Difficulty screens and the held-out comparison on the DGX Spark | `~/gemma4/` on the Spark |
| `heldout/` | Held-out task lists and the paired comparison script | CPU node |
| `pools/` | Task-id lists of the training pools of all eight training stages (see `pools/README.md`) | `/workspace/grpo/ids/` on pod 1 |
| `bundles/` | The agent bundle used for rollouts (prompt, sampling, limits) | `/workspace/gemma4/bundles/` |
| `requirements/` | Pinned Python requirements of the pod and Spark harness environments | |
| `submission/` | The submission bundle layout (no weights) and the validation script | Kaggle |

## Dataset creation

| Step | Script |
|---|---|
| Pick candidate issues from SWE-rebench (date, repo caps, exclusions) | `factory/select_candidates.py` |
| Convert a candidate into the harness format: repo snapshot, pinned wheels, `tasks.jsonl` row | `factory/convert_task.py` |
| Check soundness: hidden tests fail on the base commit and pass with the gold patch | `factory/soundness_check.py` |
| Rebuild a whole pool on x86 with the scorer's Python 3.12 wheels | `cpu-node/run-iter1-rebuild.sh`, `cpu-node/run-pool1122-build.sh` |
| Merge passes, drop flaky and slow tasks | `pool1122/spark/merge_pool.py` |
| Screen difficulty by running the agent several times per task | `cpu-node/run-screen1122-pods.sh`, `pool1122/spark/run-screen1122.sh`, `spark/run-screen73.sh` |
| Score a screen and keep the sometimes-solved tasks | `pool1122/cpu-node/screen1122_tally.py` |
| Pick the training tasks for a run | `factory/pick_train31b.py`, `factory/pick_pilot.py`, `factory/pick_full.py` |

## Rollouts

| Script | Job |
|---|---|
| `factory/rollout.py` | Run a bundle on factory tasks, k seeds each, one sandboxed child per (task, seed); grade each session with the harness and keep the traces |
| `factory/rollout_pilot.py` | The same, also logging the exact token ids and the sampled tokens' log-probabilities for GRPO |
| `factory/rollout_pilot_1125.py` | The version used from run 1125a on |
| `factory/tools_openai.json` | The tool declarations sent to the model |
| `cpu-node/cpu_rollouts.sh` | One GRPO rollout phase on the CPU node, called over SSH by the trainer |
| `cpu-node/cpu_rollouts_pod2.sh`, `cpu-node/cpu_rollouts_pod2_1125.sh` | The same against the second GPU pod's vLLM server |
| `cpu-node/pod2_lora.sh` | Load and unload LoRA adapters on that vLLM server |
| `cpu-node/run-heldout.sh`, `cpu-node/run-heldout-pod1.sh` | Held-out evaluation rollouts |
| `spark/heldout/run-heldout-track.sh`, `spark/heldout/run-heldout-small60.sh` | Held-out rollouts on the Spark (138 tasks, and the 60-task subset) |
| `heldout/compare_heldout.py`, `spark/heldout/spark_score*.py` | Paired comparison of two held-out runs |

## Configuration

The scripts read the model endpoint from environment files that are not in this repository
(`gpu-endpoint.env`, `gpu-endpoint-pod2.env`, `policy.env` on the CPU node), which set `OPENAI_BASE_URL` and
`OPENAI_API_KEY`. Paths inside the scripts are the deployed ones listed above.

## Licence and sources

Apache License 2.0, see `LICENSE` and `NOTICE`. The tasks come from the SWE-rebench dataset by Nebius (CC BY 4.0); each
task is based on a public repository under its own licence, recorded per instance in the dataset. The agent bundles
derive from the Budget-Fit bundle by Wilmer E. Henao (Apache 2.0).
