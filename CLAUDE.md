# byteplus-agent-toolkit

A skill marketplace maintained by the BytePlus team. It gives AI coding agents the skills to work
with BytePlus cloud resources through the BytePlus CLI (`bp`). It ships the four skills in the core plugin,
which also bundles a remote MCP server for BytePlus ModelArk image and video generation.

## Repository layout

- `skills/core/`: the only skill sources. Allowed skills: `byteplus-cli`,
  `byteplus-knowledge-search`, `byteplus-find-skills`, and `byteplus-feedback`.
- `plugins/byteplus-core/`: the default core plugin. Its `skills/` directory is a generated copy.
- `plugins/byteplus-core/.mcp.json`: the hand-written remote MCP server (`byteplus-ark`), read by
  Claude Code and Cursor. Use only `type`, `url`, and `headers`, with `${NAME}` placeholders for
  secrets; declare each placeholder in `MCP_VARIABLES` in `scripts/sync_plugins.py`. The sync
  generates `.codex-plugin/mcp.json` from it and the `mcpServers` and `variables` manifest fields.
  The generated `.antigravity-plugin/plugin.json` lists only the skills, because Antigravity CLI
  (`agy`) sends `${NAME}` header values literally.
- `docs/mcp/`: the MCP tool reference (English and Chinese).
- `skills/core/byteplus-find-skills/references/catalog.json`: the single catalog. Plugin
  manifests, marketplace entries, and the skill lists in the documentation are generated from it.
- `scripts/sync_plugins.py`: generates the copies, manifests, marketplaces, and documentation lists.
- `scripts/validate_codex_plugin_layout.py`: checks layout, links, lists, and sync state.
- `scripts/build_release_bundle.py`: builds the core bundle and the full toolkit package.
- `docs/install.md`: host-specific installation guide published with each release.
- `docs/porting-status.md`: what has and has not been validated on BytePlus.

There are no optional product-domain plugins, no `skills/specialized/` copies, and no telemetry
hooks yet. The sync script and the tests already support optional plugins; add one by creating
`plugins/byteplus-<domain>/skills/byteplus-<name>/` and listing it in the catalog.

## Rules for changes

- Every skill name starts with `byteplus-`. Declare every binary and environment variable a skill
  uses under `metadata.openclaw` in its `SKILL.md`.
- Check service names, actions, and flags against the installed `bp` help and the BytePlus API
  Explorer. Check region availability, console paths and error codes against BytePlus sources.
- Record observed results and outstanding checks in `docs/porting-status.md`.
- When a user supplies an exact API payload, Action, Version, or service name, use that exact value
  in scripts, skill text, references, and tests.
- Do not turn the region, instance type, image, or cleanup order of one verification run into a
  default procedure unless it is a hard requirement.
- Never commit account information, AK/SK, local absolute paths, real resource IDs, or TRNs. Keep
  the fixed prefix when redacting a resource ID (`vpc-<id>`), and use semantic placeholders such
  as `<account-id>` for accounts.
- Edit core skills under `skills/core/` only. Do not hand-edit `plugins/byteplus-core/skills/`,
  the generated blocks in the documentation, plugin manifests, or marketplace entries.

## After changing a skill or the catalog

1. `python3 scripts/sync_plugins.py`
2. `python3 scripts/validate_codex_plugin_layout.py`
3. `python3 -m unittest discover -s tests -v`

## Release

GitHub Releases distributes the two archives, their SHA-256 manifests, and the
install guide. The release workflow runs for a pushed `v<version>` tag matching `package.json`.
It uses GitHub's automatic token with `contents: write`. See the [release notes](./docs/porting-status.md).

## Current skills

See the [README skill table](./README.md#skills).
