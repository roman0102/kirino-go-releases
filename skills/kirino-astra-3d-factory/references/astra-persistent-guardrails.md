# GPT-6.3 Astra Persistent Mode & 3D Factory Guardrails

Technical reference for combining **OpenAI GPT-6.3 Astra** (released Dec 11, 2026) with **Kirino Go (`>= 0.9.0`)**.

---

## 1. Exact Codex CLI Flags (`>= 0.177.1`)

| Mode | Command | When to Use |
|---|---|---|
| **Standard High-Precision** | `codex exec -m gpt-6.3-astra -c model_reasoning_effort="high" -s workspace-write -C <project.kirino> "..."` | Single-asset or small 1–5 model batch |
| **Max Effort** | `codex exec -m gpt-6.3-astra -c model_reasoning_effort="max" -s workspace-write -C <project.kirino> "..."` | Complex multi-part hero meshes / combat architecture |
| **Persistent (Up to 24h)** | `codex exec -m gpt-6.3-astra -c model_reasoning_effort="persistent" -s workspace-write -C <project.kirino> "..."` | Overnight 20–50+ model Blender factories & full vertical slices |
| **Interactive Persistent** | Launch `codex -m gpt-6.3-astra` and paste `/goal ...` | Live human-in-the-loop supervision with mid-run steering |

---

## 2. Staying Under the 272K Long-Context Price Cliff

GPT-6.3 Astra supports a 1.05M token window, but requests crossing **272K input tokens** double input billing across the **entire request** (`$8/$40` → `$16/$60` per 1M tokens), while cached prefix hits cost only `$0.40/M`.

**Kirino Go Optimization Rules**:
1. Keep `assets/jobs/astra_batch_3d_factory.md` **immutable** across turns — never regenerate or re-order rows mid-run so prompt caching stays hot.
2. Never paste raw `.glb` JSON dumps or giant `.toml` exports into the prompt; use `kirino inspect` (`< 1 KB`) and `kirino verify --format agent` (compact diagnostics only).
3. Batch work in **5-model checkpoints**: build 5 models → run `kirino asset audit . --strict` → commit/snapshot → continue.

---

## 3. Mitigating Hallucination & Scope Creep

Known GPT-6.3 Astra failure modes from OpenAI & independent benchmarks:
- Elevated factual hallucination rate when answering from memory without tool grounding.
- Tendency to keep editing past soft warnings or touch adjacent files outside the requested scope.

**Kirino Go Countermeasures**:
- **Pre-Run Safety Snapshot**: Always snapshot `.kirino` TOML truth before launching (`Desktop Astra Cockpit` → auto-snapshot checkbox, stored in `.kirino-workspace/snapshots/`). If an autonomous run touches unintended files, click **Rollback** to restore exact pre-run state in `< 5 ms`.
- **Hard Zero-Tolerance Exit Codes**: Always pass `--strict` to `kirino verify` and `kirino asset audit` so non-zero exit codes force Codex to repair violations immediately rather than summarizing past warnings.
- **Frozen Engine Data**: Synced `KIRINO_DB` (`kirino.db.js` / `KirinoDB.luau` / UE5 DataTables / Unity JSON) guarantees runtime game code cannot drift from compiler-verified numbers.

---

## 4. Blender 3.6 / 4.x Headless Python Invariants

```python
import bpy

# Always start from an empty scene under --factory-startup
bpy.ops.wm.read_factory_settings(use_empty=True)

# After building mesh objects, apply rotation & scale so glTF bounds match E06 max_bounds_m
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# Create named sockets for E06 required_sockets checks
empty = bpy.data.objects.new("socket_roof", None)
empty.location = (0.0, 0.0, 1.35)
bpy.context.collection.objects.link(empty)

# Export standard Y-up binary GLB 2.0 (works in Blender 3.6 and 4.x)
bpy.ops.export_scene.gltf(
    filepath=out_glb,
    export_format='GLB',
    export_yup=True,
    export_apply=True,
)
```

---

## 5. Native Video / Audio Playtest QA Checklist

Attach a 10–30s playtest recording (`captures/playtest.mp4` or `.webm`) to `--video` and require Astra to verify:
1. **Scale & Ground Contact**: No wheels/feet sinking into or floating above the floor (`Z = 0` pivot check).
2. **Socket Alignment**: Particles, headlights, weapons, and exhausts emit from exact `socket_*` positions.
3. **Silhouette & Readability**: Hero vehicle/character pops against dark backgrounds with clear rim/emissive contrast.
4. **Audio/HUD Sync**: Drift/boost/hit SFX align with visual events and HUD bars never overlap gameplay focus.
