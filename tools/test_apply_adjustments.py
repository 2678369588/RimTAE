# -*- coding: utf-8 -*-
"""Cross-platform unit tests for tools/apply_adjustments.py.

Run from the repository root:
    python -m unittest discover -s tools -v
Requires only Python 3.8+ and Pillow; no project assets are needed.
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import apply_adjustments as mod  # noqa: E402


def make_texture(path: Path, canvas: int = 64) -> None:
    """Two tiny opaque blobs near opposite corners (transparent centre)."""
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    px = img.load()
    for x0, y0 in ((canvas // 8, canvas // 8), (canvas - canvas // 8 - 4, canvas - canvas // 8 - 4)):
        for y in range(y0, y0 + 4):
            for x in range(x0, x0 + 4):
                px[x, y] = (220, 40, 30, 255)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


def alpha_bbox(img: Image.Image, threshold: int = 8):
    a = img.convert("RGBA").getchannel("A")
    mask = a.point(lambda v: 255 if v > threshold else 0)
    return mask.getbbox()


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = mod.main(argv)
    return code, out.getvalue(), err.getvalue()


class ApplyAdjustmentsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="tae_test_"))
        self.tex = self.tmp / "textures"
        make_texture(self.tex / "Hair_south.png", 64)
        make_texture(self.tex / "Body_south.png", 64)
        make_texture(self.tex / "Head_south.png", 64)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_json(self, data, name="adjust.json"):
        p = self.tmp / name
        p.write_text(json.dumps(data), encoding="utf-8")
        return str(p)

    def base_json(self, **hair):
        entry = {"file": "Hair_south.png", "loadedName": "Hair_south.png", "changed": True,
                 "size": 32, "tx": 10, "ty": 12}
        entry.update(hair)
        return {
            "canvas": 64,
            "views": {
                "south": {
                    "Hair": entry,
                    "Body": {"file": "Body_south.png", "loadedName": "Body_south.png", "changed": False, "size": 64, "tx": 0, "ty": 0},
                }
            },
        }

    def test_transform_is_whole_image_uniform_scale_and_translate(self):
        src = self.tex / "Hair_south.png"
        out = mod.apply_transform(src, canvas=64, size=32, tx=10, ty=12)
        self.assertEqual(out.size, (64, 64))
        self.assertEqual(out.mode, "RGBA")
        bb = alpha_bbox(out)
        self.assertIsNotNone(bb)
        # Source blobs: (8..11, 8..11) and (52..55, 52..55).
        # Scaled 0.5 + shifted (10,12): first blob -> ~(14..16, 16..18), second -> ~(36..38, 38..40).
        self.assertAlmostEqual(bb[0], 14, delta=1)
        self.assertAlmostEqual(bb[1], 16, delta=1)
        self.assertAlmostEqual(bb[2] - bb[0], bb[3] - bb[1], delta=2)
        # Content outside the source box is never invented.
        self.assertLessEqual(bb[2], 39)
        self.assertLessEqual(bb[3], 41)

    def test_negative_offset_clips_without_error(self):
        img = mod.apply_transform(self.tex / "Hair_south.png", canvas=64, size=48, tx=-10, ty=-10)
        self.assertEqual(img.size, (64, 64))
        self.assertIsNotNone(alpha_bbox(img))

    def test_candidate_mode_non_destructive(self):
        j = self.write_json(self.base_json())
        out_dir = self.tmp / "candidates"
        before = (self.tex / "Hair_south.png").read_bytes()
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        self.assertTrue((out_dir / "Hair_south.png").is_file())
        self.assertFalse((out_dir / "Body_south.png").exists())
        self.assertEqual((self.tex / "Hair_south.png").read_bytes(), before)
        report = json.loads((out_dir / "apply_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["mode"], "candidate")
        self.assertEqual(len(report["results"]), 1)
        self.assertEqual(report["results"][0]["view"], "south")
        self.assertEqual(report["results"][0]["layer"], "Hair")
        self.assertFalse(report["results"][0]["writtenInPlace"])

    def test_write_mode_backs_up_then_overwrites(self):
        j = self.write_json(self.base_json())
        before = (self.tex / "Hair_south.png").read_bytes()
        before_body = (self.tex / "Body_south.png").read_bytes()
        code, out, err = run_main([j, "--textures", str(self.tex), "--write"])
        self.assertEqual(code, 0, err)
        backups = sorted(self.tex.glob("backup_*"))
        self.assertEqual(len(backups), 1)
        backup = backups[0]
        self.assertEqual((backup / "Hair_south.png").read_bytes(), before)
        self.assertTrue((backup / "apply_report.json").is_file())
        self.assertNotEqual((self.tex / "Hair_south.png").read_bytes(), before)
        self.assertEqual((self.tex / "Body_south.png").read_bytes(), before_body)
        report = json.loads((backup / "apply_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["mode"], "write")
        self.assertTrue(report["results"][0]["writtenInPlace"])
        self.assertTrue(report["results"][0]["backup"].endswith("Hair_south.png"))

    def test_custom_backup_dir(self):
        j = self.write_json(self.base_json())
        bdir = self.tmp / "my_backup"
        code, out, err = run_main([j, "--textures", str(self.tex), "--write", "--backup-dir", str(bdir)])
        self.assertEqual(code, 0, err)
        self.assertTrue((bdir / "Hair_south.png").is_file())
        self.assertTrue((bdir / "apply_report.json").is_file())

    def test_rejects_backup_dir_equal_to_textures(self):
        j = self.write_json(self.base_json())
        code, out, err = run_main([j, "--textures", str(self.tex), "--write", "--backup-dir", str(self.tex)])
        self.assertNotEqual(code, 0)
        self.assertIn("--backup-dir", err)

    def test_rejects_out_equal_textures(self):
        j = self.write_json(self.base_json())
        before = (self.tex / "Hair_south.png").read_bytes()
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(self.tex)])
        self.assertNotEqual(code, 0)
        self.assertIn("--out", err)
        self.assertEqual((self.tex / "Hair_south.png").read_bytes(), before)

    def test_legacy_minimal_json_without_app_metadata(self):
        j = self.write_json({
            "canvas": 64,
            "views": {"south": {"Hair": {"changed": True, "file": "Hair_south.png", "size": 32, "tx": 0, "ty": 0}}},
        })
        out_dir = self.tmp / "legacy_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        self.assertTrue((out_dir / "Hair_south.png").is_file())
        with Image.open(out_dir / "Hair_south.png") as im:
            legacy_alpha = im.convert("RGBA").getchannel("A").getextrema()
        self.assertGreaterEqual(legacy_alpha[1], 200, "legacy JSON without opacity stays opaque")

    def test_opacity_scales_alpha_even_without_geometry_change(self):
        make_texture(self.tex / "Outfit_south.png", 64)
        data = self.base_json()
        data["views"]["south"]["Outfit"] = {
            "file": "Outfit_south.png", "loadedName": "Outfit_south.png",
            "changed": True, "size": 64, "tx": 0, "ty": 0, "opacity": 0.5,
        }
        j = self.write_json(data)
        out_dir = self.tmp / "opacity_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        out_path = out_dir / "Outfit_south.png"
        self.assertTrue(out_path.is_file())
        with Image.open(out_path) as im:
            rgba = im.convert("RGBA")
            self.assertEqual(rgba.getchannel("A").getextrema(), (0, 128))
            self.assertEqual(rgba.getpixel((8, 8)), (220, 40, 30, 128))
        report = json.loads((out_dir / "apply_report.json").read_text(encoding="utf-8"))
        outfit = [r for r in report["results"] if r["layer"] == "Outfit"][0]
        self.assertEqual((outfit["size"], outfit["tx"], outfit["ty"], outfit["opacity"]), (64, 0, 0, 0.5))

    def test_opacity_zero_outputs_fully_transparent_png(self):
        make_texture(self.tex / "Outfit_south.png", 64)
        data = self.base_json()
        data["views"]["south"]["Outfit"] = {
            "file": "Outfit_south.png", "loadedName": "Outfit_south.png",
            "changed": True, "size": 64, "tx": 0, "ty": 0, "opacity": 0,
        }
        j = self.write_json(data)
        out_dir = self.tmp / "opacity_zero_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        with Image.open(out_dir / "Outfit_south.png") as im:
            self.assertEqual(im.convert("RGBA").getchannel("A").getextrema(), (0, 0))

    def test_opacity_combines_with_resize_and_translate(self):
        make_texture(self.tex / "Outfit_south.png", 64)
        data = self.base_json()
        data["views"]["south"]["Outfit"] = {
            "file": "Outfit_south.png", "loadedName": "Outfit_south.png",
            "changed": True, "size": 32, "tx": 10, "ty": 12, "opacity": 0.25,
        }
        j = self.write_json(data)
        out_dir = self.tmp / "opacity_geom_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        with Image.open(out_dir / "Outfit_south.png") as im:
            rgba = im.convert("RGBA")
            opacity_alpha = rgba.getchannel("A").getextrema()
        opaque = mod.apply_transform(self.tex / "Outfit_south.png", 64, 32, 10, 12, opacity=1.0)
        opaque_max = opaque.getchannel("A").getextrema()[1]
        self.assertEqual(opacity_alpha, (0, int(round(opaque_max * 0.25))))
        report = json.loads((out_dir / "apply_report.json").read_text(encoding="utf-8"))
        outfit = [r for r in report["results"] if r["layer"] == "Outfit"][0]
        self.assertEqual((outfit["size"], outfit["tx"], outfit["ty"], outfit["opacity"]), (32, 10, 12, 0.25))

    def test_rejects_invalid_opacity(self):
        make_texture(self.tex / "Outfit_south.png", 64)
        for bad in (1.5, -0.1, "half", True):
            data = self.base_json()
            data["views"]["south"]["Outfit"] = {
                "file": "Outfit_south.png", "loadedName": "Outfit_south.png",
                "changed": True, "size": 64, "tx": 0, "ty": 0, "opacity": bad,
            }
            j = self.write_json(data, name="bad_opacity.json")
            out_dir = self.tmp / ("bad_opacity_" + str(abs(hash(repr(bad)))))
            code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
            self.assertNotEqual(code, 0)
            self.assertIn("opacity", err)
            self.assertFalse(out_dir.exists() and any(out_dir.iterdir()))

    def test_jpeg_source_outputs_png_with_same_base_name(self):
        # Loaded file is a .jpg; output must become Hair_south.png in PNG format.
        jpg = self.tex / "Hair_south.jpg"
        Image.new("RGB", (64, 64), (100, 100, 200)).save(jpg, format="JPEG", quality=90)
        j = self.write_json(self.base_json(file="Hair_south.png", loadedName="Hair_south.jpg"))
        out_dir = self.tmp / "jpg_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        with Image.open(out_dir / "Hair_south.png") as im:
            self.assertEqual(im.format, "PNG")
            self.assertEqual(im.size, (64, 64))

    def test_wrong_canvas_fails_cleanly(self):
        make_texture(self.tex / "Hair_south.png", 128)
        j = self.write_json(self.base_json())
        out_dir = self.tmp / "wrong_canvas"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertNotEqual(code, 0)
        self.assertIn("expected 64x64", err)
        self.assertFalse(out_dir.exists() and any(out_dir.iterdir()))

    def test_noop_changed_layer_is_skipped(self):
        j = self.write_json(self.base_json(size=64, tx=0, ty=0))
        out_dir = self.tmp / "noop_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        self.assertFalse((out_dir / "Hair_south.png").exists())

    def test_outfit_layer_entry_is_applied(self):
        make_texture(self.tex / "Outfit_south.png", 64)
        data = self.base_json()
        data["views"]["south"]["Outfit"] = {
            "file": "Outfit_south.png", "loadedName": "Outfit_south.png",
            "changed": True, "size": 48, "tx": -4, "ty": 6,
        }
        j = self.write_json(data)
        out_dir = self.tmp / "outfit_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        self.assertTrue((out_dir / "Outfit_south.png").is_file())
        report = json.loads((out_dir / "apply_report.json").read_text(encoding="utf-8"))
        self.assertEqual(len(report["results"]), 2)
        outfit = [r for r in report["results"] if r["layer"] == "Outfit"][0]
        self.assertEqual((outfit["view"], outfit["size"], outfit["tx"], outfit["ty"]), ("south", 48, -4, 6))
        self.assertFalse(outfit["normalizeToCanvas"])

    def test_normalized_non_canvas_outfit_source(self):
        src = self.tex / "labcoat_front.png"
        Image.new("RGBA", (128, 64), (200, 30, 30, 255)).save(src, format="PNG")
        data = {
            "canvas": 64,
            "views": {"south": {"Outfit": {
                "file": "labcoat_front.png", "loadedName": "labcoat_front.png",
                "changed": True, "size": 32, "tx": 10, "ty": 10, "normalizeToCanvas": True,
            }}},
        }
        j = self.write_json(data)
        out_dir = self.tmp / "outfit_norm_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertEqual(code, 0, err)
        out_path = out_dir / "labcoat_front.png"
        self.assertTrue(out_path.is_file())
        with Image.open(out_path) as im:
            self.assertEqual(im.size, (64, 64))
            bb = alpha_bbox(im)
        self.assertIsNotNone(bb)
        width, height = bb[2] - bb[0], bb[3] - bb[1]
        self.assertAlmostEqual(width, 32, delta=2)
        self.assertAlmostEqual(height, 16, delta=2)
        self.assertAlmostEqual(width / float(height), 2.0, delta=0.25)
        self.assertAlmostEqual(bb[0], 10, delta=1)
        self.assertAlmostEqual(bb[1], 18, delta=2)
        report = json.loads((out_dir / "apply_report.json").read_text(encoding="utf-8"))
        self.assertTrue(report["results"][0]["normalizeToCanvas"])

    def test_non_canvas_source_without_normalize_flag_fails(self):
        src = self.tex / "labcoat_front.png"
        Image.new("RGBA", (128, 64), (200, 30, 30, 255)).save(src, format="PNG")
        data = {
            "canvas": 64,
            "views": {"south": {"Outfit": {
                "file": "labcoat_front.png", "loadedName": "labcoat_front.png",
                "changed": True, "size": 32, "tx": 0, "ty": 0,
            }}},
        }
        j = self.write_json(data)
        out_dir = self.tmp / "outfit_strict_out"
        code, out, err = run_main([j, "--textures", str(self.tex), "--out", str(out_dir)])
        self.assertNotEqual(code, 0)
        self.assertIn("expected 64x64", err)
        self.assertFalse(out_dir.exists() and any(out_dir.iterdir()))


if __name__ == "__main__":
    unittest.main()