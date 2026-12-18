# Synchopate Darwin v7.1: Verifiable OOD-454 Benchmark Scorecard

This repository provides the complete, machine-readable, SHA-256 verified **OOD-454** binary reverse-engineering evaluation scorecards for both **Static Verification** (`454/454`) and **4-Wave Strictly Disjoint Continual Streaming** (`W1 -> S1 -> W2 -> S2 -> W3 -> S3 -> W4`), together with an independent zero-dependency verification script (`verify_scorecard.py`).

> **Benchmark Attribution:** The **OOD-454** binary decompilation benchmark (`rexion-ai/rosetta-datasets`) and the **Rosetta** baseline (`rexion-ai/rosetta`) were created by **Chandelkar (2026)** ([arXiv:2612.12500](https://arxiv.org/abs/2612.12500), `github.com/HACKE-RC/rosetta`). All results below evaluate our quantized GGUF baselines and Darwin v7.1 on the exact 454 official OOD-454 tasks under identical inference and blind repair settings.

> **Scope & Transparency:** This artifact publishes complete per-task evaluation results (`454/454` tasks across all evaluated models and continual waves), General-36 anti-forgetting verification, anti-leakage audit metadata, and `verify_scorecard.py`. Proprietary training source code and continual-consolidation architecture internals are intentionally omitted.

> **Darwin Reverse Engineering (Frozen) (Apache 2.0, Zero Custom Hooks):** The compiled, frozen 100% standard GGUF v3 snapshot of Darwin v7.1 (`18.20 GiB`, SHA-256 `2053c652f7a730eda46de88649a4024941fbe3b67c8f9bdc102a0b0c459f7767`) is available at [Synchopate/Darwin-Reverse-Engineering-Frozen-GGUF](https://huggingface.co/Synchopate/Darwin-Reverse-Engineering-Frozen-GGUF) ([working Google Colab notebook](https://colab.research.google.com/github/synchopate/llama-modchip/blob/main/notebooks/darwin_re_frozen_colab.ipynb)) and runs drop-in on unmodified `llama.cpp`, Ollama, LM Studio, and `llama-modchip v4.2.0`. Directly measured on stock `llama-server` with zero Darwin flags: **`36/36` General-36** and **`15/21` blind repair** across all 21 discordant OOD-454 tasks where Monza Base (`6/21`) and raw Darwin v7.1 (`15/21`) disagreed (**`12/21` single-shot Pass 1** vs `8/21` raw hook and `3/21` base). Full 454-task re-evaluation across the remaining 433 concordant tasks was not repeated on the compiled build; community verification and discrepancy reports via GitHub Issues are explicitly welcomed.

## 1. Quick Independent Verification (Zero Dependencies)

```bash
python3 verify_scorecard.py
```

The verifier validates `SHA256SUMS.txt` across all 11 JSON files, asserts exact 454-task alignment, verifies `0` cross-wave `task_id`/`base_id` overlap on the 4-wave continual protocol, verifies General-36 preservation (`36/36` static and `36/36` on every single one of 4 consecutive continual checkpoints), and recomputes every aggregate metric, split breakdown, program-level (`N=219`) score, repair rescue rate, and exact two-sided McNemar `p`-value directly from the raw per-task JSON files.

## 2. Headline Static Scorecard (OOD-454)

All three models were evaluated on the identical **454 unseen binary decompilation tasks** (`219` unique C programs across x86_64 and ARM64) under matched CUDA `llama-server` GGUF inference parity (`16,384` context tokens per slot, greedy decoding `temperature=0.0`, `top_k=1`, `effort=0.35` Turn 0, `effort=0.20` 2-turn blind binary-only CEGAR repair loop using compiler + runtime/crash harness feedback only, zero ground-truth C code, zero timeouts):

| Model | Base / Training Setup | Trainable Params (% of 26.4B Base) | General-36 | OOD-454 Pass 1 | OOD-454 Retrial (2-Turn Blind CEGAR) | CEGAR Rescue Rate (T0 Fails) | T0 Passes Lost in CEGAR |
|---|---|---:|---:|---:|---:|---:|---:|
| **Monza Base** | Frozen unmodified GGUF (`Inkling-2-Mini-Monza-RS-v3-Ultimate`) | 0 (0.000%) | 36/36 (100%) | 384/454 (84.58%) | 425/454 (93.61%) | 42/70 (60.00%) | 1 |
| **Rosetta Baseline (`Q5_K_M`)** | Rank-32 PEFT LoRA RL ([`HACKE-RC/rosetta`](https://github.com/HACKE-RC/rosetta), 4-stage incl. privileged-teacher `Decomp-SDPO`, 5,908 train tasks, merged `Q5_K_M` GGUF) | 371.12M (1.406%) · 1,484.5 MB FP32 | 36/36 (100%) | **397/454 (87.44%)** | 429/454 (94.49%) | 36/57 (63.16%) | 4 |
| **Synchopate Darwin v7.1** | **100% frozen Monza Base GGUF + compact BF16 additive capacity (zero external teacher, zero reference-C stage, 952 clean rows)** | **10.84M (0.041%) · 21.68 MB BF16** | **36/36 (100%)** | 383/454 (84.36%) | **434/454 (95.59%)** | **51/71 (71.83%)** | **0** |

### Parameter Efficiency & Baseline Parity Disclosures
- **Exact Parameter Ratios (26.39B `Inkling-2-Mini` base, 3.4B active):** Darwin v7.1 uses **`34.2x` fewer trainable parameters** than Rosetta's rank-32 LoRA (`10.84M` vs `371.12M`), a **`68.4x` smaller on-disk artifact** (`21.68 MB` BF16 vs `1,484.5 MB` FP32; `34.2x` at equal BF16), and **`~2,434x` fewer trainable parameters** than full-weight RL of all `26.39B` base parameters, while using **zero privileged-teacher stage** (unlike Rosetta Stage 2 `Decomp-SDPO`) and **`~6x` fewer training examples** (`952` clean self-verified rows vs `5,908` train tasks).
- **Quantization & Protocol Parity Disclosure:** `Monza Base` is `Synchopate/Inkling-2-Mini-Monza-RS-v3-Ultimate.gguf` (a quantized behavioral post-trained variant of `Inkling-2-Mini`), paired with Darwin v7.1's `21.68 MB` BF16 additive weights. `Rosetta` was evaluated as its merged `Q5_K_M` GGUF (`rosetta-baseline-q5km`) under the exact same `effort=0.35 / 0.20`, 2-turn blind CEGAR protocol and `16,384` ctx/slot engine. For completeness, Rosetta's upstream repository ([`github.com/HACKE-RC/rosetta`](https://github.com/HACKE-RC/rosetta), referenced in `arXiv:2612.12500` as `rexion-ai/rosetta`) reports `95.59% (434/454)` unquantized under 3-turn `Rosetta-Repair` and `91.41%` Pass 1 at `effort=0.95`.

## 3. Per-Split Breakdown (Static OOD-454)

| OOD-454 Split | Tasks | Monza Base (Pass 1 / Retrial) | Rosetta `Q5_K_M` (Pass 1 / Retrial) | Synchopate Darwin v7.1 (Pass 1 / Retrial) | Darwin Retrial vs Rosetta |
|---|---:|---:|---:|---:|---:|
| `realworld_cve` | 96 | 79 / 88 (91.67%) | 81 / **91 (94.79%)** | 81 / 89 (92.71%) | -2 |
| `crash_parity` | 60 | 52 / 57 (95.00%) | 52 / 57 (95.00%) | **53 / 60 (100.00%)** | **+3 (+5.00%)** |
| `zerocontam` | 118 | 103 / 110 (93.22%) | **108** / 112 (94.92%) | 102 / **112 (94.92%)** | 0 (Tie) |
| `arm64_cross_isa` | 180 | 150 / 170 (94.44%) | **156** / 169 (93.89%) | 147 / **173 (96.11%)** | **+4 (+2.22%)** |
| **TOTAL (Tasks)** | **454** | **384 / 425 (93.61%)** | **397 / 429 (94.49%)** | **383 / 434 (95.59%)** | **+5 (+1.10%)** |
| **Program-Level (All Variants Pass)** | **219** | **192 / 219 (87.67%)** | **196 / 219 (89.50%)** | **200 / 219 (91.32%)** | **+4 (+1.83%)** |

## 4. Exact Paired Statistical Disclosure (Static OOD-454)

- **Darwin v7.1 vs its own frozen Monza Base (Retrial):** `15` Darwin wins vs `6` Monza wins (`+9` tasks, **`-31.0%` total errors**: `29 -> 20`), exact two-sided McNemar **`p = 0.0784`**.
- **Darwin v7.1 vs Rosetta `Q5_K_M` (Retrial):** `12` Darwin wins vs `7` Rosetta wins (`+5` tasks, **`-20.0%` total errors**: `25 -> 20`), exact two-sided McNemar **`p = 0.3593`**. This demonstrates **numerical advantage and statistical parity** against a `34.2x`-larger rank-32 LoRA RL specialist, driven in part by superior blind-repair stability (`0` Turn-0 passes lost across 28 blind-repair triggers vs `4` Turn-0 passes lost out of 20 on Rosetta; under oracle best-of-turns `pass_1p OR pass_cg`, Rosetta is `433/454` vs Darwin `434/454`).
- **Darwin v7.1 vs Rosetta `Q5_K_M` (Pass 1):** `24` Darwin wins vs `38` Rosetta wins (`-14` tasks), exact two-sided McNemar **`p = 0.0980`**. Rosetta remains stronger on single-shot Pass 1.
- **Exclusive Wins Showcase:** On `arm64_exeb_034_arm64_O0`, **both** Rosetta and unmodified Monza Base fail on Pass 1 and Retrial (`pass_1p=False, pass_cg=False`), while Darwin v7.1 passes cleanly on Turn 0 (`pass_1p=True, pass_cg=True, crash_par_cg=1.0`).

## 5. 4-Wave Strictly Disjoint Continual Streaming (`W1 -> S1 -> W2 -> S2 -> W3 -> S3 -> W4`)

To test continual post-deployment evolution without future leakage, OOD-454 was partitioned into **4 semantically disjoint waves** (`114, 112, 114, 114 = 454` tasks, grouped by atomic semantic families including x86_64/ARM64 twins: `0` cross-wave `task_id` overlap, `0` `base_id` overlap, `0` anonymized Ghidra duplicates, `max_cross_wave_ref_3gram_jaccard = 0.2239`). After evaluating Wave `k`, Darwin consolidated **strictly blind binary-verified traces from waves `<= k` only** (zero reference C code, zero future-wave overlap) before evaluation on strictly unseen Wave `k+1`.

| Wave | Unseen Tasks | Model Stage | General-36 | Stream Pass 1 | Stream Retrial | Rosetta `Q5_K_M` Retrial | Monza Base Retrial | Static v7.1 Retrial |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| Wave 1 | 114 | Initial (`darwin-v7.1-initial`) | 36/36 | 94/114 (82.46%) | 106/114 (92.98%) | 110/114 (96.49%) | 106/114 (92.98%) | 111/114 (97.37%) |
| **Wave 2** | **112** | **After Cycle 1** | **36/36** | **105/112 (93.75%)** | **110/112 (98.21%)** | 108/112 (96.43%) | 105/112 (93.75%) | 107/112 (95.54%) |
| **Wave 3** | **114** | **After Cycle 2** | **36/36** | 94/114 (82.46%) | **113/114 (99.12%)** | 111/114 (97.37%) | 111/114 (97.37%) | 111/114 (97.37%) |
| **Wave 4** | **114** | **After Cycle 3** | **36/36** | **97/114 (85.09%)** | **101/114 (88.60%)** | 100/114 (87.72%) | 103/114 (90.35%) | 105/114 (92.11%) |
| **Post-Cycle (W2–W4)** | **340** | **3 Consecutive Cycles** | **36/36 each** | **296/340 (87.06%)** | **324/340 (95.29%)** | 319/340 (93.82%) | 319/340 (93.82%) | 323/340 (95.00%) |
| **All 4 Waves** | **454** | **Full Prequential Stream** | **36/36 × 4** | **390/454 (85.90%)** | **430/454 (94.71%)** | 429/454 (94.49%) | 425/454 (93.61%) | 434/454 (95.59%) |

### Key Continual-Learning Findings & Mandatory Variance Disclosure
- **3-for-3 Post-Cycle Wins vs Rosetta `Q5_K_M`:** Continual Darwin outperformed Rosetta on every post-consolidation unseen wave (`110 vs 108`, `113 vs 111`, `101 vs 100`), totaling **`324/340 (95.29%)` vs `319/340 (93.82%)`** (`11` wins / `6` losses, exact McNemar `p = 0.3323`).
- **Pass-1 Lift:** Overall Pass 1 climbed from `383/454 (84.36%)` static v7.1 to **`390/454 (85.90%)`** (`+7` tasks), halving the Pass-1 gap to Rosetta (`-14 -> -7`).
- **Same-GPU Cycle-3 Ablation on Wave 4:** Consolidating Wave 3 traces improved Wave 4 on both Pass 1 (`95 -> 97/114`) and Retrial (`100 -> 101/114`) while maintaining `36/36` General Knowledge. *(Note: `wave_4_pre_sleep3_ablation_eval.json` records `wall_s: 118.1` because its final checkpointed tail resumed from 112/114 to 114/114 on the same A100 node before the full 114-task post-Cycle-3 evaluation ran.)*
- **Zero Measured Forgetting on General-36:** `36/36 (100%)` preserved on every single checkpoint across 4 consecutive evaluations (`144/144` checks total on the 36-item greedy sanity probe, with bitwise identical responses on frozen base weights).
- **CUDA Continuous-Batching Variance Disclosure (Wave 1 vs Static v7.1):** Even at greedy `temperature=0.0`, `top_k=1`, batched CUDA GEMM reduction order (`-np 16`) across GPU architectures (`1x A100-SXM4` in Wave 1 vs 4-way `2x A100 + 2x H100` sharding in Static v7.1) causes small floating-point ties to flip across runs: on the exact same 114 Wave-1 tasks and identical weights, Wave 1 scored `94/114` Pass 1 and `106/114` Retrial (`2` T0 passes lost) versus Static v7.1's `88/114` Pass 1 and `111/114` Retrial (`0` T0 passes lost). This `±3..5` single-run batching variance reinforces our conservative statistical framing (`p = 0.3593` parity/numerical edge rather than claiming decisive superiority); multi-seed and single-slot (`-np 1`) replication is a priority for our next compute phase.
- **Cold-Start Scaling Limit:** Starting from already-strong Darwin v7.1 near the ~95% ceiling yields a modest `+1` net gain over static v7.1 on the 340 post-cycle tasks (`p = 1.0000`). Conversely, cold-starting continual consolidation from zero prior domain data on a single 114-task wave yields too few blind-rescue episodes (~16) to train full additive capacity without overfitting (cleanly rejected by the validation early-stopping gate); scaling zero-prior continual learning to multi-thousand-task streams is the explicit focus of our next research compute phase.

## 6. Repository Contents

- `verify_scorecard.py`: Independent zero-dependency verifier (checks both Static OOD-454 and 4-Wave Continual Streaming)
- `METHODOLOGY.md`: Full benchmark harness, JSON schema, variance disclosure, and evaluation parity specification
- `SHA256SUMS.txt`: Cryptographic checksums for all 11 published result files
- `results/`: Static OOD-454 per-task JSONs (`ood454_darwin_v71.json`, `ood454_rosetta.json`, `ood454_monza_base.json`, `anti_leakage_audit.json`)
- `continual_4waves/`: Strictly disjoint 4-wave per-task JSONs (`wave_1_eval.json`..`wave_4_eval.json`, `wave_4_pre_sleep3_ablation_eval.json`, `disjoint_4waves_audit.json`, `prequential_4waves_summary.json`)
