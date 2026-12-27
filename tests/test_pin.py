"""An upgrade must not break active plans or strand a held resource."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate/skills/orchestrate/scripts"


class PinTests(unittest.TestCase):
    def test_running_task_survives_cache_removal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            cache = root / "cached release"
            pinned = root / "task helpers"
            shutil.copytree(SCRIPTS, cache)
            pin = [sys.executable, cache / "pin.py", pinned]
            for _ in range(2):
                self.assertEqual(subprocess.check_output(pin, text=True).strip(), str(pinned))
            todo = [sys.executable, pinned / "todo.py", root / "plan.md"]
            claims = [sys.executable, pinned / "session_claims.py", "--registry", root / "db", "--owner", "root"]
            subprocess.check_output([*todo, "add", "A", "result", "test", "1"])
            subprocess.check_output([*claims, "claim", "task:a"])
            (cache / "todo.py").write_text("different")
            self.assertNotEqual(subprocess.run(pin, capture_output=True).returncode, 0)
            shutil.rmtree(cache)
            self.assertEqual((pinned / "dispatch.py").read_bytes(), (SCRIPTS / "dispatch.py").read_bytes())
            self.assertIn("result", subprocess.check_output([*todo, "show"], text=True))
            self.assertIn("task:a", subprocess.check_output([*claims, "status"], text=True))
            subprocess.check_output([*claims, "release", "task:a"])
            self.assertEqual(subprocess.check_output([*claims, "status"], text=True).strip(), "[]")

    def test_does_not_replace_an_existing_directory_or_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            keep = root / "keep"
            keep.write_text("unchanged")
            link = root / "alias"
            link.symlink_to(root, target_is_directory=True)
            for path in (root, link, Path("relative")):
                args = [sys.executable, SCRIPTS / "pin.py", path]
                self.assertNotEqual(subprocess.run(args, capture_output=True).returncode, 0)
            self.assertEqual(keep.read_text(), "unchanged")
            self.assertFalse((root / "todo.py").exists())
