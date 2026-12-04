# UE 5.x × Kirino Go Production Field Manual (Battle-Tested Pitfalls & Rules)

Distilled directly from shipping **《圣徽谷：二十面誓约》（Crestfall: Oath of the d20）** on **UE 5.8 Win64 Shipping** with **Kirino Go E05 15/15 PASS** (0 WARN, 0 FAIL, 47/47 runtime assets loaded cleanly).

---

## 1. Headless `-NullRHI` DataTable Import (UE 5.4 – 5.8)

- **Pitfall**: Calling `unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks()` with CSV/JSON DataTables in UE 5.8 headless mode (`-NullRHI -unattended`) can fail with Slate/GUI assertions or empty row struct bindings.
- **Kirino Go Fix**: Always execute the `Scripts/kirino_ue5_sync.py` emitted by **Kirino Go >= v0.4.0** (uses native `unreal.DataTableFactory()` + `unreal.DataTableFunctionLibrary.fill_data_table_from_json_file()`).
- **Order matters**: Compile your UE5 C++ module (containing `Source/<Module>/KirinoGeneratedTypes.h`) **before** executing `Scripts/kirino_ue5_sync.py`, so `FKirinoEntityRow` / `FKirinoStoryNodeRow` / `FKirinoElementRelationRow` / `FKirinoMechanicRow` are registered in reflection.

```bash
# Example headless batch DataTable import on Windows:
"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" \
  "D:\ue5\MyGame\MyGame.uproject" \
  -ExecutePythonScript="D:\ue5\MyGame\Scripts\kirino_ue5_sync.py" \
  -NullRHI -unattended -nop4 -nosplash
```

---

## 2. Dynamic Runtime Assets Missing in Packaged `.pak` (`DirectoriesToAlwaysCook`)

- **Pitfall**: Assets loaded via runtime `FSoftObjectPath` / `LoadObject<UTexture2D>()` / `LoadObject<UDataTable>()` (such as character portraits, spell card illustrations, fonts, and audio cues) are NOT referenced statically by a `.umap` level — so UE5 Cook silently drops them, causing white boxes or silent audio in standalone Shipping builds.
- **Rule**: Verify `Config/DefaultGame.ini` under `[/Script/UnrealEd.ProjectPackagingSettings]` includes every dynamic folder:
  - `+DirectoriesToAlwaysCook=(Path="/Game/KirinoData")`
  - `+DirectoriesToAlwaysCook=(Path="/Game/Portraits")`
  - `+DirectoriesToAlwaysCook=(Path="/Game/Cards")`
  - `+DirectoriesToAlwaysCook=(Path="/Game/Characters")`
  - `+DirectoriesToAlwaysCook=(Path="/Game/Enemies")`
  - `+DirectoriesToAlwaysCook=(Path="/Game/Audio")`
  - `+DirectoriesToAlwaysCook=(Path="/Game/Fonts")`
- Kirino Go `sync-engine --engine unreal5` patches these idempotently, and `audit-engine` verifies them automatically.

---

## 3. De-Spreadsheet Player HUD ("去数据地狱" Presentation Rule)

- **Core Principle**: **Kirino Go guarantees strict backend rule accuracy; your UE5 frontend should NEVER dump a spreadsheet on the player.**
- **Concrete Checklist**:
  1. **Plain-Language Default Cards**: Show clear player intent first (e.g., *"Radiant bolt · heavy single-target strike + advantage on next hit"*), and tuck exact D&D / formula notation (`1d20 + 6 vs AC · 4d6 Radiant`) behind an opt-in **Detailed Rules / 详细骰式** toggle.
  2. **Collapsible Combat / Dice Log**: Collapse roll transcripts by default into a compact pill/drawer; expand on click or hover.
  3. **Minimal Unit Nameplates & Floating Numbers**: Show Name + clean HP bar + critical status icons on the board; hide secondary stats (AC, resistances, raw modifiers) inside unit hover tooltips.
  4. **Atmospheric Overlays Over Text Walls**: Use crisp Cut-Ins (e.g., Natural 20 burst), landmark hover tooltips, and audio feedback instead of multi-paragraph modal alerts.

---

## 4. Transparent Character Portraits & Zero Green-Screen Fringe

- **Pitfall**: AI-generated or keyed character portraits imported with opaque backgrounds or leftover `#00FF00` halo pixels look amateurish against 3D battlefields.
- **Rule**:
  - Run chroma-key matting + alpha-edge despill before importing PNGs into `/Game/Portraits`.
  - Verify `100%` of combat units (heroes + allies + enemies + bosses) have dedicated transparent portraits — zero placeholder silhouettes.
  - Set UE5 Texture Group to `UI`, Compression to `UserInterface2D (RGBA)`, and `MipGenSettings = NoMipmaps` for crisp 1080p/4K HUD rendering.

---

## 5. 3D Dice / Physics Visual Calibration (If Using 3D d20 / Dice)

- **Pitfall**: Rolling a 3D icosahedron with pure physics and reading an arbitrary face often disagrees with the authoritative backend roll result, or shows the winning face tilted away from the camera.
- **Rule**: Compute the authoritative roll in C++ from Kirino Go rules, align the target face normal directly toward the camera quaternion on settle, and run a 50-roll automated regression verifying 50/50 exact face-to-number match (especially Natural 20 & Natural 1).

---

## 6. UE Shipping Zero-Log Behavior & Project Runtime Manifest Log

- **Pitfall**: Precompiled UE5 **Shipping** builds strip standard `UE_LOG` output (`Saved/Logs` stays empty). Without your own startup asset check, you cannot prove `0` missing cooked assets in the final `.exe`.
- **Rule**:
  - At game startup (or smoke-test boot), verify every critical runtime asset path (`DT_Kirino*`, portraits, spell cards, fonts, BGM/SFX) via `StaticLoadObject` / `TryLoad()`.
  - Write a clean `<Game>-Play.log` next to the Shipping executable logging total verified assets and `Failed to load: 0` (or exact missing `/Game/...` paths).
  - Pass `--build-dir <ShippingOutputFolder>` to `kirino audit-engine`: Kirino Go's E05 Phase 3 automatically scans your `.log` for `/Game/KirinoData`, `/Game/Portraits`, `/Game/Cards`, `/Game/Audio`, and `/Game/Fonts` failures!

---

## 7. Standalone Shipping Handoff Checklist

Before sharing your Win64 ZIP with playtesters or players:
- [ ] `kirino verify <proj.kirino> --strict` -> `0 errors`
- [ ] `RunUAT BuildCookRun -clientconfig=Shipping -pak -compressed -stage -archive` succeeds with 0 cook errors
- [ ] Run the **packaged standalone `.exe`** (never just PIE!) through: Title -> Core Loop -> Save -> Quit -> Reopen -> Load Save -> Ending -> Quit
- [ ] Verify pure mouse controls, `F11` / `Alt+Enter` fullscreen toggle, audio mute/unmute, and bundled fonts/licenses
- [ ] Run `kirino audit-engine <proj.kirino> --ue5 <Game.uproject> --build-dir <Win64Dir>` -> **0 FAIL**
