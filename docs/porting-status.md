# BytePlus toolkit release notes

## BytePlus Messaging (unreleased)

The optional `byteplus-messaging` skill supports international SMS and WhatsApp templates.
It uses `bp` for device login and the BytePlus Python SDK for requests. It does not add an
MCP server. WhatsApp sending is outside the scope of the skill.

The local skills CLI installed the standalone skill from this checkout. An isolated Codex
configuration also loaded the optional plugin. Claude Code validated its manifest.
Running `python3 -E -B scripts/messaging_cli.py runtime-info` inside the installed skill
reported 28 configured actions at `2026-01-01`. The local `bp` 1.0.22 help lists device
login but does not bundle the Messaging actions. These checks cover packaging only.
Live authentication, API availability, SMS delivery and template approval were not tested
through the toolkit.

## Version 0.2.0

`byteplus-core` bundles the remote MCP server `byteplus-ark`
(`https://ark.mcp.byteplusbiz.com/mcp`) for BytePlus ModelArk image and video generation. It
exposes eleven tools; see the [MCP tool reference](./mcp/README.md). Requests carry a ModelArk
Agent Plan API key in the `X-Api-Key` header, filled in from `ARK_API_KEY`.

- `plugins/byteplus-core/.mcp.json` is the single hand-written source. It uses only `type`, `url`,
  and `headers` with `${ARK_API_KEY}`. Claude Code discovers it at the plugin root and expands the
  placeholder from the environment.
- `scripts/sync_plugins.py` generates `plugins/byteplus-core/.codex-plugin/mcp.json`, where the
  placeholder becomes Codex's `env_http_headers`, and points the Codex manifest at it. The sync
  rejects headers Codex cannot express, credential headers with literal values, and malformed
  files, and removes generated MCP files whose source is gone.
- The Cursor manifest names `./.mcp.json` and declares `ARK_API_KEY` under `variables`, the form
  Cursor's plugin reference and the plugins in `cursor/plugins` use; Cursor asks the user for the
  value when the plugin is configured.
- The server accepts only Agent Plan keys; a pay-as-you-go ModelArk key does not work.
- The skills, the generic skills CLI, Gemini CLI, Antigravity CLI, OpenCode, and Pi are unchanged
  and do not include the MCP server.

### Verification

On macOS arm64, the plugin was installed from a local checkout into isolated Claude Code 2.1 and
Codex 0.172 configurations. Both hosts registered `byteplus-ark` from the plugin and called
`list_tasks` through it with an Agent Plan key; the call succeeded. With an invalid key, the call
reached ModelArk and returned `AuthenticationError`. With `ARK_API_KEY` unset, Claude Code still
connected and the call returned `AuthenticationError`, and Codex did not connect, so the tools
were absent. After the Codex configuration moved to the generated `.codex-plugin/mcp.json`,
both hosts were installed again and the call succeeded. `tools/list` on the remote server
returned the eleven tools. The generated Cursor manifest validates against
`schemas/plugin.schema.json` from `cursor/plugins`, but the plugin has not been run in Cursor:
whether Cursor sends the variable's value, and what it sends when the variable is unset, is
unverified.
Trae CLI 0.120 (`coco plugin validate`) lists `byteplus-ark` from the plugin; a call through
Trae CLI has not been tested.

The manual configurations in the README were tested the same way. OpenCode 1.17 with
`{env:ARK_API_KEY}` connected, listed the server, and called `list_tasks` successfully; with the
variable unset it reported `SSE error: Non-200 status code (405)`. Pi 1.6 with
`${ARK_API_KEY}` connected with eleven tools and called `list_tasks` successfully; with the
variable unset it reported that the header could not be resolved.

Antigravity CLI 1.5.18 (`agy`) was tested against its user-level `mcp_config.json`. It sends a
`${ARK_API_KEY}` header as literal text, so the call returned `AuthenticationError` even with the
variable set. A key written into the header, and the `mcp-remote` stdio bridge with
`X-Api-Key:${ARK_API_KEY}`, both called `list_tasks` successfully; with the bridge and the
variable unset, the call returned `AuthenticationError`. Without a native manifest,
`agy plugin install` converted this plugin's `.mcp.json` into a `byteplus-core_byteplus-ark` server
whose calls failed the same way with the variable set. The sync now generates
`.antigravity-plugin/plugin.json`, which lists only the skills: `agy plugin validate` passes with a
warning that `.mcp.json` is never loaded, `agy plugin install plugins/byteplus-core` installs the
four skills into `~/.gemini/config/plugins/byteplus-core` with no MCP server, and a session lists
the four skills. The README directs `agy` users to add the server by hand. The generic skills CLI
1.9.1 with `--agent antigravity-cli` copied the four skills into `~/.gemini/config/skills` from a
local checkout, and a session listed them; skills CLI 1.4.4 rejects that agent name. `agy` loaded
both `GEMINI.md` and `AGENTS.md` from a project root. `agy plugin validate` rejects the Claude Code,
Cursor, and Codex marketplace files in this repository, so `agy` installs from the plugin's
folder rather than a marketplace. `agy plugin install` with the GitHub `tree/main/plugins/byteplus-core`
URL cloned the repository and installed the four skills from the published 0.1.0 plugin; that URL
has not been run against a release that contains the native manifest. The repository root URL
installs the Gemini extension, which carries only the context rules, and `owner/repo` or
`plugin@repo` targets are rejected. Gemini CLI itself was not available and has not been tested.

What users see without a valid key, recorded with the variable unset: Claude Code lists the server
as `✔ Connected` and sends the literal `${ARK_API_KEY}`, and each call returns
`AuthenticationError：The API key format is incorrect.` with a hint that an Agent Plan key is
required. Codex logs only `AuthRequired(... www_authenticate_header: "ApiKey")` and starts without
the tools. A request without the header gets HTTP 401 `{"error":"invalid_api_key",
"error_description":"请配置 X-Api-Key"}` from the gateway. A pay-as-you-go key was not tested
through the MCP server; an earlier direct request with one to the Agent Plan endpoint returned
HTTP 401 `AuthenticationError`.

## Version 0.1.0

The stable `byteplus-core` plugin includes four skills.

| Skill | Capability |
| --- | --- |
| `byteplus-cli` | Install the BytePlus CLI, authenticate, discover an API, and run BytePlus resource queries or changes. |
| `byteplus-knowledge-search` | Find official BytePlus documentation and read the source page. |
| `byteplus-find-skills` | List skills, install exact names from GitHub or a local checkout, and verify the installed set. |
| `byteplus-feedback` | Draft feedback and, after approval, submit it to the project's GitHub Issues. |

## Release assets

GitHub Releases distributes `byteplus-skill-bundle.zip` (standalone skills) and
`byteplus-agent-toolkit.zip` (host manifests, rules, and complete plugin layout).
`manifest.json` and `toolkit-manifest.json` contain the corresponding SHA-256 digests.
The host installation guide is attached as `install.md`.

The [install guide](./install.md) covers installation from the GitHub repository and from a specific release tag.
The independent `bp` binary comes from the BytePlus CLI's own GitHub releases.

## Verification

On macOS arm64, the CLI installer fetched `bp` 1.0.23 from its official GitHub release and
verified the archive checksum. An existing identity worked for STS and ECS reads. BytePlus API
Explorer located a read-only CloudTrail action for a `--force` call. Documentation search
located ECS billing pages and retrieved their Markdown. A feedback draft matched the GitHub
issue template. A new device login reached the browser sign-in step; verification after fresh
browser authorization remains untested here.

## Publishing

Push a tag that matches the version in `package.json`, such as `v0.2.0`. The GitHub Actions
workflow validates the catalog and tests, builds the five assets, and attaches them to a
stable GitHub Release. It downloads the published assets, compares them with the build, and
checks the archives and marketplace layout. The repository must allow Actions and grant its automatic
token `contents: write`. Enable Issues for the feedback form.
