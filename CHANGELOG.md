# Changelog

All notable changes to RimTAE (RimworldTextureAlignEditor) are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.5.1] - 2026-12-24

Fixed **auto-load / character saves restoring unedited textures**: character saves and the hidden last-character record now store the actual layer adjustments (`size`, `tx`, `ty`, `opacity`) and the character focus (`view`, `selected`), and restore them instead of resetting every layer to its raw baseline.

### Fixed

- **Auto-load shows the modified state, not the original**: `__last__` now includes `adjustments` (`Body / Head / Hair` × views, each `{ size, tx, ty, opacity }`) and the last character `view` / `selected` layer. Editing (drag, scale, opacity, arrow keys, coordinate inputs, JSON import, reset, undo / redo) schedules a debounced (~180 ms) save into `__last__`; auto-load on startup applies those adjustments and opens the last character view / layer, then shows e.g. “已恢复上次调整 N 层”.
- **Named character saves include adjustments**: “Save current” stores the same adjustments and character focus, and “Load” restores them (9 character textures, no outfit), so loading a save no longer returns to the unedited baseline.
- **Character focus survives Outfit import**: selecting/importing the Outfit layer no longer overwrites the remembered character view / selected layer; auto-load and profile Load reopen the last viewed Body / Head / Hair layer even when an outfit was loaded later.
- Backward compatible: older records without `adjustments` still load (identity baseline and default view); once the user edits or saves again, subsequent auto-loads keep the modified state.
- Browser CDP test for v1.5.1 (20 checks): edits auto-saved into `__last__` (Head_east + Hair_east opacity), named profile stores adjustments, outfit import excluded from snapshot while character focus preserved, browser restart restores view `east` / `Head`, Head_east / Hair_east adjustments and exported JSON `changed: true`; Reset all auto-saves identity; loading the named profile restores its edited state; no runtime errors. Prior v1.5.0 regression suite (65 checks) still passes.
- `APP_VERSION`, `tools/apply_adjustments.py` `VERSION`, README and `docs/USAGE.md` bumped / updated to `1.5.1`; UI hint, help entries, toasts and save text updated.

## [1.5.0] - 2026-12-24

Added **selected-layer opacity for any layer** and **browser-local character saves** with optional startup auto-load of the last edited character (outfit excluded).

### Added

- **选中层透明度 / Selected layer opacity**: the opacity slider (`#opacityControl` / `#opacityRange`) is now shown for every loaded layer in Compose view, not only `Outfit`. Opacity is still stored per layer × view as `state.xf[k].opacity` (0–1), supports 1% steps, undo / redo, Reset layer, Reset all, modified detection, JSON import / export, PNG / ZIP export and `apply_adjustments.py`; all previews and exports apply the same alpha.
- **角色存档（角色目录） / Character saves (folder path)** card (`#characterSavesCard`): “Save current” stores the current character folder name plus an internal copy of the character textures (`Body / Head / Hair`, never `Outfit`) in the browser's IndexedDB (`rimtae_character_saves_v1`). The folder name is read from `webkitRelativePath` when loading a folder; the default save name is the folder name (editable before saving, overwrite confirmation for duplicates).
- Each save lists its name, folder name, file count and timestamp, with **Load / Rename / Delete**:
  - Load restores the 9 character textures into the editor, fills the folder / save name, updates “last edited character”, clears any currently loaded outfit, and never imports outfit textures.
  - Rename changes only the in-app display name (real folders and folder path are untouched) and syncs the hidden last-character record if it points to that save.
  - Delete removes only the in-app save record; real folders / textures are never touched, and the last-character record / currently loaded textures remain.
- **默认读取上一次编辑的角色（衣服不导入） / Auto-load last edited character on startup (no outfit)** checkbox (`#chkAutoLoadLast`): setting saved in `localStorage` (`rimtae.autoLoadLast` = `1` / `0`). On startup, when enabled and the preset matches, the editor automatically loads the last remembered character textures (`Body / Head / Hair`, no outfit) and restores the folder / save name; when disabled it starts blank.
- Hidden `__last__` IndexedDB record remembers the latest loaded / read / saved character independently of the visible save list; normal folder loads, profile loads and profile saves update it asynchronously.
- Bilingual labels, placeholders (new `data-en-placeholder` handling), dynamic profile info, toasts, confirmations, prompts and help entries for the new controls; English UI verified.
- Real-asset browser CDP test (v1.5.0, 65 checks): opacity on `Hair` / `Body` with raw / worn / main rendering changes and undo / reset; folder name capture and default save name; save contents (9 files, only Body / Head / Hair, no Outfit) and IndexedDB blob persistence; rename keeps folder path and syncs `__last__`; loading a save after an outfit was loaded excludes the outfit; delete keeps `__last__` and currently loaded textures; enabling auto-load + restarting the browser restores the 9 character textures only (outfit excluded); disabling auto-load + restarting starts blank; EN / ZH labels; no runtime errors.

### Changed

- `APP_VERSION`, `tools/apply_adjustments.py` `VERSION`, README and `docs/USAGE.md` bumped / updated to `1.5.0`; help text and worn-preview hint now say opacity can be adjusted on any layer.
- `handleFiles(fileList, opts)` accepts optional `sourceLabel / profileName / profileId / fromProfile / autoLoaded / skipRemember`, records original `File` objects in `state.sourceFiles` and the folder name in `state.sourceLabel`, and returns whether any texture was loaded.
- `applyNewPreset()` clears `state.sourceFiles` / `state.sourceLabel`; `applyLanguage()` and preset changes refresh the profile card; startup calls `initCharacterSaves()`.
- JSON schema stays `version: 1`; no change to the transform / CLI write-back semantics.

## [1.4.0] - 2026-12-23

Added an **Outfit opacity** control so clothing can be made semi-transparent without changing the whole-image transform model.

### Added

- **服饰透明度（Outfit）/ Outfit opacity** slider (`#opacityControl` / `#opacityRange`): shown in Selected layer adjustments only when the `Outfit` layer is selected in Compose view; range 0–100% in 1% steps, independent per view, with live percentage readout. Disabled while not loaded and in read-only Worn preview mode.
- Opacity is part of the per-layer transform record (`state.xf`): `getXf()` defaults to `opacity: 1`, old records are upgraded on read, undo / redo, "Reset layer" and "Reset all" include opacity, and an opacity-only change counts as modified (exports / ZIP enabled, modified dot shown).
- Rendering applies the same opacity everywhere: Compose main canvas, read-only Worn preview, right-side worn preview card, single-layer 512 preview, raw layer view and `renderLayerCanvas()` — so exported PNG and ZIP PNG have the transparency baked into the alpha channel. The geometry / hit-test bbox stays stable while fading.
- Exported / imported JSON records `opacity` (0–1, four decimals) on every entry; import validates 0–1 finite numbers (rejects booleans / out-of-range / non-numeric), defaults missing `opacity` to 1 (backward compatible with older JSON), and accepts opacity-only entries as changed.
- `tools/apply_adjustments.py` 1.4.0: reads optional `opacity`, validates 0..1, multiplies the resulting layer alpha after the transform (0 = fully transparent), treats opacity-only entries as non-no-op, prints `opacity` in logs and records it in `apply_report.json`.
- Python unit tests expanded from 14 to 18: opacity scales alpha without geometry change, opacity 0 outputs fully transparent PNG, opacity combines with resize / translate, invalid opacity values are rejected; legacy JSON without opacity stays opaque.
- Browser CDP test (real 9 character + 3 labcoat textures, 48 checks): slider visibility / disabled states, per-view values, compose / worn / raw previews changing, `renderLayerCanvas` and exported PNG / ZIP alpha = 40% (102/255), JSON `opacity: 0.4`, undo / redo / reset, JSON import 0.5, legacy JSON default 1, invalid 1.5 rejected, worn-mode disabled + hint, EN/ZH labels, no console errors.
- Docs: README (Chinese + English), `docs/USAGE.md` (Outfit opacity workflow, JSON field / model step, CLI note, report example) and screenshots updated.

### Changed

- `APP_VERSION` and `tools/apply_adjustments.py` bumped to `1.4.0`.
- JSON schema stays `version: 1` (additive optional field); `opacity: 1` keeps CLI output byte-identical to 1.3.0.

## [1.3.0] - 2026-12-22

Added a dedicated **character worn preview** so an imported outfit can be previewed worn on the character in in-game order, while keeping the transform model unchanged (whole-image uniform scale + translation only).

### Added

- Third top view **「人物着装预览」 / “Worn preview”** (`#modeSeg button[data-mode="worn"]`): a clean, read-only large composite in the main canvas. It draws `Body → Outfit → Head → Hair` in preset order with the current transform of every layer, auto-fits the character, hides guides / selection box / handles, ignores canvas drag and disables the edit toggles, layer adjustment controls, arrow-key edits and “Export selected PNG” while active; switching back to 「游戏合成 / Compose view」 restores editing with all positions unchanged.
- Always-visible right-panel card **「人物着装预览」 / “Character worn preview”** (`#wornPreviewCard`, internal 480×600 4:5 canvas `#wornPreview`): live composite of the current view, refreshed by `renderAll()` after any move / scale / view switch / language switch / import. It works with character textures + outfit, with character textures only (reminds you to import the outfit), and with outfit only (previews the outfit itself and reminds you to load the character folder).
- Checkbox **「显示衣服（Outfit）」 / “Show outfit layer”** (`#chkWornOutfit`): temporarily hides / shows the outfit layer for before / after comparison. Preview only — textures, JSON and exports are untouched; the auto-framing bbox is computed from all loaded layers (including outfit) so toggling does not make the subject jump in size. Disabled (greyed) when no outfit texture is loaded for the view.
- Auto-framing (`computeWornCrop` / `wornUnionCompBBox`): union of visible-pixel comp bboxes of all loaded layers for the view, padding `10% × max(w, h)` clamped to 18–72 raw px, expanded to the output aspect ratio (1:1 main canvas, 4:5 card), minimum crop height `0.55 × canvas`.
- Dynamic bilingual hint / status text: card hint reports view, composite order, hidden-outfit state, missing character or outfit-only cases; status line appends mode notes (`人物着装预览（只读）` / `Worn preview (read-only)` / single texture / compose view) and `syncWornUI()` keeps the card and toggle in sync. Help list and `data-en` labels cover the new mode, card and checkbox.
- Real-asset browser test (64 checks, headless Chrome CDP): mode buttons, card / toggle states, preview pixels change when coat is added / hidden / re-shown, framing stable across toggle, live update after outfit scale edit, view switching (south / east / north), read-only enforcement (pointer + arrow keys + disabled controls), outfit-only scenario, JSON export unaffected (`appVersion 1.3.0`, `OT_LabCoat_south.png` filename preserved), English UI translations.

### Changed

- `APP_VERSION` and `tools/apply_adjustments.py` bumped to `1.3.0` (CLI transformation behaviour unchanged).
- `renderAll()` now also redraws `#wornPreview` and calls `syncWornUI()`; `renderStatus()` carries the current mode note; `applyNewPreset()` resets “Show outfit layer” to checked.
- README (Chinese + English), `docs/USAGE.md` (new §1.2 worn preview), refreshed Chinese / English screenshots, repository structure diagram updated for v1.3.0.

## [1.2.1] - 2026-12-22

Synced with Overlimit Technology R128: the lab coat is no longer baked into the character textures — it is a separate equippable outer garment. No change to the editor's transform model (whole-image uniform scale + translation only).

### Changed
- Built-in `OT_OverlimitResearcher` preset: character folder `Mods/OverlimitTechnology/Textures/Things/OT/Characters/OT_OverlimitResearcher` now holds **9** textures (`Body / Head / Hair × south / east / north`); the `Outfit` layer stays as an optional 4th layer for the coat `Mods/OverlimitTechnology/Textures/Things/OT/Apparel/OT_LabCoat/OT_LabCoat_{south,east,north}.png`, loaded via **Import outfit** (or **Load folder** on the outfit folder). Exported PNGs keep the source file name (`OT_LabCoat_south.png` etc.) and can be written straight back to the outfit folder.
- Preset schema: new optional `outfitFolder` string (shown in the help panel next to `recommendedFolder`); `presets/ot-overlimit-researcher.json` and `DEFAULT_PRESET` set it to `Mods/OverlimitTechnology/Textures/Things/OT/Apparel/OT_LabCoat`.
- README (Chinese + English), `docs/USAGE.md` updated for the 9 + 3 layout; version bumped to 1.2.1 (`APP_VERSION`, `apply_adjustments.py`).

## [1.2.0] - 2026-12-22

Added the **Outfit** layer and arbitrary clothing-image import so imported outfits can be moved / scaled like any other layer. Version shown as 1.2.0.

### Added

- Built-in `OT_OverlimitResearcher` preset now has 4 layers in game render order — `Body` → `Outfit` (衣服 / Outfit) → `Head` → `Hair` — across `south` / `east` / `north` (12 textures total; Outfit optional). `Outfit` uses the same compose offset as `Body` (`[56, 120]` for all three views) and is recognized by standard `*_Outfit_south.png` file names. `presets/ot-overlimit-researcher.json` updated to match.
- New header button **「导入衣服」 / “Import outfit”** (`#outfitInput`) for clothing textures with any file name:
  - view detected from `正面 / 侧面 / 背面` or `south / east / north` / `front / side / back` aliases (also `Outfit_south`, `实验服_正面` etc.); a single file without a view token goes to the current view; a single remaining file can fill the only missing view; ambiguous multi-file selections are rejected with a toast explaining the view naming;
  - non-512×512 (including non-square) clothing images are whole-image contain-fitted and centered on the 512×512 transparent canvas — no distortion, no cropping;
  - only the Outfit layer is replaced (with confirmation if it already has position / scale adjustments); other loaded layers and their adjustments stay untouched; imported outfit is auto-selected and supports the same whole-image drag / corner handle / slider / numeric center offset / arrow keys / undo-redo / JSON / PNG / ZIP / direct-save workflow.
- `roles.outfit` in presets; `normalizePreset` falls back to layer-id aliases `outfit / clothes / clothing / apparel / coat / dress / shirt`.
- Clothing-like file names without a layer token but with a view alias (e.g. `实验服_正面.png`) are also picked up by regular folder / file loading when an Outfit layer exists; non-512 sizing is allowed for that layer.
- Exported JSON now records `"normalizeToCanvas": true` and `"sourceSize": [w, h]` on non-canvas outfit entries; `tools/apply_adjustments.py` 1.2.0 reads `normalizeToCanvas` and applies the same contain-fit normalization before the whole-image resize / translate. Reports include `"normalizeToCanvas": true/false`.
- Python unit tests expanded from 11 to 14: Outfit layer entry is applied; non-canvas source with `normalizeToCanvas: true` is contain-fitted and then scaled / translated; non-canvas source without the flag still fails cleanly.
- Docs: README (Chinese + English) and `docs/USAGE.md` updated for the Outfit layer, Import outfit workflow, JSON fields, preset roles and CLI normalization.

### Changed

- `APP_VERSION` and `tools/apply_adjustments.py` version bumped to `1.2.0`.
- Built-in preset comment / status counts now reflect 4 layers × 3 views = 12 textures; empty-hint naming list and help section mention `Outfit` and “导入衣服 / Import outfit”.
- Built-in UI status texts, help text and toasts for import (normalized count, duplicate views, unresolved views) are bilingual.

## [1.1.0] - 2026-12-21

Project officially renamed to **RimTAE (RimworldTextureAlignEditor)** and made bilingual (Chinese / English).

### Added

- Top-right `Language: ZH / EN` switch in the editor header. Switching translates the entire UI: header buttons and tooltips, empty-state hint, mode tabs, checkboxes, adjustment panel, export / preview panel, preset panel, help section, canvas reference-guide labels and boundary labels, status line, tab labels (`Front / Side / Back`, `Body / Head / Hair` or custom preset labels), toasts, confirm dialogs and validation errors. The choice is remembered in `localStorage` (`rimtae.lang`) and defaults to Chinese.
- Optional English fields in presets: `titleEn`, `subtitleEn`, and `labelEn` on views / layers. Missing fields fall back to the Chinese label/title/subtitle. The built-in `OT_OverlimitResearcher` preset now ships with bilingual labels.
- `Language: ZH / EN` documentation in `README.md` (Chinese first, English after) and `docs/USAGE.md`; refreshed `docs/screenshot.png` and added `docs/screenshot_en.png`.

### Changed

- Project / product name is now **RimTAE (RimworldTextureAlignEditor)** everywhere (README, index title, docs, preset title, bundle README, CLI docstring and report `tool` strings).
- Exported adjustment JSON now records `"tool": "RimTAE (RimworldTextureAlignEditor)"` and `"appVersion": "1.1.0"` (older JSON files remain fully importable).
- CLI `tools/apply_adjustments.py` bumped to `1.1.0` and rebranded (`RimTAE apply_adjustments.py`); transformation behaviour unchanged.
- README reorganized with all Chinese content first and the English section at the end.

## [1.0.0] - 2026-12-21

First standalone, portable release.

### Added

- Single-file, offline-ready web editor (`index.html`) with no CDN, fonts, build step or server requirement.
- Project presets: built-in `OT_OverlimitResearcher` preset, custom canvas size / views / layers / compose offsets / filename patterns, preset import, export and reset.
- Folder loading (`webkitdirectory`) with nested `backup_*`, `.git`, `__MACOSX` and AppleDouble filtering; multi-file loading; image formats PNG / WebP / JPEG (output is always PNG).
- Whole-image-only editing: drag a layer to translate, drag the corner handle or scale slider to scale uniformly, numeric center offsets, arrow-key nudging, undo / redo, per-layer reset, compose / raw views, 512×512 preview.
- Adjustment JSON import (including the earlier single-preset export format) and export with `appVersion`, `presetId`, `file` / `loadedName`, scale, `tx` / `ty` and logical center shifts.
- Export current PNG, export all changed PNGs, and a dependency-free client-side "修改包 ZIP" (changed textures + adjustment JSON + bilingual README).
- Direct save to the texture folder on Chromium browsers via File System Access API, with automatic `backup_YYYYMMDD_HHMMSS[_n]` backup and baseline reset after writing; automatic ZIP fallback on browsers without directory access.
- Cross-platform write-back CLI `tools/apply_adjustments.py` (Python 3.8+, Pillow) with non-destructive `--out` candidate mode, in-place `--write` mode, automatic backup, atomic writes, dimension validation, `apply_report.json`, and legacy JSON compatibility.
- Unit tests (`tools/test_apply_adjustments.py`) and a GitHub Actions workflow running on Windows, macOS and Linux.
- Example adjustment JSON from a real project session in `examples/`.
- Documentation: README (Chinese + English), `docs/USAGE.md`, preset file in `presets/`, MIT license.

### Fixed

- Clearing all textures / restoring a preset now brings the empty-state hint back.
- `blobToBytes` fallback via `FileReader` for browsers without `Blob.arrayBuffer()`.
- Direct-save baseline now resets to the written textures so subsequent saves or JSON exports are not applied twice.
- CLI rejects `--backup-dir` equal to the texture folder and `--out` equal to the texture folder.