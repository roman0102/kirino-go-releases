#!/usr/bin/env python3
"""Kirino Go x GPT-6.3 Astra Environment & Version Gate.

Pure Python stdlib (3.9+). Verifies local availability and minimum versions of:
- `kirino` CLI (>= 0.9.0 recommended for `kirino asset astra-batch` & MCP tool #19)
- `codex` CLI (>= 0.177.1 required by OpenAI for `gpt-6.3-astra` and `persistent` mode)
- `blender` CLI (optional; required for headless Blender Python batch 3D generation)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from typing import Optional, Tuple

SEMVER_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)")


def parse_semver(text: str) -> Optional[Tuple[int, int, int]]:
    m = SEMVER_RE.search(text or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def probe_tool(candidates: list[str], version_arg: str = "--version") -> dict:
    for name in candidates:
        path = shutil.which(name)
        if not path:
            continue
        try:
            proc = subprocess.run(
                [path, version_arg],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            raw = (proc.stdout or proc.stderr or "").strip()
            first_line = raw.splitlines()[0].strip() if raw else ""
            ver = parse_semver(first_line or raw)
            return {
                "installed": proc.returncode == 0,
                "binary": path,
                "raw_version": first_line,
                "semver": list(ver) if ver else None,
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "installed": False,
                "binary": path,
                "raw_version": str(exc),
                "semver": None,
            }
    return {"installed": False, "binary": None, "raw_version": None, "semver": None}


def meets_min(semver: Optional[list[int]], minimum: Tuple[int, int, int]) -> bool:
    if not semver or len(semver) < 3:
        return False
    return (semver[0], semver[1], semver[2]) >= minimum


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check Kirino Go, Codex CLI (GPT-6.3 Astra), and Blender environment readiness."
    )
    parser.add_argument(
        "--min-kirino",
        default="0.9.0",
        help="Minimum Kirino CLI semver (default: 0.9.0)",
    )
    parser.add_argument(
        "--min-codex",
        default="0.177.1",
        help="Minimum Codex CLI semver for gpt-6.3-astra (default: 0.177.1)",
    )
    parser.add_argument(
        "--require-kirino",
        action="store_true",
        help="Exit non-zero if kirino CLI is missing or below --min-kirino",
    )
    parser.add_argument(
        "--require-codex",
        action="store_true",
        help="Exit non-zero if codex CLI is missing or below --min-codex",
    )
    parser.add_argument(
        "--require-blender",
        action="store_true",
        help="Exit non-zero if headless blender is not installed",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    min_kirino = parse_semver(args.min_kirino) or (0, 9, 0)
    min_codex = parse_semver(args.min_codex) or (0, 177, 1)

    kirino = probe_tool(["kirino", "kirino.exe"])
    codex = probe_tool(["codex", "codex.cmd", "codex.exe"])
    blender = probe_tool(["blender", "blender.exe"])

    kirino_ok = kirino["installed"] and meets_min(kirino["semver"], min_kirino)
    codex_ok = codex["installed"] and meets_min(codex["semver"], min_codex)
    blender_ok = blender["installed"]

    issues: list[str] = []
    if args.require_kirino and not kirino_ok:
        issues.append(
            f"kirino >= {args.min_kirino} required (found: {kirino['raw_version'] or 'not installed'}). "
            "Download free CLI at https://kirinoloot.com/go"
        )
    if args.require_codex and not codex_ok:
        issues.append(
            f"codex >= {args.min_codex} required for gpt-6.3-astra & persistent mode "
            f"(found: {codex['raw_version'] or 'not installed'}). Run: npm i -g @openai/codex@latest"
        )
    if args.require_blender and not blender_ok:
        issues.append("blender not found on PATH. Install Blender 3.6/4.x LTS from https://www.blender.org/download/")

    report = {
        "ok": len(issues) == 0,
        "kirino": {**kirino, "meets_min": kirino_ok, "min_required": args.min_kirino},
        "codex": {**codex, "meets_min": codex_ok, "min_required": args.min_codex},
        "blender": {**blender, "ready": blender_ok},
        "issues": issues,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("Kirino Go x GPT-6.3 Astra Environment Check")
        print(f"  kirino  : {'OK' if kirino_ok else 'MISSING/OLD'} ({kirino['raw_version'] or 'not found'})")
        print(f"  codex   : {'OK' if codex_ok else 'MISSING/OLD'} ({codex['raw_version'] or 'not found'})")
        print(f"  blender : {'OK' if blender_ok else 'OPTIONAL (not found)'} ({blender['raw_version'] or 'pure-Rust GLB fallback ready'})")
        if issues:
            print("\nBlocking Issues:")
            for item in issues:
                print(f"  - {item}")

    return 0 if report["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
