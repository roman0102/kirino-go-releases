# Battle-Tested Roblox (`--!strict` Luau + Rojo + Studio MCP) Production Checklist

Read this reference before implementing gameplay systems, RemoteEvents, DataStores, or Studio MCP scene edits.

---

## 1. Server-Authoritative Anti-Cheat (Non-Negotiable on Roblox)

Roblox clients are completely untrusted — exploiters can fire any `RemoteEvent` with arbitrary arguments or modify client memory.

- **Never trust client damage, price, refund, or reward numbers**:
  - BAD: `BuyTowerRemote.OnServerEvent:Connect(function(player, towerId, clientCost) ... end)`
  - GOOD: Client sends ONLY intent (`towerId`, `slotIndex`). Server looks up authoritative cost/stats via `KirinoDB.getEntity(towerId)` and `KirinoServerGuard.getNumericField(towerId, "cost", math.huge)`!
- **Never require `KirinoServerGuard` in a `LocalScript`**:
  - `KirinoServerGuard` enforces `RunService:IsServer()` and intentionally throws on client execution.
  - Kirino Go's E05 audit (`e05_roblox_server_wiring`) flags client-side `KirinoServerGuard` usage as **FAIL**.
- **Rate-limit every `RemoteEvent`**:
  - Guard purchase/reroll/attack remotes with per-player cooldowns and validate parameter types (`typeof(towerId) == "string"` and `KirinoServerGuard.isKnownEntity(towerId)`).

---

## 2. Pure-Luau `table.freeze()` vs `HttpService:JSONDecode`

- Kirino Go exports **pure Luau tables** recursively frozen with `table.freeze()` inside `ReplicatedStorage.KirinoData.KirinoDB`.
- Benefits:
  - Zero `HttpService` dependency (works offline in Studio even when `HttpEnabled = false`).
  - Zero startup JSON parsing stall across hundreds of towers/pets/items.
  - Any accidental runtime write (`KirinoDB.Entities["tower_a"].level = 99`) immediately throws `attempt to modify a readonly table` instead of silently corrupting live servers.
- Always use `KirinoDB.ENTITY_IDS.<CONST>` instead of raw string literals so Luau `--!strict` catches typos before Playtest.

---

## 3. Rojo + Built-in Studio MCP Ownership Boundary

When combining **Rojo** with **Roblox Studio's Official Built-in MCP Server**:

| Asset / Layer | Owner | Why |
|---|---|---|
| `src/KirinoData/*.luau` | **Kirino Go -> Rojo** | Regenerated cleanly via `kirino sync-engine --engine roblox`; never hand-edited. |
| `src/server/*.server.luau`, `src/client/*.client.luau`, `src/shared/*.luau` | **IDE / AI Agent -> Rojo** | Clean Git diffs, PR review, and zero overwrite clashes. |
| `Workspace` terrain, maps, 3D models, Lighting, `StarterGui` visual polish | **Roblox Studio Built-in MCP** | Native binary instances and live 3D visual verification. |
| Live Playtest, Output console logs, Viewport screenshots | **Roblox Studio Built-in MCP** | Real client/server replication smoke test before E05 sign-off. |

- **Critical Rojo Rule (`default.project.json` overlap)**:
  - Standard `rojo init` mounts `ReplicatedStorage.Shared -> src/shared`. Kirino Go therefore mounts `ReplicatedStorage.KirinoData -> src/KirinoData` so there is ZERO path overlap.
  - Folder-per-service templates mount `ReplicatedStorage -> src/ReplicatedStorage`. Kirino Go detects that automatically and exports to `src/ReplicatedStorage/KirinoData` without double-mounting!

---

## 4. `WaitForChild("KirinoData")` & Client Replication Race

- On the client (`LocalScript`), `ReplicatedStorage` instances replicate asynchronously on join.
- Always wait safely:
  ```luau
  --!strict
  local ReplicatedStorage = game:GetService("ReplicatedStorage")
  local KirinoData = ReplicatedStorage:WaitForChild("KirinoData", 10)
  assert(KirinoData, "[KirinoGo] ReplicatedStorage.KirinoData failed to replicate — check Rojo mount!")
  local KirinoDB = require(KirinoData:WaitForChild("KirinoDB") :: ModuleScript)
  ```
- If you see `Infinite yield possible on 'ReplicatedStorage:WaitForChild("KirinoData")'` in Studio Output, Rojo is either not connected or `default.project.json` does not mount `KirinoData`.

---

## 5. Economy Anti-Dupe & DataStore Safety

- **Before writing a single line of shop/trading/salvage Luau**, model every currency sink and faucet in `mechanics/rules.toml` and pass `kirino verify --strict` (**E03 egglog proves zero positive net-gain resource loops**).
- For persistent player inventories / Robux purchases:
  - Use session-locked DataStore libraries (e.g., ProfileStore / ProfileService) so teleporting or server-hopping cannot duplicate items.
  - Always handle `MarketplaceService.ProcessReceipt` idempotently by storing processed `PurchaseId`s before returning `Enum.ProductPurchaseDecision.PurchaseGranted`.

---

## 6. Place Footprint & Live-Ops Hot-Balance Loop

- Keep `.rbxl` / `.rbxlx` place files `<= 100 MiB` (checked automatically by E05 `e05_build_size`). Upload heavy textures, meshes, and audio to Roblox Creator Hub Asset IDs instead of embedding bloated Studio Toolbox packs.
- To rebalance a broken tower or boss after launch:
  1. Edit `<project>.kirino/entities/*.toml` (or via `kirino set ... --dry-run`).
  2. Run `kirino verify --strict` (0 errors).
  3. Run `kirino sync-engine --engine roblox` -> Rojo hot-reloads `KirinoDB.luau` -> publish update in Roblox Studio!
