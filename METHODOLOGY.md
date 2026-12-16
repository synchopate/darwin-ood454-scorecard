# OOD-454 Benchmark & Evaluation Parity Methodology

## 1. Benchmark Composition (454 Tasks, 219 Unique Base Programs)

**OOD-454** is an out-of-distribution binary reverse-engineering and decompilation benchmark designed to test real semantic equivalence rather than superficial syntax similarity. Every task provides decompiled Ghidra pseudo-C derived from compiled x86_64 or ARM64 binaries at optimization levels `O0`–`O3`, and requires generating clean, compilable C code whose compiled binary behaves identically to the ground-truth reference binary.

1. **`realworld_cve` (`96` tasks):** Real-world security-critical C routines (parsers, hashing, memory/buffer logic, CVE-class routines) compiled across architectures and optimization flags.
2. **`crash_parity` (`60` tasks):** Edge-case and memory-safety routines where both valid outputs AND crash/trap parity against the original compiled binary are verified.
3. **`zerocontam` (`118` tasks):** Clean synthetic/held-out algorithmic routines constructed to avoid pretraining memorization.
4. **`arm64_cross_isa` (`180` tasks):** Cross-architecture ARM64 decompilation tasks testing generalization beyond x86_64 patterns.

## 2. Deterministic Execution Grading

A task is counted as **PASS** only when the model's extracted C code:
1. Compiles cleanly with a real C compiler (`gcc` / `clang`) into an executable binary without fatal errors.
2. Matches the reference compiled binary across differential runtime fuzzing inputs (`fuzz_cg == true`) AND satisfies crash-parity requirements (`crash_par_cg == 1.0` where applicable).

There is no LLM-as-a-judge grading; every single pass/fail boolean in `results/*.json` comes from deterministic compiler and binary execution verification.

## 3. Blind 2-Turn CEGAR Protocol

- **Turn 0 (Pass 1):** The model receives the Ghidra pseudo-C and generates candidate C code under deterministic greedy decoding (`temperature=0.0`, `top_k=1`).
- **Turns 1–2 (Blind Retrial / CEGAR):** If Turn 0 fails compilation or binary differential testing, the model receives strictly **blind** execution diagnostics (compiler error text or runtime input/output mismatch / exit status from running the compiled candidate vs the original binary). Ground-truth C source code and ground-truth function signatures are **never** exposed to the model.
- **Pass-1 Preservation:** Each JSON row records both `pass_1p` (Turn 0) and `pass_cg` (final best candidate after up to 2 blind repair turns), making both rescue rate (`pass_cg` on Turn-0 fails) and regression count (`pass_1p == true` and `pass_cg == false`) directly auditable.

## 4. Strict Inference & Hardware Parity

All three evaluated models ran under identical inference settings:
- **Engine:** `llama-server` (CUDA)
- **Context Length:** `16,384` tokens per slot (`0` context truncations / `0` timeouts)
- **Decoding:** Deterministic greedy (`temperature=0.0`, `top_k=1`)
- **General-Domain Anti-Forgetting Gate (`General-36`):** Every model must pass `36/36` general capability probes (`20` factual QA, `10` general reasoning/knowledge, `6` clean standalone C control tasks) with full responses logged in the scorecard JSON.

## 5. Anti-Leakage Discipline

Before consolidation and evaluation, strict programmatic decontamination verified:
- `0` overlapping `task_id` values against OOD-454 (`454` tasks) and DEV (`232` tasks).
- `0` overlapping `base_id` families (preventing cross-optimization or x86_64/ARM64 twin leakage).
- `0` training examples with reference-code token Jaccard similarity >= `0.50` against any OOD or DEV task.
- `0` exact anonymized Ghidra pseudo-C duplicates.
- `0` external teacher models used.
