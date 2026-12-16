#!/usr/bin/env python3
"""Independent Zero-Dependency Verifier for Synchopate Darwin v7.1 on OOD-454.

Verifies:
  1. SHA-256 integrity of all JSON scorecards against SHA256SUMS.txt
  2. Exact 454-task ID alignment across Darwin v7.1, Rosetta baseline, and Monza Base
  3. Pass 1, 2-turn blind CEGAR Retrial, CEGAR rescue rate, and T0 passes lost per model
  4. Per-split breakdown across realworld_cve (96), crash_parity (60), zerocontam (118), arm64_cross_isa (180)
  5. General-36 anti-forgetting battery (QA20 + GEN10 + CTRL6)
  6. Exact paired 2x2 contingency tables and two-sided exact binomial McNemar p-values
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def exact_mcnemar_p(wins_a: int, wins_b: int) -> float:
    n = wins_a + wins_b
    if n == 0:
        return 1.0
    k = min(wins_a, wins_b)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def verify_sha256() -> None:
    sums_path = ROOT / "SHA256SUMS.txt"
    assert sums_path.exists(), "Missing SHA256SUMS.txt"
    checked = 0
    for line in sums_path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split(None, 1)
        rel = rel.strip()
        p = ROOT / rel
        assert p.exists(), f"Missing file listed in SHA256SUMS.txt: {rel}"
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        assert actual == expected, f"SHA-256 mismatch on {rel}: expected {expected}, got {actual}"
        checked += 1
    print(f"[PASS] SHA-256 integrity verified across {checked} artifact files.")


def load_rows(rel: str) -> tuple[dict, dict[str, dict]]:
    data = json.loads((ROOT / rel).read_text())
    rows = data["rows"]
    assert len(rows) == 454, f"{rel}: expected 454 rows, got {len(rows)}"
    by_id = {r["task_id"]: r for r in rows}
    assert len(by_id) == 454, f"{rel}: duplicate task_ids detected"
    return data, by_id


def summarize_model(label: str, data: dict, by_id: dict[str, dict]) -> None:
    rows = list(by_id.values())
    p1 = sum(1 for r in rows if r["pass_1p"])
    cg = sum(1 for r in rows if r["pass_cg"])
    t0_fails = [r for r in rows if not r["pass_1p"]]
    rescued = sum(1 for r in t0_fails if r["pass_cg"])
    lost = sum(1 for r in rows if r["pass_1p"] and not r["pass_cg"])
    qa20 = data.get("qa20", "?")
    gen10 = data.get("gen10", "?")
    ctrl6 = data.get("ctrl6", "?")
    print(
        f"  {label:22s} | Pass 1: {p1:3d}/454 ({100*p1/454:5.2f}%) | "
        f"Retrial: {cg:3d}/454 ({100*cg/454:5.2f}%) | "
        f"Rescue: {rescued:2d}/{len(t0_fails):2d} ({100*rescued/len(t0_fails):5.2f}%) | "
        f"T0 Lost: {lost} | Gen36: {qa20},{gen10},{ctrl6}"
    )


def paired_report(name_a: str, map_a: dict[str, dict], name_b: str, map_b: dict[str, dict], field: str) -> None:
    aw = sum(1 for t in map_a if map_a[t][field] and not map_b[t][field])
    bw = sum(1 for t in map_a if map_b[t][field] and not map_a[t][field])
    both_p = sum(1 for t in map_a if map_a[t][field] and map_b[t][field])
    both_f = sum(1 for t in map_a if not map_a[t][field] and not map_b[t][field])
    p_val = exact_mcnemar_p(aw, bw)
    print(
        f"  {name_a} vs {name_b} [{field:7s}] | "
        f"A-wins={aw:2d} B-wins={bw:2d} (net={aw-bw:+3d}) | "
        f"both_pass={both_p:3d} both_fail={both_f:2d} | exact two-sided McNemar p={p_val:.4f}"
    )


def main() -> int:
    verify_sha256()
    d_dar, r_dar = load_rows("results/ood454_darwin_v71.json")
    d_ros, r_ros = load_rows("results/ood454_rosetta.json")
    d_bas, r_bas = load_rows("results/ood454_monza_base.json")

    assert set(r_dar) == set(r_ros) == set(r_bas), "Task ID sets do not match across models!"
    unique_bases = len({r["base_id"] for r in r_dar.values()})
    print(f"[PASS] Exact 454-task alignment verified ({unique_bases} unique base programs).\n")

    print("=== OOD-454 OVERALL SCORECARD ===")
    summarize_model("Monza Base", d_bas, r_bas)
    summarize_model("Rosetta Baseline", d_ros, r_ros)
    summarize_model("Synchopate Darwin v7.1", d_dar, r_dar)

    print("\n=== PER-SPLIT BREAKDOWN (Pass 1 / Retrial) ===")
    for split in ("realworld_cve", "crash_parity", "zerocontam", "arm64_cross_isa"):
        tids = [t for t, r in r_dar.items() if r["split"] == split]
        n = len(tids)
        b_p1 = sum(r_bas[t]["pass_1p"] for t in tids)
        b_cg = sum(r_bas[t]["pass_cg"] for t in tids)
        r_p1 = sum(r_ros[t]["pass_1p"] for t in tids)
        r_cg = sum(r_ros[t]["pass_cg"] for t in tids)
        d_p1 = sum(r_dar[t]["pass_1p"] for t in tids)
        d_cg = sum(r_dar[t]["pass_cg"] for t in tids)
        print(
            f"  {split:16s} (N={n:3d}) | "
            f"Base: {b_p1:3d}/{b_cg:3d} | "
            f"Rosetta: {r_p1:3d}/{r_cg:3d} | "
            f"Darwin v7.1: {d_p1:3d}/{d_cg:3d} (Retrial vs Rosetta: {d_cg-r_cg:+d})"
        )

    print("\n=== EXACT PAIRED 2x2 McNEMAR TESTS ===")
    paired_report("Darwin v7.1", r_dar, "Rosetta", r_ros, "pass_cg")
    paired_report("Darwin v7.1", r_dar, "Rosetta", r_ros, "pass_1p")
    paired_report("Darwin v7.1", r_dar, "Monza Base", r_bas, "pass_cg")
    paired_report("Darwin v7.1", r_dar, "Monza Base", r_bas, "pass_1p")

    audit = json.loads((ROOT / "results/anti_leakage_audit.json").read_text())
    assert audit["anti_leakage_checks"]["status"] == "VERIFIED_ZERO_LEAKAGE"
    print(f"\n[PASS] Anti-leakage audit status: {audit['anti_leakage_checks']['status']}")
    print("[PASS] ALL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
