# Synchopate Darwin v7.1 — Verifiable OOD-454 Benchmark Scorecard

This repository provides the complete, machine-readable, SHA-256 verified **OOD-454** binary reverse-engineering evaluation scorecards — both **Static Certification** (`454/454`) and **4-Wave Strictly Disjoint Continual Streaming** (`W1 -> S1 -> W2 -> S2 -> W3 -> S3 -> W4`) — together with an independent zero-dependency verification script (`verify_scorecard.py`).

> **Scope & Transparency:** This artifact publishes complete per-task evaluation results (`454/454` tasks across all models and continual waves), General-36 anti-forgetting verification, anti-leakage audit metadata, and `verify_scorecard.py`. Proprietary model weights, training source code, and continual-consolidation architecture internals are intentionally omitted.

## 1. Quick Independent Verification (Zero Dependencies)

```bash
python3 verify_scorecard.py
```

The verifier validates `SHA256SUMS.txt` across all JSON files, asserts exact 454-task alignment, verifies `0` cross-wave `task_id`/`base_id` overlap on the 4-wave continual protocol, verifies General-36 preservation (`36/36` static and `144/144` across 3 consecutive continual sleeps), and recomputes every aggregate metric, split breakdown, repair rescue rate, and exact two-sided McNemar `p`-value directly from the raw per-task JSON files.

## 2. Headline Static Scorecard (OOD-454)

All three models were evaluated on the identical **454 unseen binary decompilation tasks** (`219` unique base programs across x86_64 and ARM64) under strict hardware and decoding parity: `llama-server` CUDA backend, `16,384` context tokens per slot, deterministic greedy decoding (`temperature=0.0`, `top_k=1`), identical 2-turn blind binary-only CEGAR repair loop (compiler + runtime/crash harness feedback only; zero ground-truth C code), and zero timeouts.

| Model | Base Weight Integrity | General-36 Anti-Forgetting | OOD-454 Pass 1 | OOD-454 Retrial (2-Turn Blind CEGAR) | CEGAR Rescue Rate (T0 Fails) | T0 Passes Lost in CEGAR |
|---|---|---:|---:|---:|---:|---:|
| **Monza Base** | Frozen unmodified base | 36/36 (100%) | 384/454 (84.58%) | 425/454 (93.61%) | 42/70 (60.00%) | 1 |
| **Rosetta Baseline** | Full-weight RL (100% weights updated) | 36/36 (100%) | **397/454 (87.44%)** | 429/454 (94.49%) | 36/57 (63.16%) | 4 |
| **Synchopate Darwin v7.1** | **100% frozen base + 0.041% compact additive capacity (21.68 MB BF16)** | **36/36 (100%)** | 383/454 (84.36%) | **434/454 (95.59%)** | **51/71 (71.83%)** | **0** |

## 3. Per-Split Breakdown (Static OOD-454)

| OOD-454 Split | Tasks | Monza Base (Pass 1 / Retrial) | Rosetta Baseline (Pass 1 / Retrial) | Synchopate Darwin v7.1 (Pass 1 / Retrial) | Darwin Retrial vs Rosetta |
|---|---:|---:|---:|---:|---:|
| `realworld_cve` | 96 | 79 / 88 (91.67%) | 81 / **91 (94.79%)** | 81 / 89 (92.71%) | -2 |
| `crash_parity` | 60 | 52 / 57 (95.00%) | 52 / 57 (95.00%) | **53 / 60 (100.00%)** | **+3 (+5.00%)** |
| `zerocontam` | 118 | 103 / 110 (93.22%) | **108** / 112 (94.92%) | 102 / **112 (94.92%)** | 0 (Tie) |
| `arm64_cross_isa` | 180 | 150 / 170 (94.44%) | **156** / 169 (93.89%) | 147 / **173 (96.11%)** | **+4 (+2.22%)** |
| **TOTAL** | **454** | **384 / 425 (93.61%)** | **397 / 429 (94.49%)** | **383 / 434 (95.59%)** | **+5 (+1.10%)** |

## 4. Exact Paired Statistical Disclosure (Static OOD-454)

- **Darwin v7.1 vs Rosetta (Retrial):** `12` Darwin wins vs `7` Rosetta wins (`+5` tasks, `-20.0%` total errors: `25 -> 20`), exact two-sided McNemar **`p = 0.3593`**. Demonstrates numerical advantage and statistical parity against a full-weight RL specialist while modifying **~2,400x fewer trainable parameters** (`0.041%` additive capacity vs `100%` full weights) and keeping the base model 100% frozen.
- **Darwin v7.1 vs Rosetta (Pass 1):** `24` Darwin wins vs `38` Rosetta wins (`-14` tasks), exact two-sided McNemar **`p = 0.0980`**.
- **Darwin v7.1 vs Monza Base (Retrial):** `15` Darwin wins vs `6` Monza wins (`+9` tasks, `-31.0%` total errors: `29 -> 20`), exact two-sided McNemar **`p = 0.0784`**.

## 5. 4-Wave Strictly Disjoint Continual Streaming (`W1 -> S1 -> W2 -> S2 -> W3 -> S3 -> W4`)

To test continual post-deployment evolution without future leakage, OOD-454 was partitioned into **4 semantically disjoint waves** (`114, 112, 114, 114 = 454` tasks, grouped by atomic semantic families including x86_64/ARM64 twins: `0` cross-wave `task_id` overlap, `0` `base_id` overlap, `0` anonymized Ghidra duplicates, `max_cross_wave_ref_3gram_jaccard = 0.2239`). After evaluating Wave `k`, Darwin consolidated **strictly blind binary-verified traces from waves `<= k` only** (zero reference C code, zero future-wave overlap) before being evaluated on strictly unseen Wave `k+1`.

| Wave | Unseen Tasks | Model Stage | General-36 | Stream Pass 1 | Stream Retrial | Rosetta Retrial | Monza Base Retrial | Static v7.1 Retrial |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| Wave 1 | 114 | Initial (`darwin-v7.1-initial`) | 36/36 | 94/114 (82.46%) | 106/114 (92.98%) | 110/114 (96.49%) | 106/114 (92.98%) | 111/114 (97.37%) |
| **Wave 2** | **112** | **After Sleep 1** | **36/36** | **105/112 (93.75%)** | **110/112 (98.21%)** | 108/112 (96.43%) | 105/112 (93.75%) | 107/112 (95.54%) |
| **Wave 3** | **114** | **After Sleep 2** | **36/36** | 94/114 (82.46%) | **113/114 (99.12%)** | 111/114 (97.37%) | 111/114 (97.37%) | 111/114 (97.37%) |
| **Wave 4** | **114** | **After Sleep 3** | **36/36** | **97/114 (85.09%)** | **101/114 (88.60%)** | 100/114 (87.72%) | 103/114 (90.35%) | 105/114 (92.11%) |
| **Post-Sleep (W2–W4)** | **340** | **3 Consecutive Continual Sleeps** | **108/108** | **296/340 (87.06%)** | **324/340 (95.29%)** | 319/340 (93.82%) | 319/340 (93.82%) | 323/340 (95.00%) |
| **All 4 Waves** | **454** | **Full Prequential Stream** | **144/144** | **390/454 (85.90%)** | **430/454 (94.71%)** | 429/454 (94.49%) | 425/454 (93.61%) | 434/454 (95.59%) |

Key continual-learning observations (honestly disclosed):
- **3-for-3 Post-Sleep Wins vs Rosetta:** Continual Darwin outperformed Rosetta on every single post-sleep unseen wave (`110 vs 108`, `113 vs 111`, `101 vs 100`), totaling **`324/340 (95.29%)` vs `319/340 (93.82%)`** (`11` wins / `6` losses, exact McNemar `p = 0.3323`).
- **Pass-1 Lift:** Overall Pass 1 rose from `383/454 (84.36%)` static v7.1 to **`390/454 (85.90%)`** (`+7` tasks), halving the Pass-1 gap to Rosetta (`-14 -> -7`).
- **Same-GPU Sleep-3 Ablation on Wave 4:** Consolidating Wave 3 traces improved Wave 4 on both Pass 1 (`95 -> 97/114`) and Retrial (`100 -> 101/114`) while holding General-36 at `36/36`.
- **Zero Catastrophic Forgetting:** `144/144 (100%)` across 4 consecutive General-36 evaluations (`QA20`, `GEN10`, `CTRL6`).
- **Honest Limit:** Starting from already-strong Darwin v7.1 near the ~95% ceiling yields a modest `+1` net gain over static v7.1 on the 340 post-sleep tasks (`p = 1.0000`). Cold-starting continual consolidation from zero prior domain data on a single 114-task wave yields too few blind-rescue episodes (~16) to train full additive capacity without overfitting (cleanly rejected by the validation early-stopping gate); scaling zero-prior continual learning to multi-thousand-task streams is the explicit focus of our next research compute phase.

## 6. Anti-Leakage & Repository Contents

- `verify_scorecard.py` — Independent zero-dependency verifier (checks both Static OOD-454 and 4-Wave Continual Streaming)
- `METHODOLOGY.md` — Full benchmark harness and evaluation parity specification
- `SHA256SUMS.txt` — Cryptographic checksums for all published result files
- `results/` — Static OOD-454 per-task JSONs (`ood454_darwin_v71.json`, `ood454_rosetta.json`, `ood454_monza_base.json`, `anti_leakage_audit.json`)
- `continual_4waves/` — Strictly disjoint 4-wave per-task JSONs (`wave_1_eval.json`..`wave_4_eval.json`, `wave_4_pre_sleep3_ablation_eval.json`, `disjoint_4waves_audit.json`, `prequential_4waves_summary.json`)
