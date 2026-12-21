# Changelog

All notable changes to RimTAE (RimworldTextureAlignEditor) are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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