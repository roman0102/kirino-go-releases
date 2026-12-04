#!/usr/bin/env python3
"""
End-to-End Kirino Go x UE5 Gate Runner (`verify -> optional sync-engine -> E05 audit-engine`).

Runs the local `kirino` compiler as the single deterministic gate and writes a
clean Markdown delivery sign-off report ready for PRs, demos, or milestone handoff.
Zero third-party Python dependencies.
"""

from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

from check_kirino import detect_kirino, parse_semver


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def render_markdown_report(
    kirino_ver: str,
    project_dir: Path,
    uproject: str | None,
    build_dir: str | None,
    audit: dict,
) -> str:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    status_badge = "PASS" if audit.get("overall_passed") else "FAIL"
    lines = [
        f"# Kirino Go × UE5 Official E05 Delivery Audit — {status_badge}",
        "",
        f"- **Generated**: {now}",
        f"- **Compiler**: Kirino Go `{kirino_ver}`",
        f"- **Kirino Project**: `{project_dir}`",
    ]
    if uproject:
        lines.append(f"- **UE5 Project**: `{uproject}`")
    if build_dir:
        lines.append(f"- **Packaged Build Dir**: `{build_dir}`")
    lines.extend([
        f"- **Summary**: **{audit.get('pass_count', 0)} PASS · {audit.get('warn_count', 0)} WARN · {audit.get('fail_count', 0)} FAIL** (`engine_detected={audit.get('engine_detected', 'unknown')}`)",
        "",
        "| Phase | Status | Check | Detail |",
        "|---|---|---|---|",
    ])
    phase_labels = {
        "pre_sync": "Phase 1 · Pre-Sync",
        "engine_preflight": "Phase 2 · UE5 Preflight",
        "post_build": "Phase 3 · Post-Build",
    }
    status_icons = {"pass": "✅ PASS", "warn": "⚠️ WARN", "fail": "❌ FAIL"}
    for chk in audit.get("checks", []):
        ph = phase_labels.get(chk.get("phase", ""), chk.get("phase", ""))
        st = status_icons.get(chk.get("status", ""), str(chk.get("status", "")).upper())
        title = str(chk.get("title", "")).replace("|", "\\|")
        detail = str(chk.get("detail", "")).replace("|", "\\|")
        hint = chk.get("fix_hint")
        if hint:
            detail += f" *(Fix: {str(hint).replace('|', '\\|')})*"
        lines.append(f"| {ph} | {st} | {title} | {detail} |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Kirino Go Gate 1 (verify), optional Gate 2 (sync-engine), and Gate 4 (E05 audit-engine)."
    )
    parser.add_argument("--project", required=True, help="Path to .kirino project directory")
    parser.add_argument("--uproject", default=None, help="Path to UE5 .uproject file or folder")
    parser.add_argument("--build-dir", default=None, help="Optional packaged Win64 Shipping directory")
    parser.add_argument("--sync", action="store_true", help="Also run `kirino sync-engine --engine unreal5` before E05 audit")
    parser.add_argument("--report-out", default=None, help="Optional path to write Markdown E05 delivery report")
    parser.add_argument("--json-out", default=None, help="Optional path to write raw JSON E05 audit payload")
    parser.add_argument("--min-version", default="0.4.0", help="Minimum Kirino Go version (default: 0.4.0)")
    args = parser.parse_args()

    bin_path, _raw, ver = detect_kirino()
    req = parse_semver(args.min_version) or (0, 4, 0)
    if bin_path is None or ver is None or ver < req:
        print(
            f"[BLOCKED] Kirino Go >= {args.min_version} not found. "
            "Install from https://kirinoloot.com/go#download before running UE5 gates.",
            file=sys.stderr,
        )
        return 2

    kirino_ver = f"{ver[0]}.{ver[1]}.{ver[2]}"
    proj_dir = Path(args.project).expanduser().resolve()

    # Gate 1: Deterministic E01-E04 verify
    print(f"[Gate 1] Running `kirino verify {proj_dir} --strict --format agent`...")
    v_res = run_cmd([str(bin_path), "verify", str(proj_dir), "--strict", "--format", "agent"])
    if v_res.stdout:
        print(v_res.stdout.strip())
    if v_res.returncode != 0:
        if v_res.stderr:
            print(v_res.stderr.strip(), file=sys.stderr)
        print("[FAIL] Gate 1 failed: fix all E01–E04 compiler errors before UE5 sync/delivery.", file=sys.stderr)
        return 1

    # Optional Gate 2: One-Click Smart UE5 Sync
    if args.sync:
        if not args.uproject:
            print("[ERROR] --sync requires --uproject <path-to-.uproject>", file=sys.stderr)
            return 2
        print(f"[Gate 2] Running `kirino sync-engine --engine unreal5 --target {args.uproject}`...")
        s_res = run_cmd([
            str(bin_path),
            "sync-engine",
            str(proj_dir),
            "--engine",
            "unreal5",
            "--target",
            str(Path(args.uproject).expanduser().resolve()),
        ])
        if s_res.stdout:
            print(s_res.stdout.strip())
        if s_res.returncode != 0:
            if s_res.stderr:
                print(s_res.stderr.strip(), file=sys.stderr)
            print("[FAIL] Gate 2 UE5 sync failed.", file=sys.stderr)
            return 1

    # Gate 4: Official E05 3-Phase Delivery Audit
    audit_cmd = [str(bin_path), "audit-engine", str(proj_dir), "--json"]
    if args.uproject:
        audit_cmd.extend(["--ue5", str(Path(args.uproject).expanduser().resolve())])
    if args.build_dir:
        audit_cmd.extend(["--build-dir", str(Path(args.build_dir).expanduser().resolve())])

    print("[Gate 4] Running official Kirino Go E05 Delivery Audit...")
    a_res = run_cmd(audit_cmd)
    if not a_res.stdout.strip():
        print(a_res.stderr.strip(), file=sys.stderr)
        return 2

    audit = json.loads(a_res.stdout)
    md = render_markdown_report(kirino_ver, proj_dir, args.uproject, args.build_dir, audit)

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[INFO] Wrote JSON audit -> {args.json_out}")
    if args.report_out:
        Path(args.report_out).write_text(md, encoding="utf-8")
        print(f"[INFO] Wrote Markdown report -> {args.report_out}")

    print(
        f"[E05 RESULT] {audit.get('project_name')} [{audit.get('engine_detected')}] -> "
        f"{audit.get('pass_count', 0)} PASS | {audit.get('warn_count', 0)} WARN | {audit.get('fail_count', 0)} FAIL"
    )
    if not audit.get("overall_passed"):
        for chk in audit.get("checks", []):
            if chk.get("status") == "fail":
                print(f"  ❌ {chk.get('title')}: {chk.get('detail')}")
                if chk.get("fix_hint"):
                    print(f"     Fix: {chk.get('fix_hint')}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
