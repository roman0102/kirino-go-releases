#!/usr/bin/env python3
"""Kirino Go x GPT-6.3 Astra Deterministic 3D Factory Gate.

Runs the complete anti-hallucination verification chain for a `.kirino` project:
1. `kirino verify <project> --strict --format json` (E01-E06+)
2. `kirino asset audit <project> --strict --format json` (3D bounds/tris/UVs/sockets & 2D pixel checks)
3. Optional Batch 3D Contract compilation + 272K context-cliff token guard (`--compile-contract`)
4. Optional 5-Engine SHA-256 Sync + E05 Delivery Audit (`--engine` & `--target`)
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

CONTEXT_CLIFF_CONTRACT_BUDGET = 24000  # Keep static contract < 10% of Astra's 272K price cliff


def run_kirino(kirino_bin: str, args: list[str]) -> tuple[int, str, str]:
    proc = subprocess.run(
        [kirino_bin, *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Kirino Go E01-E06+ & E05 deterministic gates for GPT-6.3 Astra 3D Factory."
    )
    parser.add_argument("project_dir", help="Path to the .kirino project directory")
    parser.add_argument(
        "--kirino-bin",
        default=None,
        help="Explicit path to kirino CLI binary (defaults to PATH lookup)",
    )
    parser.add_argument(
        "--compile-contract",
        action="store_true",
        help="Also compile assets/jobs/astra_batch_3d_factory.md and check 272K context-cliff budget",
    )
    parser.add_argument(
        "--effort",
        default="persistent",
        choices=["low", "medium", "high", "max", "persistent"],
        help="Reasoning effort for contract compilation (default: persistent)",
    )
    parser.add_argument("--style", default=None, help="Optional art direction notes")
    parser.add_argument("--video", default=None, help="Optional playtest .mp4/.webm/.wav QA attachment")
    parser.add_argument(
        "--engine",
        default=None,
        choices=["unreal5", "godot4", "unity", "typescript", "roblox"],
        help="Optional game engine to sync & audit via E05",
    )
    parser.add_argument("--target", default=None, help="Target game engine project directory")
    parser.add_argument("--build-dir", default=None, help="Optional packaged build directory for E05 Phase 3")
    parser.add_argument("--approved-only", action="store_true", help="Sync only approved assets")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON summary")
    args = parser.parse_args()

    kirino_bin = args.kirino_bin or shutil.which("kirino") or shutil.which("kirino.exe")
    if not kirino_bin:
        msg = "kirino CLI not found on PATH. Install Kirino Go >= 0.9.0 from https://kirinoloot.com/go"
        if args.json:
            print(json.dumps({"passed": False, "error": msg}, indent=2))
        else:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 2

    proj = Path(args.project_dir).resolve()
    if not proj.is_dir():
        msg = f"project directory not found: {proj}"
        if args.json:
            print(json.dumps({"passed": False, "error": msg}, indent=2))
        else:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 2

    summary: dict = {"project_dir": str(proj), "passed": True, "steps": {}}

    # Step 1: E01-E06+ core verify
    rc_v, out_v, err_v = run_kirino(kirino_bin, ["verify", str(proj), "--strict", "--format", "json"])
    try:
        verify_json = json.loads(out_v)
    except Exception:  # noqa: BLE001
        verify_json = {"raw_stdout": out_v, "raw_stderr": err_v}
    summary["steps"]["verify_e01_e06"] = {"exit_code": rc_v, "passed": rc_v == 0, "report": verify_json}
    if rc_v != 0:
        summary["passed"] = False

    # Step 2: E06+ asset audit
    rc_a, out_a, err_a = run_kirino(kirino_bin, ["asset", "audit", str(proj), "--strict", "--format", "json"])
    try:
        audit_json = json.loads(out_a)
    except Exception:  # noqa: BLE001
        audit_json = {"raw_stdout": out_a, "raw_stderr": err_a}
    summary["steps"]["asset_audit_e06"] = {"exit_code": rc_a, "passed": rc_a == 0, "report": audit_json}
    if rc_a != 0:
        summary["passed"] = False

    # Step 3: Optional Batch 3D Contract compilation + 272K cliff guard
    if args.compile_contract:
        cmd = [
            "asset",
            "astra-batch",
            str(proj),
            "--include-verified",
            "--effort",
            args.effort,
            "--json",
        ]
        if args.style:
            cmd.extend(["--style", args.style])
        if args.video:
            cmd.extend(["--video", args.video])
        rc_c, out_c, err_c = run_kirino(kirino_bin, cmd)
        try:
            contract_json = json.loads(out_c)
        except Exception:  # noqa: BLE001
            contract_json = {"raw_stdout": out_c, "raw_stderr": err_c}
        est_tokens = int(contract_json.get("estimated_contract_tokens", 0)) if isinstance(contract_json, dict) else 0
        under_cliff = est_tokens <= CONTEXT_CLIFF_CONTRACT_BUDGET
        summary["steps"]["astra_batch_contract"] = {
            "exit_code": rc_c,
            "passed": rc_c == 0 and under_cliff,
            "estimated_contract_tokens": est_tokens,
            "under_272k_cliff_guard": under_cliff,
            "contract": contract_json,
        }
        if rc_c != 0 or not under_cliff:
            summary["passed"] = False

    # Step 4: Optional 5-Engine Sync & E05 Audit
    if args.engine and args.target:
        sync_cmd = [
            "sync-engine",
            str(proj),
            "--engine",
            args.engine,
            "--target",
            args.target,
            "--json",
        ]
        if args.approved_only:
            sync_cmd.append("--approved-only")
        rc_s, out_s, err_s = run_kirino(kirino_bin, sync_cmd)
        try:
            sync_json = json.loads(out_s)
        except Exception:  # noqa: BLE001
            sync_json = {"raw_stdout": out_s, "raw_stderr": err_s}
        summary["steps"]["engine_sync"] = {"exit_code": rc_s, "passed": rc_s == 0, "report": sync_json}
        if rc_s != 0:
            summary["passed"] = False

        engine_flag_map = {
            "unreal5": "--ue5",
            "godot4": "--godot",
            "unity": "--unity",
            "typescript": "--ts",
            "roblox": "--roblox",
        }
        e05_cmd = [
            "audit-engine",
            str(proj),
            engine_flag_map[args.engine],
            args.target,
            "--json",
        ]
        if args.build_dir:
            e05_cmd.extend(["--build-dir", args.build_dir])
        rc_e, out_e, err_e = run_kirino(kirino_bin, e05_cmd)
        try:
            e05_json = json.loads(out_e)
        except Exception:  # noqa: BLE001
            e05_json = {"raw_stdout": out_e, "raw_stderr": err_e}
        summary["steps"]["engine_audit_e05"] = {"exit_code": rc_e, "passed": rc_e == 0, "report": e05_json}
        if rc_e != 0:
            summary["passed"] = False

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Kirino Go x GPT-6.3 Astra Gate :: {'PASS' if summary['passed'] else 'FAIL'}")
        for name, step in summary["steps"].items():
            mark = "PASS" if step["passed"] else "FAIL"
            print(f"  [{mark}] {name} (exit={step['exit_code']})")

    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
