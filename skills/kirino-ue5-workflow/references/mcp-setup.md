# Kirino Go 9-Tool Local MCP Setup (`kirino mcp`)

Kirino Go ships a zero-dependency native Rust **stdio JSON-RPC 2.0 MCP server** inside the standalone `kirino` binary (100% free, 100% offline).

---

## 1. Install `kirino` CLI (`>= v0.4.0`)

- **Official Download Page**: https://kirinoloot.com/go#download
- **GitHub Releases (Desktop + CLI)**: https://github.com/roman0102/kirino-go-releases/releases/latest

Download the CLI archive for your OS, unpack `kirino` (or `kirino.exe`) onto your `PATH`, and confirm:

```bash
kirino --version
# Expected: kirino 0.4.0 (or newer)
```

---

## 2. Connect Your AI Coding Agent

### Claude Code (1-line native registration)
```bash
claude mcp add kirino -- kirino mcp --project "/abs/path/to/my-game.kirino"
```

### OpenAI Codex CLI (`~/.codex/config.toml`)
```toml
[mcp_servers.kirino]
command = "kirino"
args = ["mcp", "--project", "/abs/path/to/my-game.kirino"]
```

### Cursor / Windsurf (`.cursor/mcp.json`)
```json
{
  "mcpServers": {
    "kirino": {
      "command": "kirino",
      "args": ["mcp", "--project", "/abs/path/to/my-game.kirino"]
    }
  }
}
```

> Tip: Run `kirino agent-setup ./my-game.kirino` to auto-generate ready-to-paste snippets with resolved absolute paths.

---

## 3. All 9 Deterministic MCP Tools Exposed

| Tool | Purpose in the UE5 Pipeline |
|---|---|
| `kirino_inspect` | Read `constitution.toml`, formulas, invariants, entity IDs, and story nodes in `< 1 KB` |
| `kirino_eval` | Evaluate curves/budgets deterministically (zero LLM arithmetic errors) |
| `kirino_ripple` | Query downstream DAG blast radius before changing a stat or formula |
| `kirino_set_entity_field` | Lossless `toml_edit` mutation preserving comments, with `dry_run: true` preview |
| `kirino_import` | Import external Excel `.xlsx`, CSV, Godot `.tres`, or JSON tables straight into TOML |
| `kirino_verify` | Full `E01–E05` verification with structured `repair_hint` lines |
| `kirino_export` | Export UE5 DataTables + `.h`, Unity C#, TypeScript/TapTap, Godot, Ren'Py, H5, or `.kpack` |
| `kirino_sync_engine` | Save `design_brief.toml`, write `KirinoGeneratedTypes.h`, `kirino_ue5_sync.py`, and patch `DefaultGame.ini` |
| `kirino_audit_engine` | Run official 3-phase `E05` Preflight & Post-Build Delivery Audit (`ue5_project` + `build_dir`) |
