#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply a RimTAE (RimworldTextureAlignEditor) adjustment JSON to a folder of texture PNGs.

Cross-platform: Windows, macOS and Linux. Requires Python 3.8+ and Pillow.

Transform model (one entry per changed layer, all values in raw pixels):
  size     The whole source image (canvas x canvas) is uniformly resized to
           size x size using premultiplied-alpha LANCZOS resampling.
  tx, ty   Top-left corner of the resized image inside a transparent
           canvas x canvas canvas. Parts outside the canvas are clipped.
  opacity  Optional 0..1 multiplier applied to the resulting layer alpha
           after the whole-image transform (1 or missing = unchanged).
Only the whole image is scaled/translated; no local deformation is performed.

Examples:
  # 1) Non-destructive: write changed PNGs and a report to a candidate folder
  python tools/apply_adjustments.py texture_adjust_xxx.json --textures ./textures --out ./candidates

  # 2) In-place: back up originals, then overwrite the textures in --textures
  python tools/apply_adjustments.py texture_adjust_xxx.json --textures ./textures --write

  # 3) In-place with a specific backup folder
  python tools/apply_adjustments.py texture_adjust_xxx.json --textures ./textures --write --backup-dir ./my_backup
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from PIL import Image
except ImportError:  # pragma: no cover - depends on user environment
    sys.stderr.write("Error: Pillow is required. Install it with:\n  python -m pip install pillow\n")
    sys.exit(2)

VERSION = "1.4.0"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_basename(value: Any) -> Optional[str]:
    """Return a filename without directory components (accepts / and \\)."""
    if not isinstance(value, str):
        return None
    cleaned = value.replace("\\", "/").split("/")[-1].strip()
    if cleaned in ("", ".", ".."):
        return None
    return cleaned


def lanczos_filter():
    resampling = getattr(Image, "Resampling", Image)
    return resampling.LANCZOS


def blit_clipped(canvas_img: Image.Image, src_img: Image.Image, tx: int, ty: int) -> None:
    """alpha_composite src onto canvas at integer (tx, ty), clipping negative/overflow edges."""
    sx0 = max(0, -tx)
    sy0 = max(0, -ty)
    dx = max(0, tx)
    dy = max(0, ty)
    w = min(src_img.width - sx0, canvas_img.width - dx)
    h = min(src_img.height - sy0, canvas_img.height - dy)
    if w <= 0 or h <= 0:
        return
    if sx0 or sy0 or w != src_img.width or h != src_img.height:
        src_img = src_img.crop((sx0, sy0, sx0 + w, sy0 + h))
    canvas_img.alpha_composite(src_img, (dx, dy))


def normalize_to_canvas(base: Image.Image, canvas: int) -> Image.Image:
    """Fit a whole non-canvas image proportionally (contain) and center it on a transparent canvas.

    Used for imported outfit textures whose source file is not canvas x canvas. Matches the
    browser editor: no distortion, no cropping, transparent padding on the shorter axis.
    """
    w, h = base.size
    if (w, h) == (canvas, canvas):
        return base
    scale = min(canvas / float(w), canvas / float(h))
    dw = max(1, int(round(w * scale)))
    dh = max(1, int(round(h * scale)))
    resized = base.convert("RGBa").resize((dw, dh), lanczos_filter()).convert("RGBA")
    out = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    out.alpha_composite(resized, ((canvas - dw) // 2, (canvas - dh) // 2))
    return out


def apply_transform(
    src_path: Path,
    canvas: int,
    size: int,
    tx: int,
    ty: int,
    normalize: bool = False,
    opacity: float = 1.0,
) -> Image.Image:
    with Image.open(src_path) as im:
        base = im.convert("RGBA")
    if base.size != (canvas, canvas):
        if normalize:
            base = normalize_to_canvas(base, canvas)
        else:
            raise ValueError(
                "source texture is %dx%d, expected %dx%d: %s"
                % (base.width, base.height, canvas, canvas, src_path)
            )
    if size == canvas:
        small = base
    else:
        # Premultiplied-alpha LANCZOS avoids dark/white fringes around transparent edges.
        small = base.convert("RGBa").resize((size, size), lanczos_filter()).convert("RGBA")
    out = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    blit_clipped(out, small, tx, ty)
    if opacity < 1.0:
        if opacity <= 0.0:
            out.putalpha(Image.new("L", out.size, 0))
        else:
            out.putalpha(out.getchannel("A").point(lambda v: int(round(v * opacity))))
    return out


def resolve_source(entry: Dict[str, Any], textures_dir: Path) -> Path:
    candidates: List[str] = []
    for key in ("loadedName", "file"):
        base = safe_basename(entry.get(key))
        if base and base not in candidates:
            candidates.append(base)
    for name in candidates:
        p = textures_dir / name
        if p.is_file():
            return p
    # Allow a JSON exported for PNG output to resolve a source saved as JPG/WebP.
    for name in candidates:
        alt = Path(name).with_suffix(".png").name
        p = textures_dir / alt
        if p.is_file():
            return p
    tried = ", ".join(candidates) if candidates else "(no loadedName/file fields)"
    raise FileNotFoundError("source texture not found in %s: tried %s" % (textures_dir, tried))


def output_name_for(src_path: Path, entry: Dict[str, Any]) -> str:
    base = safe_basename(entry.get("file")) or (src_path.stem + ".png")
    if not base.lower().endswith(".png"):
        base = Path(base).stem + ".png"
    return base


def parse_int(value: Any, label: str) -> int:
    if isinstance(value, bool):
        raise ValueError("%s must be an integer, got boolean" % label)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        if text and (text.isdigit() or (text.startswith("-") and text[1:].isdigit())):
            return int(text)
    raise ValueError("%s must be an integer, got %r" % (label, value))


def parse_opacity(value: Any, label: str) -> float:
    if value is None:
        return 1.0
    if isinstance(value, bool):
        raise ValueError("%s must be a number between 0 and 1, got boolean" % label)
    try:
        opacity = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number between 0 and 1, got %r" % (label, value))
    if not math.isfinite(opacity) or opacity < 0.0 or opacity > 1.0:
        raise ValueError("%s=%r is outside the supported range 0..1" % (label, value))
    return opacity


def collect_tasks(data: Any, textures_dir: Path) -> Tuple[int, List[Dict[str, Any]]]:
    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")
    views = data.get("views")
    if not isinstance(views, dict):
        raise ValueError("JSON is missing the 'views' object (not a RimTAE export?)")
    canvas = parse_int(data.get("canvas", 512), "canvas")
    if canvas < 16 or canvas > 8192:
        raise ValueError("unsupported canvas size: %d" % canvas)

    tasks: List[Dict[str, Any]] = []
    seen_sources = set()
    seen_outputs = set()
    for view, view_entries in views.items():
        if not isinstance(view_entries, dict):
            continue
        for layer, entry in view_entries.items():
            if not isinstance(entry, dict):
                continue
            label = "%s.%s" % (view, layer)
            if not bool(entry.get("changed")):
                continue
            size = parse_int(entry.get("size", canvas), label + ".size")
            tx = parse_int(entry.get("tx", 0), label + ".tx")
            ty = parse_int(entry.get("ty", 0), label + ".ty")
            opacity = parse_opacity(entry.get("opacity"), label + ".opacity")
            if size == canvas and tx == 0 and ty == 0 and opacity == 1.0:
                print("SKIP no-op changed layer %s (size=%d tx=0 ty=0 opacity=1)" % (label, size))
                continue
            if size < 1 or size > canvas * 4:
                raise ValueError("%s.size=%d is out of the supported range 1..%d" % (label, size, canvas * 4))
            normalize = bool(entry.get("normalizeToCanvas"))
            src_path = resolve_source(entry, textures_dir)
            out_name = output_name_for(src_path, entry)
            if str(src_path).lower() in seen_sources:
                raise ValueError("multiple entries resolve to the same source file: %s" % src_path.name)
            if out_name.lower() in seen_outputs:
                raise ValueError("multiple entries resolve to the same output file name: %s" % out_name)
            seen_sources.add(str(src_path).lower())
            seen_outputs.add(out_name.lower())
            tasks.append({
                "view": view,
                "layer": layer,
                "canvas": canvas,
                "size": size,
                "tx": tx,
                "ty": ty,
                "opacity": opacity,
                "source": src_path,
                "outputName": out_name,
                "normalize": normalize,
            })
    return canvas, tasks


def unique_dir(parent: Path, stem: str) -> Path:
    for i in range(200):
        name = stem if i == 0 else "%s_%d" % (stem, i)
        candidate = parent / name
        if not candidate.exists():
            return candidate
    raise RuntimeError("could not allocate a unique directory name under %s" % parent)


def atomic_save_png(img: Image.Image, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp_apply")
    try:
        img.save(tmp, format="PNG")
        os.replace(tmp, target)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def write_report(report_path: Path, report: List[Dict[str, Any]], meta: Dict[str, Any]) -> None:
    payload = dict(meta)
    payload["results"] = report
    with report_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="apply_adjustments.py",
        description="Apply RimTAE JSON adjustments to texture PNGs (whole-image uniform scale + translate).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python tools/apply_adjustments.py texture_adjust.json --textures ./textures --out ./candidates\n"
            "  python tools/apply_adjustments.py texture_adjust.json --textures ./textures --write\n"
            "  python tools/apply_adjustments.py texture_adjust.json --textures ./textures --write --backup-dir ./backup\n"
        ),
    )
    p.add_argument("json_path", help="adjustment JSON exported by index.html")
    p.add_argument("--textures", required=True, help="folder containing the original texture PNGs")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--out", help="non-destructive mode: write changed PNGs + apply_report.json into this folder (default: ./applied_textures)")
    mode.add_argument("--write", action="store_true", help="in-place mode: back up originals, then overwrite textures inside --textures")
    p.add_argument("--backup-dir", help="backup folder for --write (default: <textures>/backup_YYYYMMDD_HHMMSS_xxx)")
    p.add_argument("--version", action="version", version="RimTAE apply_adjustments " + VERSION)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    json_path = Path(args.json_path).expanduser().resolve()
    if not json_path.is_file():
        parser.error("JSON file not found: %s" % json_path)
    textures_dir = Path(args.textures).expanduser().resolve()
    if not textures_dir.is_dir():
        parser.error("texture folder not found: %s" % textures_dir)

    try:
        with json_path.open("r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        parser.error("cannot read JSON %s: %s" % (json_path, exc))

    try:
        canvas, tasks = collect_tasks(data, textures_dir)
    except (ValueError, FileNotFoundError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1

    print("JSON: %s" % json_path)
    print("Textures: %s" % textures_dir)
    print("Canvas: %d x %d" % (canvas, canvas))
    if not tasks:
        print("No changed layers to apply. Nothing written.")
        return 0

    results: List[Dict[str, Any]] = []
    now = datetime.now()
    stamp = now.strftime("%Y%m%d_%H%M%S")

    try:
        if args.write:
            if args.backup_dir:
                backup_dir = Path(args.backup_dir).expanduser().resolve()
                if backup_dir == textures_dir:
                    print("ERROR: --backup-dir must differ from --textures.", file=sys.stderr)
                    return 1
                backup_dir.mkdir(parents=True, exist_ok=True)
            else:
                backup_dir = unique_dir(textures_dir, "backup_" + stamp)
                backup_dir.mkdir(parents=True, exist_ok=False)

            # Back up every affected original (and any existing output target with a different name)
            # before touching any file in the texture folder.
            backup_plan: List[Tuple[Path, Path]] = []
            seen_backup_names = set()
            for task in tasks:
                src: Path = task["source"]
                target = textures_dir / task["outputName"]
                for p in ([src, target] if target != src else [src]):
                    if p.is_file() and p.name.lower() not in seen_backup_names:
                        backup_plan.append((p, backup_dir / p.name))
                        seen_backup_names.add(p.name.lower())
            for src_file, backup_file in backup_plan:
                shutil.copy2(src_file, backup_file)

            for task in tasks:
                src = task["source"]
                target = textures_dir / task["outputName"]
                before_sha = sha256_file(src)
                img = apply_transform(src, task["canvas"], task["size"], task["tx"], task["ty"], task["normalize"], task["opacity"])
                atomic_save_png(img, target)
                after_sha = sha256_file(target)
                backup_file = backup_dir / src.name if (backup_dir / src.name).is_file() else None
                results.append({
                    "view": task["view"],
                    "layer": task["layer"],
                    "size": task["size"],
                    "tx": task["tx"],
                    "ty": task["ty"],
                    "opacity": task["opacity"],
                    "normalizeToCanvas": task["normalize"],
                    "source": str(src),
                    "output": str(target),
                    "sourceSha256": before_sha,
                    "outputSha256": after_sha,
                    "backup": str(backup_file) if backup_file else None,
                    "writtenInPlace": True,
                })
                print("APPLIED %s.%s size=%d tx=%d ty=%d opacity=%g -> %s [written]"
                      % (task["view"], task["layer"], task["size"], task["tx"], task["ty"], task["opacity"], target))

            report_path = backup_dir / "apply_report.json"
            meta = {
                "tool": "RimTAE apply_adjustments.py",
                "version": VERSION,
                "appliedAt": now.isoformat(timespec="seconds"),
                "jsonPath": str(json_path),
                "texturesDir": str(textures_dir),
                "mode": "write",
                "backupDir": str(backup_dir),
                "canvas": canvas,
            }
            write_report(report_path, results, meta)
            print("Backup: %s" % backup_dir)
            print("Report: %s" % report_path)
        else:
            out_dir = Path(args.out).expanduser().resolve() if args.out else (Path.cwd() / "applied_textures").resolve()
            if out_dir == textures_dir:
                print("ERROR: --out must differ from --textures; use --write to overwrite in place.", file=sys.stderr)
                return 1
            out_dir.mkdir(parents=True, exist_ok=True)
            for task in tasks:
                src = task["source"]
                target = out_dir / task["outputName"]
                before_sha = sha256_file(src)
                img = apply_transform(src, task["canvas"], task["size"], task["tx"], task["ty"], task["normalize"], task["opacity"])
                atomic_save_png(img, target)
                after_sha = sha256_file(target)
                results.append({
                    "view": task["view"],
                    "layer": task["layer"],
                    "size": task["size"],
                    "tx": task["tx"],
                    "ty": task["ty"],
                    "opacity": task["opacity"],
                    "normalizeToCanvas": task["normalize"],
                    "source": str(src),
                    "output": str(target),
                    "sourceSha256": before_sha,
                    "outputSha256": after_sha,
                    "writtenInPlace": False,
                })
                print("APPLIED %s.%s size=%d tx=%d ty=%d opacity=%g -> %s [candidate]"
                      % (task["view"], task["layer"], task["size"], task["tx"], task["ty"], task["opacity"], target))
            report_path = out_dir / "apply_report.json"
            meta = {
                "tool": "RimTAE apply_adjustments.py",
                "version": VERSION,
                "appliedAt": now.isoformat(timespec="seconds"),
                "jsonPath": str(json_path),
                "texturesDir": str(textures_dir),
                "mode": "candidate",
                "outputDir": str(out_dir),
                "canvas": canvas,
            }
            write_report(report_path, results, meta)
            print("Candidate folder: %s" % out_dir)
            print("Report: %s" % report_path)
    except (OSError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1

    print("DONE: %d layer(s) applied." % len(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())