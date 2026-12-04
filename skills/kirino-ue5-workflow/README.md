# `kirino-ue5-workflow` — Official Kirino Go × Unreal Engine 5 Agent Skill

> **Tool-Gated Executable Skill** — Requires **Kirino Go (`>= v0.4.0`)** installed locally (**100% Free** UE5 Bridge, CLI, 9-Tool MCP & E05 Audit).
>
> **中文说明**：本 Skill 为 **Kirino Go × Unreal Engine 5 完整独立游戏流水线官方 Skill**（由 UE 5.8 独立发行实战项目《圣徽谷：二十面誓约》E05 15/15 PASS 全流程提炼），采用「工具硬门禁」设计，需先下载安装免费的 Kirino Go（`>= v0.4.0`）方可执行。

---

## 1. Prerequisite: Download Kirino Go (Free)

- **Official Website**: https://kirinoloot.com/go#download
- **GitHub Releases (Desktop + Standalone `kirino` CLI)**: https://github.com/roman0102/kirino-go-releases/releases/latest

Verify `kirino` is on your `PATH`:

```bash
kirino --version
# kirino 0.4.0
```

---

## 2. Install This Skill into Your AI Coding Agent

Copy the `kirino-ue5-workflow/` folder into your agent's skills directory:

| AI Coding Agent | Target Directory |
|---|---|
| **Claude Code** | `~/.claude/skills/kirino-ue5-workflow/` (or `<repo>/.claude/skills/kirino-ue5-workflow/`) |
| **OpenAI Codex CLI** | `~/.codex/skills/kirino-ue5-workflow/` (or `<repo>/.codex/skills/kirino-ue5-workflow/`) |
| **Cursor** | `<repo>/.cursor/skills/kirino-ue5-workflow/` |
| **Antigravity / Universal** | `<repo>/.agents/skills/kirino-ue5-workflow/` |

---

## 3. Verify Gate 0 & Start Building

```bash
python3 kirino-ue5-workflow/scripts/check_kirino.py --min-version 0.4.0
```

Once Gate 0 prints `[PASS]`, prompt your agent:

> *"Use `kirino-ue5-workflow` to design, verify with Kirino Go, sync to my UE5 `.uproject`, and ship a clean standalone Win64 Shipping build passing official E05 audit."*

---

## What's Inside

- `SKILL.md` — 5-stage executable workflow (Gate 0 Install Check -> Stage 1 Grill-Me & E01–E04 -> Stage 2 1-Click UE5 Sync -> Stage 3 UE5 Craft & De-Spreadsheet HUD -> Stage 4 E05 Delivery Audit).
- `scripts/check_kirino.py` — Zero-dependency Gate 0 preflight checker.
- `scripts/run_ue5_gate.py` — End-to-end `verify -> sync-engine -> audit-engine` runner that writes a Markdown & JSON E05 Delivery Report.
- `references/ue5-pitfalls.md` — Battle-tested UE 5.x production checklist (headless `-NullRHI` DataTable import, `DirectoriesToAlwaysCook`, alpha-clean portraits, De-Spreadsheet HUD, Shipping runtime logs).
- `references/mcp-setup.md` — 1-line 9-tool `kirino mcp` setup for Claude Code, Codex, and Cursor.
