# Kirino Go × GPT-6.3 Astra — Persistent 3D Game Factory Skill

Official tool-gated Agent Skill for **Codex CLI (`>= 0.177.1`)**, **Claude Code**, and **Cursor** powered by **Kirino Go (`>= 0.9.0`)**.

## What It Does

1. **Tool & Version Gate (`scripts/check_astra_env.py`)** — Verifies `kirino >= 0.9.0`, `codex >= 0.177.1` (for `-m gpt-6.3-astra` & `persistent` mode), and local headless `blender`.
2. **Cache-Stable Batch 3D Contract (`kirino asset astra-batch` / MCP Tool #19)** — Compiles 10–50+ 3D models into a single `< 2,500`-token contract (`assets/jobs/astra_batch_3d_factory.md`) to stay well under the 272K price cliff.
3. **Deterministic Anti-Hallucination Gate (`scripts/run_astra_3d_gate.py`)** — Enforces `E01–E06+` (exact triangles, bounding boxes `[W, H, D]`, UVs, named sockets, zero infinite economy loops, zero story deadlocks) plus 5-engine SHA-256 sync & `E05` Delivery Audit.
4. **Native Video/Audio Playtest QA Hook** — Feeds gameplay recordings (`.mp4`/`.webm`) into GPT-6.3 Astra alongside hard compiler metrics.

## Installation

### Codex CLI
```bash
mkdir -p ~/.codex/skills
unzip kirino-astra-3d-factory.zip -d ~/.codex/skills/
```

### Claude Code
```bash
mkdir -p ~/.claude/skills
unzip kirino-astra-3d-factory.zip -d ~/.claude/skills/
```

### Quick Smoke Test
```bash
python3 ~/.codex/skills/kirino-astra-3d-factory/scripts/check_astra_env.py
python3 ~/.codex/skills/kirino-astra-3d-factory/scripts/run_astra_3d_gate.py ./my-game.kirino
```

Download Kirino Go (100% Free CLI, 19-tool MCP, 5-Engine Bridge & E06+ Studio): `https://kirinoloot.com/go`
