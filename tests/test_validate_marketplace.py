"""Run the release validator on disposable copies of the marketplace."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class MarketplaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for directory in (".agents", "docs", "plugins", "scripts"):
            shutil.copytree(ROOT / directory, self.root / directory)
        for file in ("README.md", "LICENSE"):
            shutil.copy(ROOT / file, self.root)
        self.plugin = self.root / "plugins/komdosh-orchestrate"
        self.design = self.plugin / "skills/design"

    def validate(self, expected_error=None):
        result = subprocess.run([sys.executable, self.root / "scripts/validate_marketplace.py"],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, int(expected_error is not None), result.stdout + result.stderr)
        if expected_error:
            self.assertIn(expected_error, result.stdout)
            self.assertNotIn("Traceback", result.stderr)

    def test_standalone_architecture_can_be_discovered_separately(self):
        manifest = json.loads((self.root / ".agents/plugins/marketplace.json").read_text())
        entries = {entry["name"]: entry for entry in manifest["plugins"]}
        self.assertEqual(entries["komdosh-orchestrate"]["policy"]["installation"],
                         "INSTALLED_BY_DEFAULT")
        architecture = entries["komdosh-architecture"]
        self.assertEqual(architecture["policy"]["installation"], "AVAILABLE")
        plugin = self.root / architecture["source"]["path"]
        self.assertEqual([p.parent.name for p in (plugin / "skills").rglob("SKILL.md")],
                         ["design"])
        self.assertFalse(list(plugin.rglob("install_roles.py")))
        self.validate()

    def test_restored_architecture_workflow_must_ship(self):
        index = (self.root / "plugins/komdosh-architecture/skills/design/references"
                 / "workflows/architecture-domain-modeler/index.md")
        index.unlink()
        self.validate("architecture-domain-modeler/index.md")

    def test_engineering_standards_is_an_optional_standalone_skill(self):
        manifest = json.loads((self.root / ".agents/plugins/marketplace.json").read_text())
        entry = next(item for item in manifest["plugins"] if item["name"] == "komdosh-developer")
        self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
        plugin = self.root / entry["source"]["path"]
        skill = plugin / "skills/engineering-standards"
        self.assertEqual(list((plugin / "skills").rglob("SKILL.md")), [skill / "SKILL.md"])
        self.assertFalse(any(path.name in {"hooks", "scripts", "roles", ".mcp.json", "CLAUDE.md"}
                             for path in plugin.rglob("*")))
        self.validate()
        (skill / "references/release.md").unlink()
        self.validate("references/release.md")

    def test_run_controls_must_ship_with_orchestrate(self):
        for name in ("pause", "show-progress", "unstuck"):
            skill = self.plugin / "skills" / name
            with self.subTest(name=name):
                skill.rename(self.root / name)
                self.validate(f"Missing public skills: ['komdosh-orchestrate:{name}']")
                (self.root / name).rename(skill)

    def test_linked_claims_helper_must_ship(self):
        script = self.plugin / "skills/orchestrate/scripts/session_claims.py"
        script.unlink()
        self.validate("session_claims.py")

    def test_readme_link_with_fragment(self):
        with (self.root / "README.md").open("a") as out:
            out.write("\n[Documentation](missing.md#configuration)\n")
        self.validate("missing.md")

    def test_readme_has_plugin_directory_link(self):
        path = self.root / "README.md"
        readme = path.read_text(encoding="utf-8")
        path.write_text(readme.replace("(plugins/komdosh-orchestrate)",
                                       "(plugins/komdosh-orchestrate/README.md)"), encoding="utf-8")
        self.validate("does not link to plugins/komdosh-orchestrate")

    def test_skill_reference_must_ship_inside_plugin(self):
        with (self.design / "SKILL.md").open("a") as out:
            out.write("\n[Instructions](../../../../README.md)\n")
        self.validate("README.md")

    def test_parse_discovery_metadata(self):
        ui = self.design / "agents/openai.yaml"
        for contents in ("interface: [", "interface: {}"):
            with self.subTest(contents=contents):
                ui.write_text(contents)
                self.validate("agents/openai.yaml")

    def test_duplicate_keys_in_runtime_metadata(self):
        for path, key in ((self.design / "SKILL.md", "name:"),
                          (self.design / "agents/openai.yaml", "  display_name:")):
            with self.subTest(path=path):
                original = path.read_text(encoding="utf-8")
                path.write_text(original.replace(key, key + ' "ignored"\n' + key, 1), encoding="utf-8")
                self.validate("duplicate")
                path.write_text(original, encoding="utf-8")

    def test_native_model_has_expected_type(self):
        role = self.plugin / "skills/orchestrate/roles/komdosh-tester.toml"
        with role.open("a") as out:
            out.write("\nmodel = 11\n")
        self.validate("model")

    def test_workflow_and_planner_must_reference_existing_skills(self):
        for path in (self.root / "docs/workflow.md",
                     self.plugin / "skills/orchestrate/roles/komdosh-planner.toml"):
            with self.subTest(path=path):
                original = path.read_text(encoding="utf-8")
                broken = original.replace("$komdosh-orchestrate:design", "$komdosh-orchestrate:missing")
                path.write_text(broken, encoding="utf-8")
                self.validate("references unknown skill $komdosh-orchestrate:missing")
                path.write_text(original, encoding="utf-8")

    def test_default_prompt_identifies_own_skill(self):
        ui = self.design / "agents/openai.yaml"
        ui.write_text(ui.read_text(encoding="utf-8").replace(":design", ":orchestrate"), encoding="utf-8")
        self.validate("default_prompt")

    def test_frontmatter_is_valid_yaml(self):
        skill = self.design / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        skill.write_text(text.replace("description: ", "description: [", 1), encoding="utf-8")
        self.validate("SKILL.md")

    def test_semver_prerelease(self):
        path = self.plugin / ".codex-plugin/plugin.json"
        manifest = json.loads(path.read_text())
        for version, valid in (("2.5.0-01", False), ("2.5.0-rc.001", False),
                               ("2.5.0-rc.1+build.001", True), ("2.5.0-01a", True)):
            with self.subTest(version=version):
                path.write_text(json.dumps({**manifest, "version": version}))
                self.validate(None if valid else "semver")

    def test_malformed_marketplace_policy(self):
        path = self.root / ".agents/plugins/marketplace.json"
        manifest = json.loads(path.read_text())
        manifest["plugins"][0]["policy"]["installation"] = []
        path.write_text(json.dumps(manifest))
        self.validate("policy.installation")

    def test_docs_and_plugin_links_including_fragments(self):
        for file, target in (("docs/workflow.md", "gone.md"),
                             ("plugins/komdosh-architecture/README.md", "gone.md"),
                             ("README.md", "#nothing"),
                             ("README.md", "docs/workflow.md#missing")):
            with self.subTest(file=file, target=target):
                path = self.root / file
                original = path.read_text(encoding="utf-8")
                path.write_text(original + f"\n[broken]({target})\n", encoding="utf-8")
                self.validate(target)
                path.write_text(original, encoding="utf-8")

    def test_marketplace_identity_and_duplicate_keys(self):
        path = self.root / ".agents/plugins/marketplace.json"
        original = path.read_text(encoding="utf-8")
        path.write_text(original.replace('"komdosh-architect"', '"other"'))
        self.validate("marketplace.name")
        path.write_text(original.replace('{', '{"name": "other",', 1))
        self.validate("duplicate JSON key")

    def test_compact_design_cannot_silently_drift(self):
        with (self.design / "references/structure-data.md").open("a") as out:
            out.write("\nAn incompatible recommendation.\n")
        self.validate("Shared design reference differs")
