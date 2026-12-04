# Kirino Go — Official Releases, Agent Skills & Starter Packs

> **Local-first rule & data compiler for game makers & AI coding agents** · [**kirinoloot.com/go**](https://kirinoloot.com/go)

This public repository serves **signed desktop installers, standalone CLI + 9-tool MCP binaries, Tauri v2 updater manifests (`latest.json`), official tool-gated Agent Skills (`skills/`), 9 verified CC0-1.0 `.kpack` starter packs (`packs/`), and the Start Hub feed (`feed.json`)** for **Kirino Go** (`v0.5.0`). Source code is maintained in a private repository.

---

## Downloads / 官方下载

Get the latest **`v0.5.0`** installers for **Windows (x64)**, **macOS (Apple Silicon & Intel)**, **Linux (x64)**, and the standalone **`kirino` CLI + 9-tool MCP binary** from the [**Releases page**](https://github.com/roman0102/kirino-go-releases/releases):

- **Windows 10 / 11 (x64)**: `Kirino.Go_<version>_x64-setup.exe` (NSIS) / `.msi`
- **macOS (Apple Silicon / Intel)**: `Kirino.Go_<version>_aarch64.dmg` / `x64.dmg`
- **Linux (x86_64)**: `.deb` / `.rpm` / `.AppImage`
- **Standalone CLI + 9-Tool MCP**: `kirino-cli-<version>-<target>.zip` / `.tar.gz`

All **5 Game Ecosystems** — **Unreal Engine 5**, **Godot 4 / Summer Engine**, **Unity C#**, **TypeScript / TapTap Maker**, and **Roblox (`--!strict` Luau / Rojo + Built-in Studio MCP)** — ship with **100% Free Engine Bridge & 3-Phase E05 Delivery Audit**.

---

## Official Tool-Gated Agent Skills / 官方可执行 Agent Skills

Drop-in executable Skills for **Claude Code**, **Codex CLI**, **Cursor**, and **Antigravity** (enforce Gate 0 local Kirino Go CLI detection + E01–E05 verification):

| Skill | Min Kirino Go | Workflow | Source | Direct ZIP |
|---|---|---|---|---|
| **`kirino-ue5-workflow`** | `>= v0.4.0` | E01–E04 rules → `-NullRHI` UE5 DataTable import → De-Spreadsheet HUD → E05 Win64 Shipping audit | [`skills/kirino-ue5-workflow`](./skills/kirino-ue5-workflow) | [`kirino-ue5-workflow.zip`](./skills/kirino-ue5-workflow.zip) |
| **`kirino-roblox-workflow`** | `>= v0.5.0` | Kirino Go 9-Tool MCP + **Roblox Studio Official Built-in MCP** + Rojo → frozen `KirinoDB.luau` + `KirinoServerGuard` anti-cheat → E05 `.rbxl` audit | [`skills/kirino-roblox-workflow`](./skills/kirino-roblox-workflow) | [`kirino-roblox-workflow.zip`](./skills/kirino-roblox-workflow.zip) |

---

## 9 Official Starter Packs (`.kpack` · CC0-1.0) / 官方零错误样板包

Browse all 9 SHA-256 verified templates (including 6 Roblox-ready packs and the shipped UE 5.8 showcase *Crestfall: Oath of the d20*) with 1-click `kirino://` import on [**kirinoloot.com/go#packs**](https://kirinoloot.com/go#packs) or directly inside [`packs/`](./packs).

---

## Signed In-App Self-Updates / 签名客户端自动更新

Every release publishes cryptographically signed Tauri v2 updater artifacts (`.sig` + `latest.json`). Installed desktop clients check this repository automatically and verify signatures locally with the embedded minisign public key before applying any update.

---

## Links

- Website & Template Hub: https://kirinoloot.com/go
- Bug Reports & Feedback: Open an issue in this repository or contact `support@kirinoloot.com`
