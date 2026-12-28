from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class ManifestTests(unittest.TestCase):
    def test_the_marketplace_lists_every_plugin_under_its_own_name(self) -> None:
        listed = {
            plugin["name"]: plugin["source"] for plugin in load(ROOT / ".claude-plugin/marketplace.json")["plugins"]
        }
        directories = {path.name: f"./plugins/{path.name}" for path in (ROOT / "plugins").iterdir() if path.is_dir()}
        self.assertEqual(listed, directories)
        for name, source in listed.items():
            self.assertEqual(load(ROOT / source / ".claude-plugin/plugin.json")["name"], name)

    def test_grok_build_gets_the_same_version_of_df_and_paths_that_exist(self) -> None:
        grok = load(ROOT / ".grok-plugin/plugin.json")
        claude = load(ROOT / "plugins/df/.claude-plugin/plugin.json")
        self.assertEqual((grok["name"], grok["version"]), (claude["name"], claude["version"]))
        for path in grok["skills"]:
            self.assertTrue((ROOT / path).is_dir(), path)


if __name__ == "__main__":
    unittest.main()
