# `kirino-roblox-workflow` — Official Kirino Go × Roblox Agent Skill

> **100% Free & Tool-Gated**: Requires **Kirino Go `>= v0.5.0`** installed locally (Desktop or standalone `kirino` CLI/MCP). Download free at **[https://kirinoloot.com/go](https://kirinoloot.com/go)** or **[GitHub Releases](https://github.com/roman0102/kirino-go-releases/releases/latest)**.

Turn Claude Code, Codex CLI, Cursor, Windsurf, or Antigravity into a disciplined **Roblox (`--!strict` Luau + Rojo + Official Built-in Roblox Studio MCP)** studio pipeline backed by deterministic Rust verification (`E01–E05`):

- **Gate 0 Hard Preflight (`scripts/check_kirino.py`)**: Verifies local `kirino >= 0.5.0` (plus optional `rojo` & `default.project.json`) before letting the AI touch a single Luau line.
- **Anti-Dupe & Power-Creep Proof (`E01–E04`)**: Catches infinite-gold / salvage-refund loops (`egglog`), over-budget towers/pets/items, element priority bugs, and deadlocked quests *before* syncing to Roblox.
- **Pure-Luau Immutable Sync (`kirino sync-engine --engine roblox`)**: Emits `--!strict` `KirinoTypes.luau`, `table.freeze()` `KirinoDB.luau`, Server-Authoritative `KirinoServerGuard.luau`, and idempotently mounts `ReplicatedStorage.KirinoData` in Rojo `default.project.json`.
- **Dual MCP Workflow**: Rojo owns `.luau` scripts on disk (clean Git diffs) while **Roblox Studio's Official Built-in MCP** owns Workspace layout, UI inspection, and live Playtests.
- **3-Phase E05 Delivery Gate (`scripts/run_roblox_gate.py`)**: Audits Rojo mount, strict Luau parity, `ServerScriptService` vs `LocalScript` anti-cheat hygiene, `.rbxl` `<= 100 MiB` upload budget, and Studio Playtest logs.

---

## Quick Install / 快速安装

### Claude Code / Cursor / Antigravity / Codex CLI
1. Install **Kirino Go `>= v0.5.0`** from [kirinoloot.com/go#download](https://kirinoloot.com/go#download) (ensure `kirino` CLI is on your `PATH`).
2. Unzip `kirino-roblox-workflow.zip` into your skills directory:
   - **Claude Code / Cursor / Antigravity (project-local)**: `<your-repo>/.agents/skills/kirino-roblox-workflow/` or `<your-repo>/.claude/skills/kirino-roblox-workflow/`
   - **Global (all projects)**: `~/.claude/skills/kirino-roblox-workflow/` or `~/.codex/skills/kirino-roblox-workflow/`
3. Verify Gate 0 immediately:
   ```bash
   python3 scripts/check_kirino.py --min-version 0.5.0
   ```
4. Connect BOTH MCP servers (`kirino mcp` + Roblox Studio Built-in MCP) following [references/studio-mcp-setup.md](references/studio-mcp-setup.md).

## 中文快速说明

本 Skill 为 **Kirino Go 官方 Roblox 工具门禁 Skill**，必须搭配本地安装的 **Kirino Go `>= v0.5.0`**（免费版已全量包含 Roblox Bridge、9 工具 MCP 与 E05 交付体检）使用：

1. 先到官网 [https://kirinoloot.com/go#download](https://kirinoloot.com/go#download) 下载 Kirino Go `v0.5.0+`（或独立的 `kirino` CLI 二进制）。
2. 将本目录放入 `.claude/skills/kirino-roblox-workflow/` 或 `.agents/skills/kirino-roblox-workflow/`。
3. 在 Roblox Studio 中开启官方内置 MCP（`Assistant → ... → Manage MCP Servers → Enable Studio as MCP server`），并用 **Rojo** 管理本地 `.luau` 源码。
4. AI 开发每一步都将自动受 **E01（数值预算）+ E03（防刷金/无限循环）+ ServerScriptService 权威防作弊 + E05（发布前体检）** 四重门禁约束，彻底杜绝 AI 写炸 Roblox 经济与数值！
