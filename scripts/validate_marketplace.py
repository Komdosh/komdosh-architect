#!/usr/bin/env python3
"""Validate this repository's marketplace, plugin, skill, and local references."""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Any


try:
    import yaml
except ImportError:
    sys.exit("Marketplace validation needs PyYAML. See 'Validate changes' in README.md.")


ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE_PATH = ROOT / ".agents/plugins/marketplace.json"
ENTRYPOINTS = {
    "komdosh-architecture:design",
    "komdosh-developer:engineering-standards",
    "komdosh-orchestrate:design",
    "komdosh-orchestrate:orchestrate",
    "komdosh-orchestrate:pause",
    "komdosh-orchestrate:show-progress",
    "komdosh-orchestrate:unstuck",
}
PLUGIN_NAME_RE = re.compile(r"^[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*$")
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# Numeric prerelease identifiers follow the same leading-zero rule as the core.
PRERELEASE_ID = r"(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
SEMVER_RE = re.compile(
    r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
    rf"(?:-{PRERELEASE_ID}(?:\.{PRERELEASE_ID})*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
SKILL_REF_RE = re.compile(r"\$([A-Za-z0-9_.-]+):([a-z0-9-]+)")
LOCAL_LINK_RE = re.compile(r"\[[^\]\n]+\]\(([^()\s]+)\)")
ROLE_LINK_RE = re.compile(r"\[([^\]]+)\]\((roles/[^)]+)\)")
ALLOWED_INSTALLATION = ("NOT_AVAILABLE", "AVAILABLE", "INSTALLED_BY_DEFAULT")
ALLOWED_AUTHENTICATION = ("ON_INSTALL", "ON_USE")


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def load_json(path: Path, errors: list[str]) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except Exception as exc:
        errors.append(f"{path.relative_to(ROOT)} is not valid JSON: {exc}")
        return None


def mapping(value: Any, label: str, errors: list[str]) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    errors.append(f"{label} must be an object")
    return {}


def require_text(container: dict[str, Any], key: str, label: str, errors: list[str]) -> str:
    value = container.get(key)
    if isinstance(value, str) and value.strip():
        return value
    errors.append(f"{label}.{key} must be a non-empty string")
    return ""


def validate_local_links(path: Path, boundary: Path, errors: list[str]) -> set[Path]:
    links = set()
    text = path.read_text(encoding="utf-8")
    for target in LOCAL_LINK_RE.findall(text) + re.findall(r'<a href="([^"]+)"', text):
        relative, _, fragment = target.partition("#")
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", relative):
            continue
        resolved = (path.parent / relative).resolve() if relative else path
        if Path(relative).is_absolute() or not resolved.is_relative_to(boundary):
            errors.append(f"{path.relative_to(ROOT)} links outside its package: {target}")
        elif not (resolved.is_file() or (boundary == ROOT and resolved.is_dir())):
            errors.append(f"{path.relative_to(ROOT)} links to missing {target}")
        else:
            links.add(resolved)
            if fragment and resolved.suffix == ".md":
                headings = re.findall(r"^#{1,6} (.+)$", resolved.read_text(encoding="utf-8"), re.MULTILINE)
                anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                if fragment not in anchors:
                    errors.append(f"{path.relative_to(ROOT)} links to missing heading {target}")
    return links


class MetadataLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise yaml.YAMLError(f"duplicate mapping key near line {node.start_mark.line + 1}")
        return result


def yaml_mapping(text: str, label: str, errors: list[str]) -> dict[str, Any]:
    try:
        return mapping(yaml.load(text, Loader=MetadataLoader), label, errors)
    except yaml.YAMLError as exc:
        errors.append(f"{label} is not valid YAML: {exc}")
        return {}


def validate_discovery(path: Path, reference: str, errors: list[str]) -> None:
    label = str(path.relative_to(ROOT))
    if not path.is_file():
        errors.append(f"Missing {label}")
        return
    metadata = yaml_mapping(path.read_text(encoding="utf-8"), label, errors)
    interface = mapping(metadata.get("interface"), f"{label}.interface", errors)
    for field in ("display_name", "short_description"):
        require_text(interface, field, label, errors)
    prompt = require_text(interface, "default_prompt", label, errors)
    if reference not in [f"{plugin}:{skill}" for plugin, skill in SKILL_REF_RE.findall(prompt)]:
        errors.append(f"{label}.default_prompt must reference ${reference}")


def collect_skills(plugin_name: str, plugin_dir: Path, errors: list[str]) -> set[str]:
    skills_dir = plugin_dir / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md"))
    if not skill_files:
        errors.append(f"{plugin_name} must contain at least one skills/<name>/SKILL.md")
        return set()

    names: set[str] = set()
    for path in skill_files:
        match = FRONTMATTER_RE.search(path.read_text(encoding="utf-8"))
        if not match:
            errors.append(f"{path.relative_to(ROOT)} is missing YAML frontmatter")
            continue
        label = str(path.relative_to(ROOT))
        frontmatter = yaml_mapping(match.group(1), label, errors)
        name = require_text(frontmatter, "name", label, errors)
        require_text(frontmatter, "description", label, errors)
        if not name:
            continue
        if not SKILL_NAME_RE.fullmatch(name):
            errors.append(f"{path.relative_to(ROOT)} has invalid skill name {name}")
        if path.parent.name != name:
            errors.append(f"{path.relative_to(ROOT)} folder must match skill name {name}")
        if name in names:
            errors.append(f"{plugin_name} has duplicate skill name {name}")
        names.add(name)
        validate_discovery(path.parent / "agents/openai.yaml", f"{plugin_name}:{name}", errors)
    return names


def validate_manifest(
    plugin_name: str, plugin_dir: Path, errors: list[str]
) -> set[str]:
    path = plugin_dir / ".codex-plugin/plugin.json"
    manifest = mapping(load_json(path, errors), f"{plugin_name} manifest", errors)
    if manifest.get("name") != plugin_name:
        errors.append(f"{path.relative_to(ROOT)} name must equal {plugin_name}")
    version = require_text(manifest, "version", plugin_name, errors)
    if version and not SEMVER_RE.fullmatch(version):
        errors.append(f"{path.relative_to(ROOT)} version is not strict semver: {version}")
    require_text(manifest, "description", plugin_name, errors)
    require_text(mapping(manifest.get("author"), f"{plugin_name}.author", errors), "name", f"{plugin_name}.author", errors)
    require_text(manifest, "license", plugin_name, errors)
    if manifest.get("skills") != "./skills/":
        errors.append(f"{path.relative_to(ROOT)} skills must be ./skills/")

    interface = mapping(manifest.get("interface"), f"{plugin_name}.interface", errors)
    for field in (
        "displayName",
        "shortDescription",
        "longDescription",
        "developerName",
        "category",
        "brandColor",
    ):
        require_text(interface, field, f"{plugin_name}.interface", errors)
    capabilities = interface.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities or not all(
        isinstance(item, str) and item for item in capabilities
    ):
        errors.append(f"{plugin_name}.interface.capabilities must be a non-empty string array")
    prompts = interface.get("defaultPrompt")
    if not isinstance(prompts, list) or not 1 <= len(prompts) <= 3:
        errors.append(f"{plugin_name}.interface.defaultPrompt must contain 1 to 3 prompts")
    elif any(not isinstance(prompt, str) or not prompt or len(prompt) > 128 for prompt in prompts):
        errors.append(f"{plugin_name}.interface.defaultPrompt entries must be 1 to 128 characters")
    for field in ("homepage", "repository"):
        value = manifest.get(field)
        if value is not None and (not isinstance(value, str) or not value.startswith("https://")):
            errors.append(f"{path.relative_to(ROOT)} {field} must be an https URL")

    for document in sorted(plugin_dir.rglob("*.md")):
        validate_local_links(document, plugin_dir, errors)
    return collect_skills(plugin_name, plugin_dir, errors)


def validate_marketplace(errors: list[str]) -> tuple[list[str], set[str]]:
    marketplace = mapping(load_json(MARKETPLACE_PATH, errors), "marketplace", errors)
    if marketplace.get("name") != "komdosh-architect":
        errors.append("marketplace.name must be komdosh-architect")
    require_text(
        mapping(marketplace.get("interface"), "marketplace.interface", errors),
        "displayName",
        "marketplace.interface",
        errors,
    )
    entries = marketplace.get("plugins")
    if not isinstance(entries, list) or not entries:
        errors.append("marketplace.plugins must be a non-empty array")
        return [], set()

    plugin_names: list[str] = []
    known_refs: set[str] = set()
    for index, raw_entry in enumerate(entries):
        entry = mapping(raw_entry, f"marketplace plugin #{index}", errors)
        name = require_text(entry, "name", f"marketplace plugin #{index}", errors)
        if not name:
            continue
        if not PLUGIN_NAME_RE.fullmatch(name):
            errors.append(f"marketplace plugin #{index} has invalid name {name}")
            continue
        if name in plugin_names:
            errors.append(f"marketplace has duplicate plugin name {name}")
        plugin_names.append(name)

        source = mapping(entry.get("source"), f"{name}.source", errors)
        if source.get("source") != "local":
            errors.append(f"{name}.source.source must be local")
        expected_path = f"./plugins/{name}"
        if source.get("path") != expected_path:
            errors.append(f"{name}.source.path must be {expected_path}")
        plugin_dir = ROOT / "plugins" / name
        if not plugin_dir.is_dir():
            errors.append(f"{expected_path} does not exist")
            continue

        policy = mapping(entry.get("policy"), f"{name}.policy", errors)
        if policy.get("installation") not in ALLOWED_INSTALLATION:
            errors.append(f"{name}.policy.installation is invalid")
        if policy.get("authentication") not in ALLOWED_AUTHENTICATION:
            errors.append(f"{name}.policy.authentication is invalid")
        require_text(entry, "category", name, errors)

        for skill_name in validate_manifest(name, plugin_dir, errors):
            known_refs.add(f"{name}:{skill_name}")

    plugin_dirs = {
        path.name
        for path in (ROOT / "plugins").glob("*")
        if path.is_dir() and any(child.is_file() for child in path.rglob("*"))
    }
    for stale in sorted(plugin_dirs.difference(plugin_names)):
        errors.append(f"plugins/{stale} contains files but is absent from marketplace.json")
    if missing := ENTRYPOINTS - known_refs:
        errors.append(f"Missing public skills: {sorted(missing)}")
    return plugin_names, known_refs


def validate_namespaced_refs(known_refs: set[str], errors: list[str]) -> None:
    files = [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]
    files.extend(
        path
        for path in (ROOT / "plugins").rglob("*")
        if path.is_file() and path.suffix in {".md", ".json", ".yaml", ".yml", ".toml"}
    )
    for path in sorted(set(files)):
        for plugin_name, skill_name in SKILL_REF_RE.findall(path.read_text(encoding="utf-8")):
            ref = f"{plugin_name}:{skill_name}"
            if ref not in known_refs:
                errors.append(f"{path.relative_to(ROOT)} references unknown skill ${ref}")


def validate_readme(plugin_names: list[str], known_refs: set[str], errors: list[str]) -> None:
    path = ROOT / "README.md"
    links = validate_local_links(path, ROOT, errors)
    for document in sorted((ROOT / "docs").rglob("*.md")):
        validate_local_links(document, ROOT, errors)
    readme = path.read_text(encoding="utf-8")
    for name in plugin_names:
        if ROOT / "plugins" / name not in links:
            errors.append(f"README.md does not link to plugins/{name}")
    for ref in known_refs:
        if f"${ref}" not in readme:
            errors.append(f"README.md does not show invocation ${ref}")


def validate_design_references(errors: list[str]) -> None:
    design = Path("skills/design/references")
    full = ROOT / "plugins/komdosh-architecture" / design
    compact = ROOT / "plugins/komdosh-orchestrate" / design
    for reference in sorted(compact.glob("*.md")):
        if reference.read_bytes() != (full / reference.name).read_bytes():
            errors.append(f"Shared design reference differs: {reference.name}")


def validate_roles(errors: list[str]) -> None:
    skill = ROOT / "plugins/komdosh-orchestrate/skills/orchestrate"
    entrypoint = skill / "SKILL.md"
    if not entrypoint.is_file():
        errors.append("Missing orchestrator SKILL.md")
        return
    routes = ROLE_LINK_RE.findall(entrypoint.read_text(encoding="utf-8"))
    packaged = {path.stem for path in (skill / "roles").glob("*.toml")}
    if not packaged or packaged != {name for name, _ in routes}:
        errors.append("Orchestration role routes and packaged definitions must match")
    for role, target in routes:
        if not role.startswith("komdosh-") or target != f"roles/{role}.toml":
            errors.append(f"Invalid role name or link for {role}")
    for role in sorted(packaged):
        path = skill / "roles" / f"{role}.toml"
        try:
            config = tomllib.loads(path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            errors.append(f"{path.name}: {exc}")
            continue
        if config.get("name") != role:
            errors.append(f"{path.name}: role name must match filename")
        for field in ("description", "developer_instructions"):
            require_text(config, field, role, errors)
        if "model" in config:
            require_text(config, "model", role, errors)


def main() -> int:
    errors: list[str] = []
    try:
        plugin_names, known_refs = validate_marketplace(errors)
        validate_namespaced_refs(known_refs, errors)
        validate_readme(plugin_names, known_refs, errors)
        validate_roles(errors)
        validate_design_references(errors)
    except (OSError, UnicodeError) as exc:
        errors.append(str(exc))
    if errors:
        print("Marketplace validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Marketplace validation passed: {len(plugin_names)} plugin, {len(known_refs)} skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
