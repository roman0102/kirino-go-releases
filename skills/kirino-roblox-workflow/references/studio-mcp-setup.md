# Dual MCP Setup: Kirino Go (9-Tool Compiler) + Roblox Studio Official Built-in MCP

Running **both** MCP servers simultaneously gives your AI coding agent (Claude Code, Codex CLI, or Cursor) deterministic rule/economy math from **Kirino Go** AND live 3D Workspace + Playtest verification inside **Roblox Studio**.

---

## Step 1 — Enable Roblox Studio's Official Built-in MCP Server

Roblox Studio now ships with an official built-in MCP server (no third-party Rust bridge required):

1. Update **Roblox Studio** to the latest version and open your `.rbxl` place (connected to `rojo serve`).
2. Open the **Assistant** panel inside Roblox Studio.
3. Click the **`...`** menu in the top-right corner -> **Manage MCP Servers**.
4. Toggle **Enable Studio as MCP server** ON.
5. Click **Copy MCP config** (or use Studio's one-click client registration for Claude Code / Cursor).

---

## Step 2 — Register Kirino Go's 9-Tool Local Stdio MCP Server

Verify `kirino --version` prints `>= 0.5.0`, then add `kirino-go` alongside Roblox Studio's MCP server:

### Claude Code (1-Line CLI)
```bash
claude mcp add kirino-go -- kirino mcp --project "/absolute/path/to/my-game.kirino"
```

### Codex CLI (`~/.codex/config.toml`)
```toml
[mcp_servers.kirino-go]
command = "kirino"
args = ["mcp", "--project", "/absolute/path/to/my-game.kirino"]
```

### Cursor / Windsurf (`.cursor/mcp.json`)
```json
{
  "mcpServers": {
    "kirino-go": {
      "command": "kirino",
      "args": ["mcp", "--project", "/absolute/path/to/my-game.kirino"]
    }
  }
}
```
*(Keep your Roblox Studio MCP entry in the same `mcpServers` block so your agent sees both!)*

---

## Step 3 — Verify Both MCP Servers in Your Agent

Ask your agent to run this 2-step smoke check:
1. Call `kirino_inspect` + `kirino_verify` -> confirms your `.kirino` ruleset loads with **0 E01–E04 errors**.
2. Call `kirino_sync_engine` (`engine: "roblox"`) -> writes `KirinoTypes.luau`, `KirinoDB.luau`, `KirinoServerGuard.luau`, and mounts `ReplicatedStorage.KirinoData` in `default.project.json`.
3. Ask Roblox Studio MCP to inspect `ReplicatedStorage.KirinoData` and run a Playtest smoke check, then finish with `kirino_audit_engine` (`roblox_project` + `build_dir`).
