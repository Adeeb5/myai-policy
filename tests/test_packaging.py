import json
import pathlib
import tomllib
import unittest

from myai_policy import __version__
from myai_policy.model import load_register


ROOT = pathlib.Path(__file__).resolve().parents[1]


class PackagingTests(unittest.TestCase):
    def test_pyproject_metadata_matches_package(self):
        metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        project = metadata["project"]
        self.assertEqual(project["version"], __version__)
        self.assertEqual(project["name"], "myai-policy")
        self.assertEqual(project["requires-python"], ">=3.11")
        self.assertEqual(project["dependencies"], [])
        self.assertEqual(project["license"], "MIT")
        self.assertIn("LICENSE", project["license-files"])
        self.assertIn("myai-policy", project["scripts"])
        self.assertIn("Security", project["urls"])
        self.assertIn("Changelog", project["urls"])

    def test_bundled_register_is_valid_json(self):
        data = json.loads((ROOT / "src/myai_policy/register.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], "1.0")
        self.assertEqual(len(load_register()["instruments"]), 23)

    def test_trust_documents_exist_and_are_nonempty(self):
        for name in (
            "LICENSE",
            "README.md",
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md",
            "SECURITY.md",
            "CITATION.cff",
            "docs/DATA_POLICY.md",
            "docs/RELEASING.md",
        ):
            path = ROOT / name
            self.assertTrue(path.is_file(), name)
            self.assertGreater(path.stat().st_size, 100, name)

    def test_citation_version_matches_package(self):
        text = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn(f"version: {__version__}", text)
        self.assertIn("license: MIT", text)
