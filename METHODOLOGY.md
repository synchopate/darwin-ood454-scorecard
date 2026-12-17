# OOD-454 Benchmark & Evaluation Parity Methodology

## 1. Benchmark Origin & Composition (454 Tasks, 219 Unique Base Programs)

**OOD-454** (`rexion-ai/rosetta-datasets`) was introduced by **Chandelkar (2026)** alongside **Rosetta** (`rexion-ai/rosetta`, [arXiv:2612.12500](https://arxiv.org/abs/2612.12500), `github.com/HACKE-RC/rosetta`). It evaluates out-of-distribution binary reverse engineering and decompilation by testing real compiled execution equivalence rather than surface text similarity. Every task supplies Ghidra pseudo-C from compiled x86_64 or ARM64 binaries across `O0`–`O3` and requires generating compilable C code whose compiled binary matches the ground-truth reference binary.

1. **`realworld_cve` (`96` tasks):** Security-critical C routines (parsers, hashing, memory/buffer logic, CVE-class routines).
2. **`crash_parity` (`60` tasks):** Edge-case and memory-safety routines verifying both valid outputs and identical crash/trap parity.
3. **`zerocontam` (`118` tasks):** Clean held-out algorithmic routines constructed to prevent pretraining memorization.
4. **`arm64_cross_isa` (`180` tasks):** Cross-architecture ARM64 decompilation tasks testing generalization beyond x86_64 patterns.

## 2. Deterministic Execution Grading & JSON Schema

A task is graded **PASS** only when the extracted C code compiles cleanly with a real C compiler (`gcc`/`clang`) and passes differential runtime fuzzing (`fuzz_cg == true`) plus crash-parity verification (`crash_par_cg == 1.0` where required). No LLM-as-a-judge is used.

Per-row fields in `results/*.json` and `continual_4waves/wave_*_eval.json`:
- `pass_1p`, `pass_cg`: Official execution pass on Turn 0 (Pass 1) and final candidate after up to 2 blind CEGAR turns (Retrial).
- `fuzz_1p`, `fuzz_cg`, `crash_par_cg`: Differential runtime fuzz match and crash-parity ratio (`0.0` to `1.0`).
- `ship_1p`, `ship_cg` (and top-level `ship_*_pct: 0.0`): Unused upstream signature-dependent ship-gate flag disabled under blind `--no_signature` grading (`false` on all 454 rows across all 3 models).
- `t1`, `cg_toks`, `turns`: Turn-0 token count, cumulative tokens across turns, and repair turns executed (`0..2`).
- `bf1`: Boolean indicating whether a budget-forced direct-answer fallback triggered on Turn 0.
- `inv_cg`, `r2i_cg`: Upstream diagnostic counters (invariant count and auxiliary reference-to-implementation metric; not used for pass/fail grading).
- `blind_t0_perfect`, `blind_final_perfect` (in `continual_4waves/`): Outcome of the strictly blind binary-only probe used at runtime to gate repair/consolidation. Occasional differences between `blind_final_perfect` and `pass_cg` confirm that runtime probing never accesses the official grading oracle or reference C code.

## 3. Blind 2-Turn CEGAR Protocol

- **Turn 0 (Pass 1):** Greedy decoding (`temperature=0.0`, `top_k=1`, `effort=0.35`) from Ghidra pseudo-C alone.
- **Turns 1–2 (Blind Retrial / CEGAR):** Triggered when the blind binary-only compiler/execution check fails (`effort=0.20`). Feedback contains strictly compiler diagnostics or input/output/exit-code mismatches against the target binary; ground-truth C code and ground-truth function signatures are **never** exposed.

## 4. Model Checkpoints, Inference Parity & Variance Disclosure

All three systems ran on CUDA `llama-server` with `16,384` context tokens/slot (`0` timeouts), greedy decoding (`temperature=0.0`, `top_k=1`), and the identical 2-turn blind CEGAR harness:
- **Monza Base:** `Synchopate/Inkling-2-Mini-Monza-RS-v3-Ultimate.gguf` (quantized behavioral post-trained variant of `26.39B` `Inkling-2-Mini`, `3.4B` active).
- **Rosetta Baseline (`rosetta-baseline-q5km`):** `Q5_K_M` GGUF of `rexion-ai/rosetta` (rank-32 PEFT LoRA, `371.12M` trainable parameters / `1.48 GB` FP32 merged into `Inkling-2-Mini`). Note: `rexion-ai/rosetta`'s own model card reports `95.59% (434/454)` unquantized under 3-turn `Rosetta-Repair` and `91.41%` Pass 1 at `effort=0.95`.
- **Synchopate Darwin v7.1:** Identical frozen `Monza Base` GGUF paired with `21.68 MB` BF16 (`10.84M` params, `0.041%` of `26.39B`) compact additive weights.
- **CUDA Continuous-Batching Variance:** Under `-np 16` continuous batching on CUDA, floating-point GEMM reduction order varies slightly across batch compositions and GPU architectures (`sm_80` A100 vs `sm_90` H100). Consequently, identical weights under greedy decoding exhibit run-to-run variance (e.g., Wave 1 on 1× A100 scored `106/114` Retrial / `94/114` Pass 1 vs Static v7.1's `111/114` Retrial / `88/114` Pass 1 across 2× A100 + 2× H100). All claims therefore emphasize conservative statistical parity and multi-metric transparency.
- **General-36 Anti-Forgetting Gate:** `20` factual QA (`QA20`), `10` general reasoning (`GEN10`), and `6` standalone C control tasks (`CTRL6`). Full per-item `qa20_obj`, `gen10_obj`, and `ctrl6_obj` response logs are archived in all Darwin static and continual JSONs; summary scores (`20/20`, `10/10`, `6/6`) are recorded for Monza Base and Rosetta.
- **Program-Level Clustering (`N=219`):** Because 454 tasks span `219` unique `base_id` programs (multiple optimization levels / ISAs per program), per-task McNemar treats tasks as paired units while `verify_scorecard.py` also reports strict program-level all-variants-pass counts (`Base 192/219`, `Rosetta 196/219`, `Darwin v7.1 200/219`).

## 5. Anti-Leakage Discipline

Programmatic decontamination verified `0` overlapping `task_id`s, `0` overlapping `base_id`s, `0` training rows with reference-code token Jaccard >= `0.50`, `0` anonymized Ghidra pseudo-C duplicates against all `454` OOD + `232` DEV tasks, and `0` external teacher models.
