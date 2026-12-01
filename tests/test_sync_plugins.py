from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
SYNC_PATH = REPO_ROOT / "scripts" / "sync_plugins.py"
SPEC = importlib.util.spec_from_file_location("sync_plugins", SYNC_PATH)
assert SPEC and SPEC.loader
SYNC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SYNC)



def optional_plugin(catalog):
    """The first optional plugin; tests that need one are skipped until the catalog has it."""
    optional = [plugin for plugin in catalog["plugins"] if not plugin.get("default")]
    if not optional:
        raise unittest.SkipTest("the catalog has no optional plugin yet")
    return optional[0]


class SyncCatalogSafetyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = json.loads(SYNC.CATALOG_PATH.read_text(encoding="utf-8"))

    def assert_rejected(self, catalog: dict) -> None:
        with self.assertRaises(ValueError):
            SYNC.validate_catalog(catalog)

    def test_current_catalog_is_safe(self) -> None:
        SYNC.validate_catalog(self.catalog)

    def test_plugin_path_traversal_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        optional_plugin(catalog)["name"] = "foo/../byteplus-skills"
        self.assert_rejected(catalog)

    def test_plugin_without_required_prefix_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        optional_plugin(catalog)["name"] = "storage"
        self.assert_rejected(catalog)

    def test_skill_path_traversal_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        optional_plugin(catalog)["skills"][0]["name"] = "../../escaped"
        self.assert_rejected(catalog)

    def test_source_path_traversal_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        optional_plugin(catalog)["skills"][0]["path"] = "skills/../README.md"
        self.assert_rejected(catalog)

    def test_optional_skill_must_be_owned_by_its_plugin(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        optional_plugin(catalog)["skills"][0]["path"] = "skills/core/byteplus-tosutil"
        self.assert_rejected(catalog)

    def test_core_skill_must_live_in_core(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        catalog["plugins"][0]["skills"][0]["path"] = (
            "plugins/byteplus-core/skills/byteplus-cli"
        )
        self.assert_rejected(catalog)

    def test_only_byteplus_core_may_be_default(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        optional = optional_plugin(catalog)
        catalog["plugins"][0]["default"] = False
        optional["default"] = True
        self.assert_rejected(catalog)

    def test_duplicate_plugin_is_rejected(self) -> None:
        catalog = copy.deepcopy(self.catalog)
        catalog["plugins"].append(copy.deepcopy(optional_plugin(catalog)))
        self.assert_rejected(catalog)

    def test_output_outside_repository_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            SYNC.ensure_safe_output(REPO_ROOT.parent / "outside-byteplus-sync.json")


ARK_URL = "https://ark.mcp.byteplusbiz.com/mcp"


def mcp_config(**server) -> dict:
    return {"mcpServers": {"byteplus-ark": {"type": "http", "url": ARK_URL, **server}}}


class McpConfigSyncTest(unittest.TestCase):
    """The repository's real plugin MCP configuration and its generated forms."""

    def setUp(self) -> None:
        self.catalog = json.loads(SYNC.CATALOG_PATH.read_text(encoding="utf-8"))
        self.outputs = SYNC.generated_json(self.catalog, "0.0.0")
        self.core = SYNC.PLUGINS_ROOT / "byteplus-core"

    def test_core_source_uses_only_fields_every_host_shares(self) -> None:
        config = json.loads((self.core / SYNC.MCP_CONFIG).read_text(encoding="utf-8"))
        self.assertEqual(config, mcp_config(headers={"X-Api-Key": "${ARK_API_KEY}"}))

    def test_antigravity_manifest_lists_skills_without_the_mcp_server(self) -> None:
        # agy sends ${NAME} header values literally, so the native manifest must
        # not register the server; agy users add it by hand with their key.
        manifest = self.outputs[self.core / ".antigravity-plugin" / "plugin.json"]
        self.assertEqual(manifest["name"], "byteplus-core")
        self.assertEqual(manifest["skills"], ["./skills"])
        self.assertNotIn("mcpServers", manifest)
        self.assertFalse((self.core / "mcp_config.json").exists())

    def test_each_host_reads_the_ark_server(self) -> None:
        codex = self.outputs[self.core / ".codex-plugin" / "plugin.json"]
        cursor = self.outputs[self.core / ".cursor-plugin" / "plugin.json"]
        claude = self.outputs[self.core / ".claude-plugin" / "plugin.json"]
        self.assertEqual(codex["mcpServers"], "./.codex-plugin/mcp.json")
        self.assertEqual(
            self.outputs[self.core / SYNC.CODEX_MCP_CONFIG],
            {"mcpServers": {"byteplus-ark": {
                "url": ARK_URL, "env_http_headers": {"X-Api-Key": "ARK_API_KEY"},
            }}},
        )
        # Cursor reads the source file and asks the user for each placeholder.
        self.assertEqual(cursor["mcpServers"], "./.mcp.json")
        self.assertEqual(cursor["variables"]["required"], ["ARK_API_KEY"])
        self.assertEqual(
            set(cursor["variables"]["properties"]), {"ARK_API_KEY"}
        )
        # Claude Code discovers .mcp.json at the plugin root without a manifest field.
        self.assertNotIn("mcpServers", claude)


class McpConfigConversionTest(unittest.TestCase):
    def codex(self, **server) -> dict:
        config = mcp_config(**server)
        SYNC.validate_mcp_config(config)
        return SYNC.codex_mcp_config(config)["mcpServers"]["byteplus-ark"]

    def assert_rejected(self, config) -> None:
        with self.assertRaises(ValueError):
            SYNC.validate_mcp_config(config)

    def test_bearer_placeholder_becomes_codex_bearer_token(self) -> None:
        self.assertEqual(
            self.codex(headers={"Authorization": "Bearer ${ARK_API_KEY}"}),
            {"url": ARK_URL, "bearer_token_env_var": "ARK_API_KEY"},
        )

    def test_literal_header_reaches_codex(self) -> None:
        self.assertEqual(
            self.codex(headers={"X-Mode": "read", "X-Api-Key": "${ARK_API_KEY}"}),
            {
                "url": ARK_URL,
                "http_headers": {"X-Mode": "read"},
                "env_http_headers": {"X-Api-Key": "ARK_API_KEY"},
            },
        )

    def test_literal_credentials_are_rejected(self) -> None:
        for header in ("X-Api-Key", "Authorization", "X-Auth-Token"):
            with self.subTest(header=header):
                self.assert_rejected(mcp_config(headers={header: "sk-pasted-secret"}))

    def test_placeholders_codex_cannot_express_are_rejected(self) -> None:
        for headers in (
            {"X-Api-Key": "${ARK_API_KEY:-}"},
            {"X-Api-Key": "key-${ARK_API_KEY}"},
            {"X-Api-Key": "Bearer ${ARK_API_KEY}"},
            {"X-Api-Key": "${UNDECLARED_KEY}"},
        ):
            with self.subTest(headers=headers):
                self.assert_rejected(mcp_config(headers=headers))
        self.assert_rejected(
            {"mcpServers": {"byteplus-ark": {"url": "https://${HOST}/mcp"}}}
        )

    def test_malformed_configs_raise_value_error(self) -> None:
        for config in (
            None,
            "byteplus-zz",
            {},
            {"mcpServers": None},
            {"mcpServers": "byteplus-zz"},
            {"mcpServers": {}},
            {"mcpServers": {"byteplus-ark": None}},
            {"mcpServers": {"Byteplus Ark": {"url": ARK_URL}}},
            mcp_config(headers=None),
            mcp_config(headers={"X-Api-Key": 123}),
            mcp_config(env_http_headers={"X-Api-Key": "ARK_API_KEY"}),
            mcp_config(type="stdio"),
            {"mcpServers": {"byteplus-ark": {"command": "server"}}},
        ):
            with self.subTest(config=config):
                self.assert_rejected(config)


class McpFixtureSyncTest(unittest.TestCase):
    """Generated MCP files in a temporary repository with and without a source."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.with_mcp = self.root / "plugins/byteplus-core"
        self.without_mcp = self.root / "plugins/byteplus-storage"
        for plugin in (self.with_mcp, self.without_mcp):
            plugin.mkdir(parents=True)
        (self.with_mcp / ".mcp.json").write_text(
            json.dumps(mcp_config(headers={"X-Api-Key": "${ARK_API_KEY}"}))
        )
        self.catalog = {"marketplace": "byteplus-skills", "plugins": [
            {
                "name": name,
                "display_name": name,
                "short_description": name,
                "description": name,
                "domain_en": "Core",
                "default_prompts": [],
                "skills": [],
            }
            for name in ("byteplus-core", "byteplus-storage")
        ]}
        patches = mock.patch.multiple(
            SYNC, REPO_ROOT=self.root, PLUGINS_ROOT=self.root / "plugins"
        )
        patches.start()
        self.addCleanup(patches.stop)

    def sync(self, check: bool = False) -> list[str]:
        mismatches: list[str] = []
        outputs = SYNC.generated_json(self.catalog, "0.0.0")
        SYNC.sync_json_files(outputs, check, mismatches)
        SYNC.sync_stale_mcp_files(outputs, check, mismatches)
        return mismatches

    def test_plugin_without_mcp_config_gets_no_mcp_fields(self) -> None:
        outputs = SYNC.generated_json(self.catalog, "0.0.0")
        for host in (".codex-plugin", ".cursor-plugin", ".claude-plugin"):
            manifest = outputs[self.without_mcp / host / "plugin.json"]
            self.assertNotIn("mcpServers", manifest)
            self.assertNotIn("variables", manifest)
        self.assertNotIn(self.without_mcp / SYNC.CODEX_MCP_CONFIG, outputs)
        self.assertIn(self.with_mcp / SYNC.CODEX_MCP_CONFIG, outputs)

    def test_removed_source_leaves_no_generated_mcp_files(self) -> None:
        self.assertEqual(self.sync(), [])
        self.assertTrue((self.with_mcp / SYNC.CODEX_MCP_CONFIG).is_file())
        (self.with_mcp / ".mcp.json").unlink()
        legacy = self.with_mcp / ".cursor-plugin/mcp.json"
        legacy.write_text("{}")
        stale = self.sync(check=True)
        self.assertEqual(len([m for m in stale if "stale generated MCP file" in m]), 2)
        self.assertTrue((self.with_mcp / SYNC.CODEX_MCP_CONFIG).is_file())
        self.sync()
        self.assertFalse((self.with_mcp / SYNC.CODEX_MCP_CONFIG).exists())
        self.assertFalse(legacy.exists())
        self.assertEqual(self.sync(check=True), [])

    def test_malformed_source_fails_generation_with_value_error(self) -> None:
        (self.with_mcp / ".mcp.json").write_text('{"mcpServers": null}')
        with self.assertRaises(ValueError):
            SYNC.generated_json(self.catalog, "0.0.0")
        (self.with_mcp / ".mcp.json").write_text("{not json")
        with self.assertRaises(ValueError):
            SYNC.generated_json(self.catalog, "0.0.0")


class SpecializedSyncTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "skills/core").mkdir(parents=True)
        self.source = self.root / "plugins/byteplus-database/skills/byteplus-db-example"
        (self.source / "references").mkdir(parents=True)
        (self.source / "SKILL.md").write_text("# Database\n")
        (self.source / "references/usage.md").write_text("Database usage\n")
        (self.source / "run.sh").write_text("#!/bin/sh\nexit 0\n")
        (self.source / "run.sh").chmod(0o755)
        self.target = self.root / "skills/specialized/database/byteplus-db-example"
        self.catalog = {"plugins": [
            {"name": "byteplus-core", "default": True, "skills": []},
            {"name": "byteplus-database", "default": False, "skills": [
                {"name": "byteplus-db-example", "path": self.source.relative_to(self.root).as_posix()}
            ]},
        ]}
        patches = mock.patch.multiple(SYNC, REPO_ROOT=self.root, PLUGINS_ROOT=self.root / "plugins")
        patches.start()
        self.addCleanup(patches.stop)

    def sync(self, check: bool = False) -> list[str]:
        mismatches = []
        SYNC.sync_specialized_skill_tree(self.catalog, check, mismatches)
        return mismatches

    def test_copies_complete_skill_and_preserves_sources_and_executable_mode(self) -> None:
        before = SYNC.tree_hashes(self.source)
        self.assertEqual(self.sync(), [])
        self.assertEqual(SYNC.tree_hashes(self.target), before)
        self.assertEqual(SYNC.tree_hashes(self.source), before)
        self.assertEqual((self.target / "run.sh").stat().st_mode & 0o777, 0o755)
        self.assertFalse((self.root / "skills/specialized/core").exists())
        self.assertEqual(self.sync(check=True), [])

    def test_check_detects_missing_stale_and_extra_files_without_writing(self) -> None:
        self.assertTrue(self.sync(check=True))
        self.assertFalse(self.target.exists())
        self.sync()
        (self.target / "SKILL.md").write_text("stale\n")
        (self.target / "references/usage.md").unlink()
        (self.target / "extra.md").write_text("extra\n")
        (self.root / "skills/specialized/wrong-category").mkdir()
        before = SYNC.tree_hashes(self.root)
        mismatches = "\n".join(self.sync(check=True))
        for expected in ("SKILL.md", "usage.md", "extra.md", "categories"):
            self.assertIn(expected, mismatches)
        self.assertEqual(SYNC.tree_hashes(self.root), before)
        self.sync()
        self.assertEqual(self.sync(check=True), [])
        self.assertFalse((self.root / "skills/specialized/wrong-category").exists())

    def test_source_update_and_removal_propagate_without_changing_source(self) -> None:
        self.sync()
        (self.source / "references/usage.md").unlink()
        (self.source / "SKILL.md").write_text("Updated database\n")
        self.assertTrue(self.sync(check=True))
        self.sync()
        self.assertFalse((self.target / "references/usage.md").exists())
        self.assertEqual((self.target / "SKILL.md").read_text(), "Updated database\n")
        optional_plugin(self.catalog)["skills"] = []
        self.sync()
        self.assertFalse(self.target.exists())
        self.assertTrue((self.source / "SKILL.md").is_file())

    def test_rejects_symlink_destinations_and_ancestors_without_touching_source(self) -> None:
        for nested in (False, True):
            with self.subTest(nested=nested):
                destination = self.root / "skills/specialized"
                if nested:
                    destination.mkdir()
                    link = destination / "database"
                else:
                    link = destination
                link.symlink_to(self.source, target_is_directory=True)
                for check in (False, True):
                    with self.assertRaises(ValueError):
                        self.sync(check)
                self.assertEqual((self.source / "SKILL.md").read_text(), "# Database\n")
                link.unlink()
                if nested:
                    destination.rmdir()
        (self.root / "skills/core").rmdir()
        (self.root / "skills").rmdir()
        (self.root / "skills").symlink_to(self.root / "plugins", target_is_directory=True)
        with self.assertRaises(ValueError):
            self.sync()

    def test_rejects_foreign_sources_and_source_symlinks(self) -> None:
        record = optional_plugin(self.catalog)["skills"][0]
        original = record["path"]
        record["path"] = "skills/core/byteplus-db-example"
        with self.assertRaises(ValueError):
            self.sync()
        record["path"] = original
        (self.source / "references/linked.md").symlink_to(self.source / "SKILL.md")
        with self.assertRaises(ValueError):
            self.sync()
        self.assertFalse(self.target.exists())

    def test_category_mapping_rejects_traversal_and_core(self) -> None:
        for plugin, skill in (("byteplus-../database", "byteplus-db-example"),
                              ("byteplus-core", "byteplus-cli"),
                              ("byteplus-database", "../byteplus-db-example")):
            with self.subTest(plugin=plugin, skill=skill), self.assertRaises(ValueError):
                SYNC.specialized_skill_path(plugin, skill)


class DocumentationSyncTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.path = self.root / "README.md"
        self.path.write_text(
            "Introduction\n<!-- BEGIN GENERATED: skills -->\nstale\n"
            "<!-- END GENERATED: skills -->\nInstallation\n"
        )
        patch = mock.patch.object(SYNC, "REPO_ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)

    def test_repairs_catalog_section_preserving_handwritten_content(self) -> None:
        sections = {self.path: {"skills": "updated skill catalog"}}
        before = self.path.read_text()
        mismatches = []
        SYNC.sync_document_sections(sections, True, mismatches)
        self.assertTrue(mismatches)
        self.assertEqual(self.path.read_text(), before)
        SYNC.sync_document_sections(sections, False, [])
        self.assertEqual(self.path.read_text(), before.replace("stale", "updated skill catalog"))
        mismatches = []
        SYNC.sync_document_sections(sections, True, mismatches)
        self.assertEqual(mismatches, [])

    def test_missing_duplicate_or_reversed_markers_do_not_overwrite_document(self) -> None:
        for text in ("no markers", "<!-- BEGIN GENERATED: skills -->\n" * 2,
                     "<!-- END GENERATED: skills --><!-- BEGIN GENERATED: skills -->"):
            with self.subTest(text=text):
                self.path.write_text(text)
                with self.assertRaises(ValueError):
                    SYNC.sync_document_sections({self.path: {"skills": "new"}}, False, [])
                self.assertEqual(self.path.read_text(), text)

    def test_catalog_change_updates_both_languages_and_host_lists(self) -> None:
        catalog = json.loads(SYNC.CATALOG_PATH.read_text())
        before = SYNC.generated_document_sections(catalog)
        skill = catalog["plugins"][0]["skills"][0]
        skill["summary"] = "New English summary"
        skill["summary_zh"] = "新的中文说明"
        after = SYNC.generated_document_sections(catalog)
        self.assertNotEqual(before, after)
        chinese = after[self.root / "README_zh.md"]["skill-catalog"]
        self.assertIn("新的中文说明", chinese)
        self.assertIn(f"./{skill['path']}/SKILL.md", chinese)
        for name in ("README.md", "GEMINI.md", ".cursor/rules/byteplus-skills.mdc"):
            self.assertIn("New English summary", after[self.root / name]["skill-catalog"])


if __name__ == "__main__":
    unittest.main()
