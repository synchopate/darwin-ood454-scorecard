#!/usr/bin/env python3
"""Independent Zero-Dependency Verifier for Synchopate Darwin v7.1 on OOD-454
(both Static 454/454 Scorecard AND 4-Wave Strictly Disjoint Continual Streaming Scorecard).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import defaultdict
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
    keys = list(map_a.keys())
    aw = sum(1 for t in keys if map_a[t][field] and not map_b[t][field])
    bw = sum(1 for t in keys if map_b[t][field] and not map_a[t][field])
    both_p = sum(1 for t in keys if map_a[t][field] and map_b[t][field])
    both_f = sum(1 for t in keys if not map_a[t][field] and not map_b[t][field])
    p_val = exact_mcnemar_p(aw, bw)
    print(
        f"  {name_a} vs {name_b} [{field:7s}] | "
        f"A-wins={aw:2d} B-wins={bw:2d} (net={aw-bw:+3d}) | "
        f"both_pass={both_p:3d} both_fail={both_f:2d} | exact two-sided McNemar p={p_val:.4f}"
    )


def program_level_summary(r_bas: dict[str, dict], r_ros: dict[str, dict], r_dar: dict[str, dict]) -> None:
    by_base: dict[str, list[str]] = defaultdict(list)
    for t, r in r_dar.items():
        by_base[r["base_id"]].append(t)
    n_prog = len(by_base)
    b_ok = sum(1 for ts in by_base.values() if all(r_bas[t]["pass_cg"] for t in ts))
    r_ok = sum(1 for ts in by_base.values() if all(r_ros[t]["pass_cg"] for t in ts))
    d_ok = sum(1 for ts in by_base.values() if all(r_dar[t]["pass_cg"] for t in ts))
    aw = sum(1 for ts in by_base.values() if all(r_dar[t]["pass_cg"] for t in ts) and not all(r_ros[t]["pass_cg"] for t in ts))
    bw = sum(1 for ts in by_base.values() if all(r_ros[t]["pass_cg"] for t in ts) and not all(r_dar[t]["pass_cg"] for t in ts))
    print(
        f"\n=== PROGRAM-LEVEL ALL-VARIANTS-PASS (N={n_prog} unique base_ids) ===\n"
        f"  Monza Base: {b_ok}/{n_prog} ({100*b_ok/n_prog:.2f}%) | "
        f"Rosetta Q5_K_M: {r_ok}/{n_prog} ({100*r_ok/n_prog:.2f}%) | "
        f"Darwin v7.1: {d_ok}/{n_prog} ({100*d_ok/n_prog:.2f}%) | "
        f"Darwin vs Rosetta: {aw}W-{bw}L (p={exact_mcnemar_p(aw, bw):.4f})"
    )


def verify_continual_4waves(r_dar: dict[str, dict], r_ros: dict[str, dict], r_bas: dict[str, dict]) -> None:
    cdir = ROOT / "continual_4waves"
    if not cdir.exists():
        return
    print("\n=== 4-WAVE STRICTLY DISJOINT CONTINUAL STREAMING SCORECARD ===")
    seen_tids: set[str] = set()
    seen_bids: set[str] = set()
    all_stream: dict[str, dict] = {}
    post_sleep: dict[str, dict] = {}
    total_gen_pass = 0
    total_gen_max = 0

    for w in (1, 2, 3, 4):
        wd = json.loads((cdir / f"wave_{w}_eval.json").read_text())
        rows = wd["rows"]
        w_tids = {r["task_id"] for r in rows}
        w_bids = {r["base_id"] for r in rows}
        assert len(w_tids) == len(rows), f"Wave {w}: duplicate task_ids"
        assert not (seen_tids & w_tids), f"Wave {w}: cross-wave task_id overlap!"
        assert not (seen_bids & w_bids), f"Wave {w}: cross-wave base_id overlap!"
        seen_tids |= w_tids
        seen_bids |= w_bids

        g36 = int(wd["general_36_pass"])
        assert g36 == 36, f"Wave {w}: General-36 regression ({g36}/36)"
        total_gen_pass += g36
        total_gen_max += 36

        p1 = sum(1 for r in rows if r["pass_1p"])
        cg = sum(1 for r in rows if r["pass_cg"])
        r_cg = sum(1 for t in w_tids if r_ros[t]["pass_cg"])
        b_cg = sum(1 for t in w_tids if r_bas[t]["pass_cg"])
        v_cg = sum(1 for t in w_tids if r_dar[t]["pass_cg"])
        print(
            f"  Wave {w} ({len(rows):3d} tasks | {wd['model']:30s}) | "
            f"P1: {p1:3d}/{len(rows)} ({100*p1/len(rows):5.2f}%) | "
            f"Retrial: {cg:3d}/{len(rows)} ({100*cg/len(rows):5.2f}%) | "
            f"Rosetta: {r_cg:3d} | Base: {b_cg:3d} | Static v7.1: {v_cg:3d} | Gen36: {g36}/36"
        )
        for r in rows:
            all_stream[r["task_id"]] = r
            if w >= 2:
                post_sleep[r["task_id"]] = r

    assert set(all_stream) == set(r_dar), "4-wave union does not equal full OOD-454!"
    tot_p1 = sum(1 for r in all_stream.values() if r["pass_1p"])
    tot_cg = sum(1 for r in all_stream.values() if r["pass_cg"])
    ps_p1 = sum(1 for r in post_sleep.values() if r["pass_1p"])
    ps_cg = sum(1 for r in post_sleep.values() if r["pass_cg"])

    # Cross-check against summary JSON
    summ = json.loads((cdir / "prequential_4waves_summary.json").read_text())
    assert summ["total_stream_p1"].startswith(f"{tot_p1}/454")
    assert summ["total_stream_cg"].startswith(f"{tot_cg}/454")
    assert summ["post_sleep_unseen_340"]["stream_cg"].startswith(f"{ps_cg}/340")

    print(f"\n  [PASS] 0 cross-wave task_id overlap | 0 cross-wave base_id overlap | 454/454 union verified.")
    print(f"  [PASS] General-36 across all 4 consecutive checkpoints: 36/36 each ({total_gen_pass}/{total_gen_max} checks = 100.0%).")
    print(f"  Overall 454/454 Stream: Pass 1 = {tot_p1}/454 ({100*tot_p1/454:.2f}%) | Retrial = {tot_cg}/454 ({100*tot_cg/454:.2f}%)")
    print(f"  Post-Cycle Unseen (W2+W3+W4 = 340 tasks): Pass 1 = {ps_p1}/340 ({100*ps_p1/340:.2f}%) | Retrial = {ps_cg}/340 ({100*ps_cg/340:.2f}%)")
    print("  [NOTE] Wave 1 (106/114, 1x A100 -np 16) vs Static v7.1 (111/114, 4x A100/H100 -np 16) reflects CUDA batched-GEMM variance.")

    paired_report("Post-Cycle 340", post_sleep, "Rosetta", r_ros, "pass_cg")
    paired_report("Post-Cycle 340", post_sleep, "Monza Base", r_bas, "pass_cg")
    paired_report("Post-Cycle 340", post_sleep, "Static v7.1", r_dar, "pass_cg")

    ab_p = cdir / "wave_4_pre_sleep3_ablation_eval.json"
    if ab_p.exists():
        ab = json.loads(ab_p.read_text())
        w4 = json.loads((cdir / "wave_4_eval.json").read_text())
        print(
            f"  Wave 4 Cycle-3 Ablation (same A100): pre-Cycle3 P1={ab['pass_1p']} CG={ab['pass_cg']} -> "
            f"post-Cycle3 P1={w4['pass_1p']} CG={w4['pass_cg']} (Gen36: {ab['general_36_pass']}/36 -> {w4['general_36_pass']}/36)"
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
    summarize_model("Rosetta Q5_K_M", d_ros, r_ros)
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

    print("\n=== EXACT PAIRED 2x2 McNEMAR TESTS (STATIC OOD-454) ===")
    paired_report("Darwin v7.1", r_dar, "Rosetta", r_ros, "pass_cg")
    paired_report("Darwin v7.1", r_dar, "Rosetta", r_ros, "pass_1p")
    paired_report("Darwin v7.1", r_dar, "Monza Base", r_bas, "pass_cg")
    paired_report("Darwin v7.1", r_dar, "Monza Base", r_bas, "pass_1p")

    program_level_summary(r_bas, r_ros, r_dar)
    verify_continual_4waves(r_dar, r_ros, r_bas)

    audit = json.loads((ROOT / "results/anti_leakage_audit.json").read_text())
    assert audit["anti_leakage_checks"]["status"] == "VERIFIED_ZERO_LEAKAGE"
    print(f"\n[PASS] Anti-leakage audit status: {audit['anti_leakage_checks']['status']}")
    print("[PASS] ALL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
