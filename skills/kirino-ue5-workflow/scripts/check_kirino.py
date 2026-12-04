#!/usr/bin/env python3
"""
Gate 0 Preflight Checker for the official `kirino-ue5-workflow` Agent Skill.

Verifies that Kirino Go (`kirino` CLI >= min-version) is installed locally before
allowing an AI coding agent to proceed with UE5 game architecture or DataTable sync.
Zero third-party Python dependencies (Python 3.8+ standard library only).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional, Tuple

DOWNLOAD_WEB_URL = "https://kirinoloot.com/go#download"
DOWNLOAD_RELEASES_URL = "https://github.com/roman0102/kirino-go-releases/releases/latest"


def parse_semver(raw: str) -> Optional[Tuple[int, int, int]]:
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", raw)
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))


def candidate_kirino_paths() -> list[Path]:
    found: list[Path] = []
    in_path = shutil.which("kirino")
    if in_path:
        found.append(Path(in_path))

    home = Path.home()
    exe_name = "kirino.exe" if platform.system() == "Windows" else "kirino"
    extras = [
        home / ".cargo" / "bin" / exe_name,
        home / ".local" / "bin" / exe_name,
        Path("/usr/local/bin") / exe_name,
        Path("/opt/homebrew/bin") / exe_name,
    ]
    if platform.system() == "Windows":
        local_app = Path(os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local")))
        extras.extend([
            local_app / "Kirino Go" / exe_name,
            local_app / "Programs" / "Kirino Go" / exe_name,
            home / "kirino" / exe_name,
        ])
    for p in extras:
        if p.is_file() and p not in found:
            found.append(p)
    return found


def detect_kirino() -> Tuple[Optional[Path], Optional[str], Optional[Tuple[int, int, int]]]:
    for bin_path in candidate_kirino_paths():
        try:
            res = subprocess.run(
                [str(bin_path), "--version"],
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
            out = (res.stdout or res.stderr).strip()
            ver = parse_semver(out)
            if res.returncode == 0 and ver is not None:
                return (bin_path, out, ver)
        except OSError:
            continue
    return (None, None, None)


def detect_desktop_app() -> Optional[str]:
    system = platform.system()
    home = Path.home()
    candidates: list[Path] = []
    if system == "Windows":
        local_app = Path(os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local")))
        candidates = [
            local_app / "Kirino Go" / "Kirino Go.exe",
            Path("C:/Program Files/Kirino Go/Kirino Go.exe"),
        ]
    elif system == "Darwin":
        candidates = [
            Path("/Applications/Kirino Go.app"),
            home / "Applications" / "Kirino Go.app",
        ]
    else:
        candidates = [
            Path("/usr/bin/kirino-go"),
            home / ".local" / "bin" / "kirino-go",
        ]
    for p in candidates:
        if p.exists():
            return str(p)
    return None


def inspect_uproject(uproject_arg: Optional[str]) -> dict:
    if not uproject_arg:
        return {"checked": False}
    p = Path(uproject_arg).expanduser()
    if p.is_dir():
        matches = sorted(p.glob("*.uproject"))
        if matches:
            p = matches[0]
    if not p.is_file() or p.suffix.lower() != ".uproject":
        return {"checked": True, "ok": False, "error": f"Not a valid .uproject file: {p}"}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"checked": True, "ok": False, "error": f"Failed to parse .uproject JSON: {exc}"}
    return {
        "checked": True,
        "ok": True,
        "path": str(p.resolve()),
        "engine_association": data.get("EngineAssociation", "unknown"),
        "modules": [m.get("Name") for m in data.get("Modules", []) if isinstance(m, dict)],
    }


def os_cli_asset_hint() -> str:
    sys_name = platform.system()
    arch = platform.machine().lower()
    if sys_name == "Windows":
        return "kirino-cli-v*-x86_64-pc-windows-msvc.zip (+ Kirino.Go_v*_x64-setup.exe Desktop)"
    if sys_name == "Darwin":
        if "arm" in arch or "aarch64" in arch:
            return "kirino-cli-v*-aarch64-apple-darwin.tar.gz (+ Kirino.Go_v*_aarch64.dmg Desktop)"
        return "kirino-cli-v*-x86_64-apple-darwin.tar.gz (+ Kirino.Go_v*_x64.dmg Desktop)"
    return "kirino-cli-v*-x86_64-unknown-linux-gnu.tar.gz (+ .deb / .AppImage Desktop)"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gate 0: Verify local Kirino Go CLI installation (>= min-version) before running UE5 pipeline."
    )
    parser.add_argument("--min-version", default="0.4.0", help="Minimum required Kirino Go semver (default: 0.4.0)")
    parser.add_argument("--uproject", default=None, help="Optional path to UE5 .uproject file or directory")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    req_ver = parse_semver(args.min_version) or (0, 4, 0)
    bin_path, raw_ver, found_ver = detect_kirino()
    desktop_path = detect_desktop_app()
    uproj_info = inspect_uproject(args.uproject)

    cli_ok = bin_path is not None and found_ver is not None and found_ver >= req_ver
    uproj_ok = (not uproj_info.get("checked")) or bool(uproj_info.get("ok"))
    overall_ok = cli_ok and uproj_ok

    payload = {
        "gate": "GATE_0_KIRINO_PREFLIGHT",
        "ok": overall_ok,
        "required_version": f">={req_ver[0]}.{req_ver[1]}.{req_ver[2]}",
        "kirino_cli_path": str(bin_path) if bin_path else None,
        "kirino_cli_version": f"{found_ver[0]}.{found_ver[1]}.{found_ver[2]}" if found_ver else None,
        "kirino_cli_raw": raw_ver,
        "kirino_desktop_detected": desktop_path,
        "uproject": uproj_info,
        "download_web": DOWNLOAD_WEB_URL,
        "download_releases": DOWNLOAD_RELEASES_URL,
        "recommended_asset": os_cli_asset_hint(),
    }

    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        if overall_ok:
            print(f"[PASS] Gate 0: Kirino Go CLI {payload['kirino_cli_version']} ready at {bin_path}")
            if desktop_path:
                print(f"[INFO] Kirino Go Desktop also detected at {desktop_path}")
            if uproj_info.get("checked"):
                print(
                    f"[PASS] UE5 Project: {uproj_info['path']} "
                    f"(Engine {uproj_info['engine_association']}, Modules: {uproj_info['modules']})"
                )
        else:
            print("[BLOCKED] Gate 0 FAILED: Kirino Go (>= " + args.min_version + ") is required to run this skill.")
            if bin_path is None:
                print("  Reason : `kirino` CLI binary was not found on PATH or standard install locations.")
            elif found_ver is not None and found_ver < req_ver:
                print(
                    f"  Reason : Installed `kirino` is {payload['kirino_cli_version']}, "
                    f"older than required {args.min_version}."
                )
            if desktop_path and not cli_ok:
                print(f"  Note   : Kirino Go Desktop detected at `{desktop_path}`, but standalone `kirino` CLI is missing.")
            if uproj_info.get("checked") and not uproj_info.get("ok"):
                print(f"  UE5 Err: {uproj_info.get('error')}")
            print("\n  How to install Kirino Go (100% Free UE5 Bridge, CLI, 9-Tool MCP & E05 Audit):")
            print(f"    1. Official Download Page : {DOWNLOAD_WEB_URL}")
            print(f"    2. Direct Release Assets  : {DOWNLOAD_RELEASES_URL}")
            print(f"    3. For your OS ({platform.system()}): {os_cli_asset_hint()}")
            print("    4. Extract `kirino` onto your PATH, then re-run: python3 scripts/check_kirino.py")
            print("\n  POLICY: Do NOT bypass Kirino Go with manual LLM stat math or hand-written UE5 DataTables.")

    return 0 if overall_ok else 2


if __name__ == "__main__":
    sys.exit(main())
