"""Run with python tests/check_skill.py. ffprobe enables the media metadata test."""
import base64
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "hongbao-studio"
ASSETS = SKILL / "assets"
TEMPLATES = json.loads((ASSETS / "templates.json").read_text(encoding="utf-8"))
IDS = [item["id"] for item in TEMPLATES]
BUILTINS = {"gilt", "moon", "persimmon"}


class SkillTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)
        self.skill = SKILL

    def cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", self.skill / "scripts/studio.py", *args],
            cwd=self.out, capture_output=True, encoding="utf-8",
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, args)
            self.assertNotIn("Traceback", result.stderr)
        return result

    def read_state(self, name):
        page = (self.out / name).read_text(encoding="utf-8")
        return json.loads(page.split('id="state">', 1)[1].split("</script>", 1)[0])

    def test_offline_gallery_and_recipe(self):
        self.assertTrue(BUILTINS.issubset(IDS))
        self.assertEqual([line.split()[0] for line in self.cli("--list").stdout.splitlines()], IDS)
        self.cli("--template", "moon", "--wish", "月圆人亦圆", "--out", "family.json")
        recipe = json.loads((self.out / "family.json").read_text(encoding="utf-8"))
        self.assertEqual(recipe["wish"], "月圆人亦圆")
        self.assertNotIn("movie", recipe)
        self.cli("--recipe", "family.json", "--out", "family.html")
        state = self.read_state("family.html")
        self.assertEqual(state["recipe"], recipe)
        self.assertEqual([item["id"] for item in state["templates"]], IDS)
        for item in state["templates"]:
            with self.subTest(template=item["id"]):
                self.assertTrue(item["src"].startswith("data:image/png;base64,"))
                movie = ASSETS / "motion" / (item["id"] + ".mp4")
                if item["id"] not in BUILTINS and not movie.exists():
                    self.assertEqual(item["movie"], "")
                    continue
                mime, data = item["movie"].split(",", 1)
                self.assertEqual(mime, "data:video/mp4;base64")
                self.assertEqual(base64.b64decode(data, validate=True), movie.read_bytes())

    def test_static_extension(self):
        self.skill = self.out / "skill"
        shutil.copytree(SKILL, self.skill)
        assets = self.skill / "assets"
        item = dict(TEMPLATES[0], id="teststatic")
        (assets / "templates.json").write_text(json.dumps([*TEMPLATES, item]), encoding="utf-8")
        shutil.copyfile(assets / "gilt.png", assets / "teststatic.png")
        self.cli("--template", "teststatic", "--out", "static.html")
        state = self.read_state("static.html")
        self.assertEqual(state["templates"][-1]["movie"], "")
        self.cli("--template", "teststatic", "--out", "missing.mp4", success=False)
        self.assertFalse((self.out / "missing.mp4").exists())

    def test_original_video(self):
        for template in sorted(BUILTINS):
            with self.subTest(template=template):
                name = f"{template}.mp4"
                self.cli("--template", template, "--out", name)
                self.assertEqual((self.out / name).read_bytes(), (ASSETS / "motion" / name).read_bytes())

    def test_reject_invalid_video_options_and_existing_file(self):
        path = self.out / "原版.MP4"
        self.cli("--out", path, success=False)
        for args in [("--art", "a.jpg"), ("--recipe", "a.json"), ("--portal",),
                     ("--wish", "月圆人亦圆"), ("--wish", ""), ("--list",)]:
            with self.subTest(options=args):
                result = self.cli("--template", "gilt", *args, "--out", path, success=False)
                self.assertIn("MP4", result.stderr)
                self.assertFalse(path.exists())
        path.write_bytes(b"keep me")
        self.cli("--template", "gilt", "--out", path, success=False)
        self.assertEqual(path.read_bytes(), b"keep me")

    @unittest.skipUnless(shutil.which("ffprobe"), "ffprobe unavailable")
    def test_media_metadata(self):
        for template in sorted(BUILTINS):
            with self.subTest(template=template):
                data = subprocess.check_output([
                    "ffprobe", "-v", "error", "-show_streams", "-of", "json",
                    ASSETS / "motion" / f"{template}.mp4",
                ])
                streams = json.loads(data)["streams"]
                self.assertEqual([s["codec_type"] for s in streams], ["video"])
                video = streams[0]
                self.assertEqual((video["width"], video["height"]), (960, 1280))
                self.assertEqual(Fraction(video["avg_frame_rate"]), 24)
                self.assertAlmostEqual(float(video["duration"]), 3.0, places=3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
