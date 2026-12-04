#!/usr/bin/env python3
"""
Gate 0 Preflight Checker for the official `kirino-roblox-workflow` Agent Skill.

Verifies that Kirino Go (`kirino` CLI >= 0.5.0) is installed locally before allowing
an AI coding agent to proceed with Roblox Luau architecture, Rojo sync, or Studio MCP work.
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


def detect_rojo() -> Tuple[Optional[str], Optional[str]]:
    rojo = shutil.which("rojo")
    if not rojo:
        return (None, None)
    try:
        res = subprocess.run([rojo, "--version"], capture_output=True, text=True, timeout=6, check=False)
        out = (res.stdout or res.stderr).strip()
        if res.returncode == 0:
            return (rojo, out)
    except OSError:
        pass
    return (rojo, None)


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


def inspect_roblox_project(roblox_arg: Optional[str]) -> dict:
    if not roblox_arg:
        return {"checked": False}
    p = Path(roblox_arg).expanduser()
    if p.is_dir():
        default_json = p / "default.project.json"
        if default_json.is_file():
            p = default_json
        else:
            matches = sorted(p.glob("*.project.json"))
            if matches:
                p = matches[0]
            else:
                return {
                    "checked": True,
                    "ok": True,
                    "path": str(p.resolve()),
                    "rojo_project_json": None,
                    "note": "Directory exists without default.project.json (Studio-only mode; run `rojo init` for Git/Rojo sync).",
                }
    if not p.is_file() or not p.name.lower().endswith(".project.json"):
        return {"checked": True, "ok": False, "error": f"Not a valid Rojo *.project.json or folder: {p}"}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"checked": True, "ok": False, "error": f"Failed to parse Rojo JSON: {exc}"}
    tree = data.get("tree", {}) if isinstance(data, dict) else {}
    rs = tree.get("ReplicatedStorage", {}) if isinstance(tree, dict) else {}
    has_kirino_mount = isinstance(rs, dict) and ("KirinoData" in rs or "$path" in rs)
    return {
        "checked": True,
        "ok": True,
        "path": str(p.resolve()),
        "rojo_project_json": p.name,
        "name": data.get("name", "unknown") if isinstance(data, dict) else "unknown",
        "kirino_mounted_in_replicated_storage": has_kirino_mount,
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
        description="Gate 0: Verify local Kirino Go CLI installation (>= 0.5.0) before running Roblox pipeline."
    )
    parser.add_argument("--min-version", default="0.5.0", help="Minimum required Kirino Go semver (default: 0.5.0)")
    parser.add_argument("--roblox", default=None, help="Optional path to Rojo default.project.json or Roblox project folder")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    req_ver = parse_semver(args.min_version) or (0, 5, 0)
    bin_path, raw_ver, found_ver = detect_kirino()
    desktop_path = detect_desktop_app()
    rojo_path, rojo_ver = detect_rojo()
    rbx_info = inspect_roblox_project(args.roblox)

    cli_ok = bin_path is not None and found_ver is not None and found_ver >= req_ver
    rbx_ok = (not rbx_info.get("checked")) or bool(rbx_info.get("ok"))
    overall_ok = cli_ok and rbx_ok

    payload = {
        "gate": "GATE_0_KIRINO_ROBLOX_PREFLIGHT",
        "ok": overall_ok,
        "required_version": f">={req_ver[0]}.{req_ver[1]}.{req_ver[2]}",
        "kirino_cli_path": str(bin_path) if bin_path else None,
        "kirino_cli_version": f"{found_ver[0]}.{found_ver[1]}.{found_ver[2]}" if found_ver else None,
        "kirino_cli_raw": raw_ver,
        "kirino_desktop_detected": desktop_path,
        "rojo_cli_path": rojo_path,
        "rojo_cli_version": rojo_ver,
        "roblox_project": rbx_info,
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
            if rojo_path:
                print(f"[INFO] Rojo CLI ready: {rojo_ver or rojo_path}")
            else:
                print("[INFO] Rojo CLI not on PATH (optional, recommended for live Luau Git sync: https://rojo.space)")
            if rbx_info.get("checked"):
                print(
                    f"[PASS] Roblox Project: {rbx_info['path']} "
                    f"(name={rbx_info.get('name', 'n/a')}, KirinoData mounted={rbx_info.get('kirino_mounted_in_replicated_storage', False)})"
                )
        else:
            print("[BLOCKED] Gate 0 FAILED: Kirino Go (>= " + args.min_version + ") is required to run this skill.")
            if bin_path is None:
                print("  Reason : `kirino` CLI binary was not found on PATH or standard install locations.")
            elif found_ver is not None and found_ver < req_ver:
                print(
                    f"  Reason : Installed `kirino` is {payload['kirino_cli_version']}, "
                    f"older than required {args.min_version} (Roblox Luau/Rojo support shipped in v0.5.0)."
                )
            if desktop_path and not cli_ok:
                print(f"  Note   : Kirino Go Desktop detected at `{desktop_path}`, but standalone `kirino` CLI is missing.")
            if rbx_info.get("checked") and not rbx_info.get("ok"):
                print(f"  Roblox : {rbx_info.get('error')}")
            print("\n  How to install Kirino Go (100% Free Roblox Bridge, CLI, 9-Tool MCP & E05 Audit):")
            print(f"    1. Official Download Page : {DOWNLOAD_WEB_URL}")
            print(f"    2. Direct Release Assets  : {DOWNLOAD_RELEASES_URL}")
            print(f"    3. For your OS ({platform.system()}): {os_cli_asset_hint()}")
            print("    4. Extract `kirino` onto your PATH, then re-run: python3 scripts/check_kirino.py")
            print("\n  POLICY: Do NOT bypass Kirino Go with manual LLM stat math or hand-written KirinoDB.luau tables.")

    return 0 if overall_ok else 2


if __name__ == "__main__":
    sys.exit(main())
