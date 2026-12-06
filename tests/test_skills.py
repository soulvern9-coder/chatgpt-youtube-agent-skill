import json
import os
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
NAMES = (
    "audit", "chapters", "comment", "edit", "package", "plan", "retention",
    "script", "seo", "shorts", "viral",
)


class SkillTests(unittest.TestCase):
    def setUp(self):
        fixtures = self.enterContext(TemporaryDirectory())
        self.data = Path(fixtures)
        cues = [
            (0, 2, "Move the desk lamp toward the wall"),
            (3, 4, "Um."),
            (5, 7, "Move the desk lamp toward the wall"),
            (16, 20, "The wall softens shadows"),
            (30, 35, "Check for glare on the monitor"),
            (48, 53, "Compare the second picture"),
            (63, 70, "Watch where reflections appear"),
            (73, 80, "Pick your preferred lighting position"),
        ]
        self.segments = [dict(start=a, end=b, text=text) for a, b, text in cues]

        def srt_time(seconds):
            return f"00:{seconds // 60:02}:{seconds % 60:02},000"

        srt = "\n\n".join(
            f"{index}\n{srt_time(a)} --> {srt_time(b)}\n{text}"
            for index, (a, b, text) in enumerate(cues, 1)
        )
        self.write("transcript.srt", srt)
        self.write("transcript.vtt", "WEBVTT\n\n" + srt.replace(",000", ".000"))
        self.write("transcript.json", json.dumps({"segments": self.segments}))
        self.write("segments.json", json.dumps(self.segments))

    def write(self, name, content):
        (self.data / name).write_text(content, encoding="utf-8")

    def helper(self, skill, script, *args, json_output=True):
        command = [sys.executable, "-X", "utf8", "-B", str(ROOT / "skills" / skill / script), *args]
        if json_output:
            command.append("--json")
        result = run(command, cwd=self.data, capture_output=True, encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        return json.loads(result.stdout) if json_output else result.stdout

    def test_discovery(self):
        index = run(["git", "ls-files", "--stage", "--", ".agents/skills"], cwd=ROOT,
                    check=True, capture_output=True, text=True).stdout.splitlines()
        registered = {entry.split("\t", 1)[1]: entry.split()[0] for entry in index}
        self.assertEqual(len(registered), len(NAMES))
        for suffix in NAMES:
            with self.subTest(skill=suffix):
                name = f"yt-{suffix}"
                link = ROOT / ".agents" / "skills" / name
                self.assertEqual(registered[f".agents/skills/{name}"], "120000")
                if link.is_symlink():
                    self.assertEqual(link.readlink().as_posix(), f"../../skills/{name}")
                    self.assertTrue((link / "SKILL.md").is_file())
                else:
                    self.assertEqual(os.name, "nt", "Linux checkout needs real symlinks")
                    self.assertEqual(link.read_text().strip(), f"../../skills/{name}")
                definition = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(f"\nname: {name}\n", definition)

    def test_hookscore(self):
        english = self.helper("yt-script", "hookscore.py", "--hook",
                              "Why do your videos die at 30 seconds when the topic is fine?")[0]
        self.assertEqual(english["formula"], "The Question")
        self.assertEqual(len(english["properties"]), 5)
        self.assertEqual(english["verdict"], 65)
        self.write("hooks.txt", "واش نفس الضو يقدر يبدل شكل المكتب بلا ما تبدل اللامبة؟\n")
        darija = self.helper("yt-script", "hookscore.py", "hooks.txt")[0]
        self.assertEqual(darija["formula"], "The Question")
        self.assertEqual(darija["properties"]["BREVITY"], 100)
        report = self.helper("yt-script", "hookscore.py", "hooks.txt", json_output=False)
        self.assertIn("واش نفس الضو", report)

    def test_title(self):
        titles = self.helper("yt-package", "title.py", "--title",
                             "3 Desk Light Positions", "--thumb", "DESK LIGHT WALL TEST")
        self.assertTrue({"duplicate", "thumb-length"}.issubset(key for key, _ in titles[0]["issues"]))
        self.write("titles.txt", "كيفاش نبدل ضو المكتب\n")
        titles = self.helper("yt-package", "title.py", "titles.txt", "--thumb", "ضَو المكتب")
        self.assertTrue(any(key == "duplicate" for key, _ in titles[0]["issues"]))

    def test_deadair(self):
        expected = self.helper("yt-edit", "deadair.py", "transcript.srt")["cuts"]
        self.assertEqual({item["kind"] for item in expected}, {"DEAD", "FILLER", "REPEAT"})
        for file in ("transcript.vtt", "transcript.json", "segments.json"):
            self.assertEqual(self.helper("yt-edit", "deadair.py", file)["cuts"], expected)

    def test_chapters(self):
        accepted = self.helper("yt-chapters", "chapters.py", "transcript.srt", "--target", "5")
        self.assertTrue(accepted["valid"])
        self.assertEqual(len(accepted["chapters"]), 5)
        self.assertEqual(accepted["chapters"][0]["label"], "00:00")
        self.assertTrue(all(chapter["seconds"] >= 10 for chapter in accepted["chapters"]))
        rejected = self.helper("yt-chapters", "chapters.py", "transcript.srt", "--target", "2")
        self.assertFalse(rejected["valid"])

    def test_retention(self):
        ys = [100, 90, 81, 69, 67, 65, 44, 43, 42]
        for label, step in [("Time (seconds)", 10), ("Position (%)", 12.5)]:
            self.write("retention.csv", label + ",Audience retention\n" + "\n".join(
                f"{i * step},{y}" for i, y in enumerate(ys)))
            output = self.helper("yt-retention", "retention.py", "retention.csv",
                                 "--duration", "80", "--transcript", "transcript.srt")
            self.assertEqual(output["hook_leak"], 31)
            self.assertEqual(output["cliffs"][0]["at_seconds"], 50)
            self.assertEqual(output["cliffs"][0]["lost"], 21)
            self.assertIn("second picture", next(iter(output["said"].values())))

    def test_swipe(self):
        rows = [
            dict(channel=channel, views=views, title=title)
            for channel, views, title in [
                ("Sample", 90, "A test"), ("Sample", 100, "First sample"),
                ("Sample", 110, "Second sample"), ("Sample", 500, "واش الضو تبدل؟"),
                ("Thin", 100, "A short list"), ("Thin", 500, "Another title"),
            ]
        ]
        self.write("videos.json", json.dumps(rows, ensure_ascii=False))
        output = self.helper("yt-viral", "swipe.py", "videos.json", "--min", "2")
        self.assertEqual(output["skipped_thin_channels"], [["Thin", 2]])
        self.assertEqual(len(output["outliers"]), 1)
        self.assertEqual(output["outliers"][0]["multiple"], 4.76)
        self.assertEqual(output["outliers"][0]["formula"], "The Question")
