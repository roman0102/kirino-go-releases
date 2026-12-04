---
name: kirino-roblox-workflow
description: Tool-gated Roblox (`--!strict` Luau + Rojo + Official Built-in Roblox Studio MCP) game production workflow powered by Kirino Go (>= v0.5.0). Enforces deterministic E01–E04 economy/anti-dupe compilation, pure-Luau `table.freeze()` DB + `KirinoServerGuard` server-authoritative anti-cheat sync, Rojo + Studio MCP dual workflow, and official 3-phase E05 Roblox delivery audits. Requires Kirino Go installed locally (free at https://kirinoloot.com/go).
---

# Kirino Go × Roblox Production Workflow (`kirino-roblox-workflow`)

> **HARD REQUIREMENT — KIRINO GO REQUIRED**: This skill is an **executable tool-gated pipeline**, NOT a plain prompt template. Every numeric budget invariant, anti-dupe/anti-infinite-gold proof (`egglog`), progression reachability check, `--!strict` Luau DB export, Rojo `default.project.json` mount, and E05 Roblox delivery audit MUST be executed by the local **Kirino Go (`>= v0.5.0`)** Rust compiler (`kirino` CLI, `kirino mcp`, or Kirino Go Desktop). **Never bypass Gate 0 or hand-calculate E01–E05 rules with LLM guesswork.**

Use this skill whenever building, iterating, or shipping a Roblox experience (Tower Defense, Auto-Battler / Synergy Chess, Survival / Crafting, Action Roguelite, RPG, Pet Simulator, or Tycoon) with AI coding agents (Claude Code, Codex CLI, Cursor, Windsurf, or Antigravity).

---

## Gate 0 — Mandatory Local Kirino Go Preflight (STOP IF MISSING)

Before designing units/towers/economy, writing Luau scripts, or opening Roblox Studio MCP, run the bundled preflight script:

```bash
python3 scripts/check_kirino.py --min-version 0.5.0
```

If targeting an existing Rojo workspace, pass it too:

```bash
python3 scripts/check_kirino.py --min-version 0.5.0 --roblox "/path/to/MyRobloxGame/default.project.json"
```

- **If `check_kirino.py` exits non-zero (Kirino Go missing or `< 0.5.0`)**:
  1. **STOP immediately.** Do NOT proceed to invent hardcoded tower DPS, pet multipliers, shop prices, or hand-write `KirinoDB.luau` tables.
  2. Present the exact download instructions printed by `check_kirino.py`:
     - Official Download Page (100% Free Roblox Bridge, CLI, 9-Tool MCP & E05 Audit): `https://kirinoloot.com/go#download`
     - Public Signed GitHub Releases (Desktop + Standalone `kirino` CLI/MCP): `https://github.com/roman0102/kirino-go-releases/releases/latest`
  3. Ask the user to install Kirino Go `>= v0.5.0` (Desktop or standalone `kirino` CLI on `PATH`) and confirm once ready.
- **If `kirino_verify` MCP tool is already connected**, verify it responds cleanly and matches `>= 0.5.0` (see [references/studio-mcp-setup.md](references/studio-mcp-setup.md)).

---

## Stage 1 — Deterministic Economy & Anti-Dupe Ruleset (`E01–E04`)

1. **Author all live-ops gameplay rules in plain-text `.kirino/` TOML** (Single Source of Truth — or import a free starter pack like `tower-defense-bastion.kpack` / `autobattler-synergy-chess.kpack` / `survival-craft-outpost.kpack` from `https://kirinoloot.com/go#packs`):
   - `constitution.toml`: elemental/damage-type counter matrix, scaling curves, and `[[invariants]]` (e.g., tower DPS-per-gold ceiling, pet stat cap, crafting tier ratios)
   - `entities/*.toml`: towers, heroes, enemies, pets, items, recipes, skills
   - `mechanics/rules.toml`: buy/sell/salvage/reroll/upgrade/drop loops (`when` / `consumes` / `produces`)
   - `story/arcs.toml`: quest chains, zone/rebirth unlocks, badge/boss prerequisites
2. **Run Gate 1 Compiler Check (MUST be `errors=0`)**:
   ```bash
   kirino verify "<project.kirino>" --strict --format agent
   ```
   - Fix every `[E01]` power-creep/budget violation, `[E02]` elemental priority overlap, **`[E03]` `egglog` infinite gold / salvage-dupe / infinite-reroll exploit**, and `[E04]` unreachable quest/rebirth unlock until exit code is `0`.
   - Never guess formula math: call `kirino eval "<project.kirino>" <formula>` or `kirino_eval` MCP tool.
   - Always test economy rebalances safely with `kirino set <project.kirino> <kind.id.field> <value> --dry-run`.

---

## Stage 2 — One-Click Smart Roblox / Rojo Sync (`--!strict` Luau)

1. **Run Kirino Go's Roblox Bridge** (never hand-edit generated `.luau` data files):
   ```bash
   kirino sync-engine "<project.kirino>" \
     --engine roblox \
     --target "/path/to/MyRobloxGame/default.project.json" \
     --json
   ```
   This automatically generates inside `ReplicatedStorage.KirinoData` (`src/KirinoData/` or `src/ReplicatedStorage/KirinoData/`):
   - `KirinoTypes.luau` (`--!strict` literal union `KirinoEntityId`, `KirinoStoryNodeId`, `KirinoElement`, and exported record types)
   - `KirinoDB.luau` (`--!strict` pure-Luau O(1) lookup tables recursively frozen with `table.freeze()` — zero `HttpService:JSONDecode` overhead, zero runtime mutation)
   - `KirinoServerGuard.luau` (`--!strict` `RunService:IsServer()` enforcement + `computeElementDamage` + `validateEntityField`)
   - `KIRINO_ROBLOX_SKILL.md` (drop-in rule guard for AI coding agents + Studio MCP)
   - `README_ROBLOX.md` + `KirinoEngineProfile.json` + `KirinoCodexBrief.md`
   - **Idempotently patches `default.project.json`** to mount `tree.ReplicatedStorage.KirinoData` without overlapping `ReplicatedStorage.Shared.$path` (standard `rojo init` layout) or `ReplicatedStorage.$path` (folder-per-service layout).
2. **Start Rojo Live Sync**:
   ```bash
   rojo serve
   ```
   Connect in Roblox Studio via the Rojo plugin so `ReplicatedStorage.KirinoData` appears live in Explorer.

---

## Stage 3 — Dual Workflow (Rojo + Built-in Roblox Studio MCP) & Anti-Cheat

Before writing Luau gameplay systems, **read [references/roblox-pitfalls.md](references/roblox-pitfalls.md)** and **[references/studio-mcp-setup.md](references/studio-mcp-setup.md)** in full. Enforce these non-negotiable Roblox production rules:

1. **Clean Ownership Split — Rojo Owns Code, Built-in Studio MCP Owns World & Playtest**:
   - Write & version-control all `.luau` scripts (`src/server/*.server.luau`, `src/client/*.client.luau`, `src/shared/*.luau`) on disk via **Rojo** so Git diffs and `kirino sync-engine` stay clean.
   - Use **Roblox Studio's Official Built-in MCP Server** (`Assistant -> ... -> Manage MCP Servers -> Enable Studio as MCP server`) for Workspace level layout, 3D parts/models, lighting, ScreenGui visual checks, live Playtest runs, Output console inspection, and screenshots.
   - **Never** let Studio MCP directly edit `.luau` scripts that Rojo owns — or Rojo will overwrite them on the next sync!
2. **Server-Authoritative Always (`ServerScriptService`)**:
   - Every damage calculation, tower refund, shop purchase, gacha roll, crafting recipe, and currency payout MUST execute on the Server (`src/server/*.server.luau`) using `KirinoDB` + `KirinoServerGuard`.
   - `LocalScript` (`src/client/*.client.luau` / `StarterPlayerScripts` / `StarterGui`) may ONLY read `KirinoDB` for UI display/previews, NEVER call `KirinoServerGuard` and NEVER mutate frozen tables.
3. **Zero Hardcoded Gameplay Numbers**:
   - Never hardcode tower DPS, wave HP, shop costs, drop odds, or element multipliers in Luau. Always read `KirinoDB.getEntity(KirinoDB.ENTITY_IDS.<ID>)`.

---

## Stage 4 — Official E05 3-Phase Roblox Delivery Audit (MANDATORY RELEASE GATE)

After building your place file (`rojo build -o build/game.rbxl` or Save to File from Roblox Studio) and saving Studio Playtest Output to `build/playtest.log`, run the bundled gate orchestrator:

```bash
python3 scripts/run_roblox_gate.py \
  --project "<project.kirino>" \
  --roblox "/path/to/MyRobloxGame/default.project.json" \
  --build-dir "/path/to/MyRobloxGame/build" \
  --report-out "./E05-Roblox-Delivery-Report.md"
```

Or run `kirino audit-engine` directly:

```bash
kirino audit-engine "<project.kirino>" \
  --roblox "/path/to/MyRobloxGame/default.project.json" \
  --build-dir "/path/to/MyRobloxGame/build" \
  --json
```

**Release Sign-Off Criteria**:
- `overall_passed == true` and `fail_count == 0` across all 3 phases:
  1. **Phase 1 · Pre-Sync Integrity**: Core `E01–E04 = 0 errors`, ASCII-safe IDs, Story ↔ Item integrity.
  2. **Phase 2 · Roblox Engine Preflight**: Valid Rojo `default.project.json` mounting `ReplicatedStorage.KirinoData`, `--!strict` Luau & exact entity/mechanic/story/element count parity, `KIRINO_ROBLOX_SKILL.md` present, Server-Authoritative `ServerScriptService` wiring with **0 client anti-cheat violations**.
  3. **Phase 3 · Post-Build Roblox Delivery**: `.rbxl`/`.rbxlx` bundle present, place footprint `<= 100 MiB`, Playtest/Studio Output log clean (0 `[KirinoGo] Unknown entity`, 0 `[KirinoServerGuard]`, 0 `WaitForChild("KirinoData")` infinite yield, 0 readonly table mutation, 0 `Script timeout`).

---

## Bundled Resources
- `scripts/check_kirino.py` — Gate 0 local Kirino Go (`>= 0.5.0`) + optional Rojo / `default.project.json` detector.
- `scripts/run_roblox_gate.py` — End-to-end `verify -> (optional sync) -> (optional rojo build) -> E05 audit` runner emitting Markdown + JSON sign-off reports.
- [references/roblox-pitfalls.md](references/roblox-pitfalls.md) — Production Roblox + Luau + Rojo anti-cheat & live-ops checklist.
- [references/studio-mcp-setup.md](references/studio-mcp-setup.md) — Dual MCP setup connecting **Kirino Go 9-Tool MCP** + **Roblox Studio Official Built-in MCP Server** in Claude Code, Codex CLI, and Cursor.
