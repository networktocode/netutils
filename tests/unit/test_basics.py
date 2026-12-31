"""Basic tests that do not require Netutils."""

import importlib.util
import os
import re
import unittest

import toml


class TestDocsReleaseNotes(unittest.TestCase):
    """Test that mkdocs has the release notes for the current version."""

    def test_version_file_found(self):
        """Verify that if the current version has no letters, which would see in alpha or beta has an associated release note file."""
        parent_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
        poetry_path = os.path.join(parent_path, "pyproject.toml")
        project_version = toml.load(poetry_path)["tool"]["poetry"]["version"]

        docs_path = os.path.join(parent_path, "docs")
        release_notes_files = [file for file in os.listdir(f"{docs_path}/admin/release_notes/") if file.endswith(".md")]
        version_pattern = re.compile(r"^(\d+)\.(\d+)\.\d+$")

        match = version_pattern.match(project_version)
        # If there is no match, then it is likely an alpha or beta version and we can skip this test.
        if match:
            major, minor = match.groups()
            version_str = f"version_{major}.{minor}.md"
            if version_str not in release_notes_files:
                self.fail(f"Release note file for version {version_str} not found in release notes folder.")


class TestPoetryScripts(unittest.TestCase):
    """Test that configured script entry points in pyproject.toml are valid."""

    def test_script_entrypoints_importable(self):
        """Verify that any script entry point declared in pyproject.toml resolves to an existing module."""
        parent_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
        poetry_path = os.path.join(parent_path, "pyproject.toml")
        pyproject = toml.load(poetry_path)

        scripts = {}
        scripts.update(pyproject.get("project", {}).get("scripts", {}))
        scripts.update(pyproject.get("tool", {}).get("poetry", {}).get("scripts", {}))

        for script_name, target in scripts.items():
            target_str = target.get("reference", "") if isinstance(target, dict) else target
            module_name = target_str.split(":", maxsplit=1)[0]
            self.assertIsNotNone(
                importlib.util.find_spec(module_name),
                f"Script entry point '{script_name}' references missing module '{module_name}'.",
            )
