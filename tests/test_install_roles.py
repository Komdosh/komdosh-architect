"""Exercise the shipped role installer in disposable copies of a plugin and workspace."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest


PLUGIN = Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate"
SKILL = Path("skills/orchestrate")
ROLE = "komdosh-planner.toml"


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.plugin = root / "installed/komdosh-orchestrate"
        shutil.copytree(PLUGIN, self.plugin)
        self.script = self.plugin / SKILL / "scripts/install_roles.py"
        self.sources = self.plugin / SKILL / "roles"
        self.root = root / "workspace"
        self.root.mkdir()
        self.targets = self.root / ".codex/agents"

    def run_installer(self, *args, succeeds=True):
        result = subprocess.run([sys.executable, self.script, *args, self.root],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, succeeds, result.stdout + result.stderr)
        return result

    def test_utf8_skill_in_an_ascii_locale(self):
        env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        subprocess.run([sys.executable, self.script, self.root], env=env, capture_output=True, check=True)
        self.run_installer("--check")

    def test_agents_directory_outside_workspace_is_rejected(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        self.targets.parent.mkdir()
        self.targets.symlink_to(outside, target_is_directory=True)
        self.run_installer(succeeds=False)
        self.assertEqual(list(outside.iterdir()), [])

    def test_partial_bundle_preserves_workspace(self):
        (self.sources / ROLE).unlink()
        self.run_installer(succeeds=False)
        self.assertFalse(self.targets.exists())

    def test_invalid_packaged_role_never_reaches_workspace(self):
        source = self.sources / "komdosh-tester.toml"
        with_wrong_model = source.read_text() + "\nmodel = 11\n"
        for invalid in (with_wrong_model, 'name = "unterminated', 'name = "other"',
                        'name = "komdosh-tester"\ndescription = "tester"'):
            with self.subTest(invalid=invalid):
                source.write_text(invalid)
                self.run_installer(succeeds=False)
                self.assertFalse(self.targets.exists())

    def test_alias_uses_parsed_name_and_preserves_role_fields(self):
        source = self.sources / "komdosh-tester.toml"
        source.write_text("# Previous name = \"komdosh-tester\"\n" +
                          source.read_text().replace('name = "komdosh-tester"', "name='komdosh-tester'"))
        self.targets.mkdir(parents=True)
        alias = self.targets / "komdosh-qa.toml"
        body = b'name = "komdosh-qa"\n'
        alias.write_bytes(b"# Managed by komdosh-architect. Original body sha256: " +
                          hashlib.sha256(body).hexdigest().encode() + b"\n" + body)
        self.run_installer()
        self.assertEqual(tomllib.loads(alias.read_text()),
                         {**tomllib.loads(source.read_text()), "name": "komdosh-qa"})

    def test_empty_bundle_preserves_workspace(self):
        shutil.rmtree(self.sources)
        self.run_installer(succeeds=False)
        self.assertFalse(self.targets.exists())

    def test_check_and_refresh(self):
        self.run_installer("--check", succeeds=False)
        self.assertFalse(self.targets.exists())
        self.run_installer()
        installed = self.targets / ROLE
        unchanged = installed.stat().st_mtime_ns
        self.run_installer("--check")
        self.run_installer()
        self.assertEqual(installed.stat().st_mtime_ns, unchanged)
        source = self.sources / ROLE
        source.write_bytes(source.read_bytes() + b"# next release\n")
        self.run_installer("--check", succeeds=False)
        self.assertEqual(installed.stat().st_mtime_ns, unchanged)
        self.run_installer()
        self.run_installer("--check")
        self.assertEqual(installed.read_bytes().split(b"\n", 1)[1], source.read_bytes())

    def test_native_roles_match_fallback_instructions(self):
        self.run_installer()
        for source in self.sources.glob("*.toml"):
            with self.subTest(role=source.name):
                installed = tomllib.loads((self.targets / source.name).read_text(encoding="utf-8"))
                packaged = tomllib.loads(source.read_text(encoding="utf-8"))
                self.assertEqual(installed["developer_instructions"], packaged["developer_instructions"])

    def test_existing_role_names_follow_current_roles_on_upgrade(self):
        self.run_installer()
        aliases = {"komdosh-qa": "komdosh-tester", "komdosh-delivery": "komdosh-deployer"}
        for old in aliases:
            target = self.targets / f"{old}.toml"
            self.assertFalse(target.exists())
            body = f'name = "{old}"\ndeveloper_instructions = "old"\n'.encode()
            target.write_bytes(b"# Managed by komdosh-architect. Original body sha256: " +
                               hashlib.sha256(body).hexdigest().encode() + b"\n" + body)
        self.run_installer("--check", succeeds=False)
        self.run_installer()
        self.run_installer("--check")
        for old, new in aliases.items():
            alias = tomllib.loads((self.targets / f"{old}.toml").read_text())
            role = tomllib.loads((self.targets / f"{new}.toml").read_text())
            self.assertEqual(alias, {**role, "name": old})

    def test_local_edit_blocks_entire_update(self):
        self.run_installer()
        first = self.targets / "komdosh-backend-implementer.toml"
        before = first.read_bytes()
        source = self.sources / first.name
        source.write_bytes(source.read_bytes() + b"# new release\n")
        custom = self.targets / ROLE
        custom.write_bytes(custom.read_bytes() + b"# my changes\n")
        self.run_installer(succeeds=False)
        self.assertTrue(custom.read_bytes().endswith(b"# my changes\n"))
        self.assertEqual(first.read_bytes(), before)

    def test_package_rename_migrates_only_unmodified_roles(self):
        self.targets.mkdir(parents=True)
        target = self.targets / ROLE
        body = (self.sources / ROLE).read_bytes()
        old = (b"# Managed by komdosh-architect. Original body sha256: " +
               hashlib.sha256(body).hexdigest().encode() + b"\n" + body)
        target.write_bytes(old + b"# local edit\n")
        self.run_installer(succeeds=False)
        self.assertEqual(target.read_bytes(), old + b"# local edit\n")
        target.write_bytes(old)
        self.run_installer("--check", succeeds=False)
        self.run_installer()
        self.assertEqual(target.read_bytes(), old.replace(b"komdosh-architect", b"komdosh-orchestrate", 1))
        self.run_installer("--check")

    def test_source_link_after_package_or_skill_move(self):
        plugins = self.root.parent / "checkout/plugins"
        shutil.copytree(self.plugin, plugins / "komdosh-orchestrate")
        self.targets.mkdir(parents=True)
        target = self.targets / ROLE
        for package in ("komdosh-architect", "komdosh-orchestrate"):
            with self.subTest(package=package):
                target.unlink(missing_ok=True)
                target.symlink_to(plugins / package / "skills/komdosh-orchestrate/roles" / ROLE)
                self.run_installer()
                self.assertFalse(target.is_symlink())
                self.run_installer("--check")

    def test_separate_checkout_link(self):
        checkout = self.root.parent / "checkout/plugins/komdosh-orchestrate"
        shutil.copytree(self.plugin, checkout)
        self.targets.mkdir(parents=True)
        target = self.targets / ROLE
        source = checkout / SKILL / "roles" / ROLE
        target.symlink_to(source)
        self.run_installer()
        self.assertFalse(target.is_symlink())
        self.assertEqual(target.read_bytes().split(b"\n", 1)[1], source.read_bytes())

    def test_existing_source_alias_survives_rename_and_custom_alias_is_preserved(self):
        checkout = self.root.parent / "checkout/plugins/komdosh-orchestrate"
        shutil.copytree(self.plugin, checkout)
        self.targets.mkdir(parents=True)
        alias = self.targets / "komdosh-qa.toml"
        alias.symlink_to(checkout / SKILL / "roles" / alias.name)
        custom = self.targets / "komdosh-delivery.toml"
        custom.write_text("# local override\n")
        self.run_installer()
        self.run_installer("--check")
        self.assertFalse(alias.is_symlink())
        self.assertEqual(tomllib.loads(alias.read_text())["developer_instructions"],
                         tomllib.loads((self.targets / "komdosh-tester.toml").read_text())["developer_instructions"])
        self.assertEqual(custom.read_text(), "# local override\n")

    def test_unrelated_link_preserved(self):
        self.targets.mkdir(parents=True)
        local = self.root / ROLE
        local.write_text("# local config\n")
        (self.targets / ROLE).symlink_to(local)
        self.run_installer(succeeds=False)
        self.assertTrue((self.targets / ROLE).is_symlink())
        self.assertEqual(list(self.targets.iterdir()), [self.targets / ROLE])


if __name__ == "__main__":
    unittest.main()
