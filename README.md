# Synchopate Darwin v7.1 — Verifiable OOD-454 Benchmark Scorecard

This repository provides the complete, machine-readable, SHA-256 verified **OOD-454** binary reverse-engineering evaluation scorecards and independent verification script for **Synchopate Darwin v7.1**, compared head-to-head against the unmodified **Monza Base** model and the **Rosetta** full-weight RL baseline.

> **Scope & Transparency:** This artifact publishes complete per-task evaluation results (`454/454` tasks across all 3 systems), General-36 anti-forgetting verification, anti-leakage audit metadata, and a zero-dependency verifier script (`verify_scorecard.py`). Proprietary model weights, training source code, and continual-consolidation architecture internals are intentionally omitted.

## 1. Quick Independent Verification (Zero Dependencies)

```bash
python3 verify_scorecard.py
```

The verifier validates `SHA256SUMS.txt`, asserts exact 454-task alignment across all three models, verifies `36/36` General Culture preservation, and recomputes every aggregate metric, split breakdown, repair rescue rate, and exact two-sided McNemar `p`-value directly from the per-task JSON files in `results/`.

## 2. Headline Head-to-Head Scorecard (OOD-454)

All three models were evaluated on the identical **454 unseen binary decompilation tasks** (`219` unique base programs across x86_64 and ARM64) under strict hardware and decoding parity: `llama-server` CUDA backend, `16,384` context tokens per slot, deterministic greedy decoding (`temperature=0.0`, `top_k=1`), identical 2-turn blind binary-only CEGAR repair loop (compiler + runtime/crash harness feedback only; zero ground-truth C code), and zero timeouts.

| Model | Base Weight Integrity | General-36 Anti-Forgetting | OOD-454 Pass 1 | OOD-454 Retrial (2-Turn Blind CEGAR) | CEGAR Rescue Rate (T0 Fails) | T0 Passes Lost in CEGAR |
|---|---|---:|---:|---:|---:|---:|
| **Monza Base** | Frozen unmodified base | 36/36 (100%) | 384/454 (84.58%) | 425/454 (93.61%) | 42/70 (60.00%) | 1 |
| **Rosetta Baseline** | Full-weight RL (100% weights updated) | 36/36 (100%) | **397/454 (87.44%)** | 429/454 (94.49%) | 36/57 (63.16%) | 4 |
| **Synchopate Darwin v7.1** | **100% frozen base + 0.041% compact additive capacity (21.68 MB BF16)** | **36/36 (100%)** | 383/454 (84.36%) | **434/454 (95.59%)** | **51/71 (71.83%)** | **0** |

## 3. Per-Split Breakdown

| OOD-454 Split | Tasks | Monza Base (Pass 1 / Retrial) | Rosetta Baseline (Pass 1 / Retrial) | Synchopate Darwin v7.1 (Pass 1 / Retrial) | Darwin Retrial vs Rosetta |
|---|---:|---:|---:|---:|---:|
| `realworld_cve` | 96 | 79 / 88 (91.67%) | 81 / **91 (94.79%)** | 81 / 89 (92.71%) | -2 |
| `crash_parity` | 60 | 52 / 57 (95.00%) | 52 / 57 (95.00%) | **53 / 60 (100.00%)** | **+3 (+5.00%)** |
| `zerocontam` | 118 | 103 / 110 (93.22%) | **108** / 112 (94.92%) | 102 / **112 (94.92%)** | 0 (Tie) |
| `arm64_cross_isa` | 180 | 150 / 170 (94.44%) | **156** / 169 (93.89%) | 147 / **173 (96.11%)** | **+4 (+2.22%)** |
| **TOTAL** | **454** | **384 / 425 (93.61%)** | **397 / 429 (94.49%)** | **383 / 434 (95.59%)** | **+5 (+1.10%)** |

## 4. Exact Paired Statistical Disclosure (McNemar Two-Sided Exact Test)

To maintain strict scientific transparency for technical due diligence:

- **Darwin v7.1 vs Rosetta (Retrial):** `12` Darwin wins vs `7` Rosetta wins (`+5` tasks, `-20.0%` total errors: `25 -> 20`), exact two-sided McNemar **`p = 0.3593`**. This demonstrates **numerical advantage and statistical parity** against a full-weight RL specialist while modifying **~2,400x fewer trainable parameters** (`0.041%` additive capacity vs `100%` full weights) and keeping the base model 100% frozen.
- **Darwin v7.1 vs Rosetta (Pass 1):** `24` Darwin wins vs `38` Rosetta wins (`-14` tasks), exact two-sided McNemar **`p = 0.0980`**. Rosetta remains stronger on single-shot Pass 1, while Darwin v7.1 achieves a substantially higher blind CEGAR rescue rate (`71.83%` vs `63.16%`) with **zero** Turn-0 regressions (`0` vs `4`).
- **Darwin v7.1 vs Monza Base (Retrial):** `15` Darwin wins vs `6` Monza wins (`+9` tasks, `-31.0%` total errors: `29 -> 20`), exact two-sided McNemar **`p = 0.0784`**.

## 5. Anti-Leakage & Anti-Forgetting Summary

- **Zero Test Overlap:** `0` `task_id` overlap, `0` `base_id` overlap, `0` `ref_code` token Jaccard >= `0.50`, and `0` anonymized Ghidra pseudo-C exact duplicates between Darwin v7.1's consolidation data and all `454` OOD + `232` DEV tasks (see `results/anti_leakage_audit.json`).
- **Zero External Teacher:** 100% self-generated oracle-verified rollouts from the base model itself; zero reference C source code in prompts or targets.
- **Zero General-Domain Catastrophic Forgetting:** `36/36` (`100%`) across `QA20` (`20/20`), `GEN10` (`10/10`), and `CTRL6` (`6/6`), verified with exact model outputs recorded inside `results/ood454_darwin_v71.json`.

## 6. Repository Contents

- `verify_scorecard.py` — Independent zero-dependency verifier script
- `METHODOLOGY.md` — Full benchmark harness and evaluation parity specification
- `SHA256SUMS.txt` — Cryptographic checksums for all published result files
- `results/ood454_darwin_v71.json` — Complete 454-task + General-36 scorecard for Synchopate Darwin v7.1
- `results/ood454_rosetta.json` — Complete 454-task + General-36 scorecard for Rosetta baseline
- `results/ood454_monza_base.json` — Complete 454-task + General-36 scorecard for Monza Base
- `results/anti_leakage_audit.json` — Structured anti-contamination and parity audit record
