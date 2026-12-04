---
name: kirino-ue5-workflow
description: Tool-gated Unreal Engine 5 game production workflow powered by Kirino Go (>= v0.4.0). Enforces deterministic E01–E04 rule compilation, 1-click UE5 C++/DataTable/Python sync, de-spreadsheet player HUD discipline, headless -NullRHI asset import, and official 3-phase E05 Shipping delivery audits. Requires Kirino Go installed locally (free at https://kirinoloot.com/go).
---

# Kirino Go × Unreal Engine 5 Production Workflow (`kirino-ue5-workflow`)

> **HARD REQUIREMENT — KIRINO GO REQUIRED**: This skill is an **executable tool-gated pipeline**, NOT a plain prompt template. Every numeric invariant, combo loop proof, UE5 DataTable schema, Cook whitelist, and Shipping delivery audit MUST be executed by the local **Kirino Go (`>= v0.4.0`)** Rust compiler (`kirino` CLI, `kirino mcp`, or Kirino Go Desktop). **Never bypass Gate 0 or hand-calculate E01–E05 rules with LLM guesswork.**

Use this skill whenever building, iterating, or shipping an Unreal Engine 5 game (RPG, Strategy/SRPG, Card/Deckbuilder, Roguelike, Adventure, or Visual Novel) with AI coding agents (Claude Code, Codex CLI, Cursor, Windsurf, or Antigravity).

---

## Gate 0 — Mandatory Local Kirino Go Preflight (STOP IF MISSING)

Before designing mechanics, writing UE5 C++/Blueprints, or generating DataTables, run the bundled preflight script:

```bash
python3 scripts/check_kirino.py --min-version 0.4.0
```

If targeting an existing UE5 project, pass it too:

```bash
python3 scripts/check_kirino.py --min-version 0.4.0 --uproject "/path/to/MyGame.uproject"
```

- **If `check_kirino.py` exits non-zero (Kirino Go missing or `< 0.4.0`)**:
  1. **STOP immediately.** Do NOT proceed to invent hardcoded stats, hand-write `FTableRowBase` structs, or simulate E01–E05 verification in prose.
  2. Present the exact download instructions printed by `check_kirino.py`:
     - Official Download Page (Free Demo + 100% Free UE5 Bridge & E05): `https://kirinoloot.com/go#download`
     - Public Signed GitHub Releases (Desktop + Standalone `kirino` CLI/MCP): `https://github.com/roman0102/kirino-go-releases/releases/latest`
  3. Ask the user to install Kirino Go (Desktop or standalone `kirino` CLI binary on `PATH`) and confirm once ready.
- **If `kirino_verify` MCP tool is already connected**, verify it responds cleanly and matches `>= 0.4.0` (see [references/mcp-setup.md](references/mcp-setup.md)).

---

## Stage 1 — Pre-Production Grill-Me & Deterministic Ruleset (`E01–E04`)

1. **Lock the 6 Creative Decisions BEFORE writing UE5 code** (stored in `<project>.kirino/design_brief.toml` via Kirino Go Desktop or `kirino sync-engine` flags):
   - Core Genre (`jrpg_turn_based`, `srpg_tactics`, `visual_novel_otome`, `action_roguelike`)
   - 1–3 Reference Benchmarks (e.g., `Dragon Quest III HD-2D`, `Heroes of Might and Magic III`, `Slay the Spire`)
   - Camera Preset (`hd2d_tilt_shift`, `third_person_3d`, `isometric_tactics`, `stage_2d`)
   - Character Presentation (`stylized_3d_model`, `hd_chibi_2d_plus_portrait`, `hd2d_pixel_sprite`, `pure_2d_portrait`)
   - Combat / Gameplay Loop & Map Scope (`vertical_slice`, `connected_zones`, `scene_hub`)
2. **Author all rules in plain-text `.kirino/` TOML** (Single Source of Truth):
   - `constitution.toml`: elemental counter matrix, growth/budget formulas, and `[[invariants]]`
   - `entities/*.toml`: characters, enemies, items, spells/cards, artifacts
   - `mechanics/rules.toml`: triggers, costs, and outputs (`when` / `consumes` / `produces`)
   - `story/arcs.toml`: chapters, flags, affection/stat preconditions, and hidden endings
3. **Run Gate 1 Compiler Check (MUST be `errors=0`)**:
   ```bash
   kirino verify "<project.kirino>" --strict --format agent
   ```
   - Fix every `[E01]` budget violation, `[E02]` elemental priority conflict, `[E03]` `egglog` infinite resource loop, and `[E04]` bounded-BFS unreachable ending until exit code is `0`.
   - Never guess formula math: call `kirino eval "<project.kirino>" <formula>` or `kirino_eval` MCP tool.
   - Use `kirino set <project.kirino> <kind.id.field> <value> --dry-run` before mutating balances.

---

## Stage 2 — One-Click Smart UE5 Sync & Headless DataTable Import

1. **Run Kirino Go's UE5 Bridge** (never hand-author `KirinoGeneratedTypes.h` or `DT_Kirino*.json`):
   ```bash
   kirino sync-engine "<project.kirino>" \
     --engine unreal5 \
     --target "/path/to/MyGame.uproject" \
     --genre srpg_tactics \
     --camera hd2d_tilt_shift \
     --character-style hd_chibi_2d_plus_portrait \
     --combat classic_turn_based \
     --map-scope vertical_slice \
     --json
   ```
   This automatically:
   - Writes `Source/<Module>/KirinoGeneratedTypes.h` (`FKirinoEntityRow`, `FKirinoStoryNodeRow`, `FKirinoElementRelationRow`, `FKirinoMechanicRow`, plus `UKirinoWorldInitConstants`)
   - Writes `KirinoImport/DataTables/DT_Kirino*.json` + `.csv` + `KirinoWorldInit.json`
   - Emits headless-safe `Scripts/kirino_ue5_sync.py` (using native `unreal.DataTableFactory()` + `DataTableFunctionLibrary.fill_data_table_from_json_file()`)
   - Idempotently patches `Config/DefaultGame.ini` (`DirectoriesToAlwaysCook`: `/Game/KirinoData`, `/Game/Portraits`, `/Game/Cards`, `/Game/Characters`, `/Game/Enemies`, `/Game/Audio`, `/Game/Fonts`)
   - Generates `KirinoImport/KirinoEngineProfile.json` & `KirinoCodexBrief.md`
2. **Compile the UE5 C++ module first**, then execute `Scripts/kirino_ue5_sync.py` either in Editor (`Tools -> Execute Python Script`) or headlessly (`UnrealEditor-Cmd.exe "<MyGame.uproject>" -ExecutePythonScript="<proj>/Scripts/kirino_ue5_sync.py" -NullRHI -unattended -nop4`).
3. **Run Phase 1 + Phase 2 Preflight Audit** before building gameplay UI:
   ```bash
   kirino audit-engine "<project.kirino>" --ue5 "/path/to/MyGame.uproject"
   ```

---

## Stage 3 — UE5 Production Craft, De-Spreadsheet HUD & Shipping Build

Before writing Slate/UMG HUD, portraits, dice/combat presentation, or packaging scripts, **read [references/ue5-pitfalls.md](references/ue5-pitfalls.md)** in full. Enforce these non-negotiable production rules:

1. **Zero Hardcoded Gameplay Numbers**: All HP, AC, damage dice, spell costs, element multipliers, and story preconditions MUST load from `/Game/KirinoData/DT_Kirino*` DataTables at runtime.
2. **De-Spreadsheet Player HUD ("去数据地狱" Discipline)**:
   - Backend math stays 100% faithful to Kirino Go rules; frontend UI stays clean, atmospheric, and scannable.
   - Show plain-language action summaries by default; hide raw dice notation / formula breakdowns behind an explicit opt-in toggle (e.g., `详细骰式 / Detailed Rules`) and keep combat logs collapsible by default.
3. **Clean Art & Asset Hygiene**:
   - Every character/enemy portrait & sprite must have true alpha transparency with zero green-screen fringe (check chroma spill before importing to `/Game/Portraits`).
   - Verify 100% of runtime textures, audio cues, fonts, and DataTables live inside directories listed in `DefaultGame.ini` `DirectoriesToAlwaysCook`.
4. **Shipping Runtime Asset Verification Log**:
   - Precompiled UE5 Win64 Shipping builds disable standard engine logs (`UE_LOG`). Implement a lightweight project startup manifest check that verifies every DataTable, portrait, card, font, and audio asset loads cleanly (`Failed to load = 0`) and writes `<Game>-Play.log` in the executable directory for E05 inspection.

---

## Stage 4 — Official E05 3-Phase Delivery Audit (MANDATORY RELEASE GATE)

After packaging your standalone UE5 Shipping build (`RunUAT BuildCookRun ... -clientconfig=Shipping -pak -compressed`), run the bundled gate orchestrator:

```bash
python3 scripts/run_ue5_gate.py \
  --project "<project.kirino>" \
  --uproject "/path/to/MyGame.uproject" \
  --build-dir "/path/to/Builds/Windows" \
  --report-out "./E05-Delivery-Report.md"
```

Or run `kirino audit-engine` directly:

```bash
kirino audit-engine "<project.kirino>" \
  --ue5 "/path/to/MyGame.uproject" \
  --build-dir "/path/to/Builds/Windows" \
  --json
```

**Release Sign-Off Criteria**:
- `overall_passed == true` and `fail_count == 0` across all 3 phases (**Pre-Sync Integrity**, **UE5 Engine Preflight**, **Post-Build Standalone Delivery**).
- Independent EXE smoke test verified: title screen -> core loop -> save/reload -> ending -> clean exit, with `0` missing runtime assets.
- Attach `E05-Delivery-Report.md` (or Kirino Go Desktop's E05 screenshot) to the delivery handoff.

---

## Bundled Resources
- `scripts/check_kirino.py` — Gate 0 local Kirino Go (`>= 0.4.0`) + UE5 environment detector.
- `scripts/run_ue5_gate.py` — End-to-end `verify -> (optional sync) -> E05 audit` runner emitting Markdown + JSON sign-off reports.
- [references/ue5-pitfalls.md](references/ue5-pitfalls.md) — Battle-tested UE 5.x production checklist (headless import, Cook dirs, transparent portraits, de-spreadsheet HUD, Shipping logs).
- [references/mcp-setup.md](references/mcp-setup.md) — 1-line 9-tool MCP registration for Claude Code, Codex CLI, and Cursor.
