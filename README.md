# BytePlus Agent Toolkit

**English** | [简体中文](./README_zh.md)

The BytePlus core plugin gives coding agents four skills for working with BytePlus APIs, reading official documentation, discovering and installing skills, and drafting feedback. It also bundles a [remote MCP server](#remote-mcp) for BytePlus ModelArk image and video generation.

**[Install](#install)** · [GitHub Releases](https://github.com/byteplus-sdk/byteplus-agent-toolkit/releases) · [0.3.0 release notes](./docs/porting-status.md)

## Plugins

<!-- BEGIN GENERATED: plugin-catalog -->
| Plugin | Product domain | Skills | Default |
| --- | --- | --- | --- |
| `byteplus-core` | Core | `byteplus-cli`, `byteplus-knowledge-search`, `byteplus-find-skills`, `byteplus-feedback` | Yes |
| `byteplus-messaging` | Communications | `byteplus-messaging` | No |
<!-- END GENERATED: plugin-catalog -->

The core plugin uses the `INSTALLED_BY_DEFAULT` marketplace policy. For international SMS and
WhatsApp templates, ask `byteplus-find-skills` to install the optional `byteplus-messaging` skill.
Drafts do not require an account. For live operations, see [authentication and dependencies](./plugins/byteplus-messaging/skills/byteplus-messaging/references/auth.md).

## Skills

<!-- BEGIN GENERATED: skill-catalog -->
| Skill | Plugin | Use case |
| --- | --- | --- |
| [`byteplus-cli`](./skills/core/byteplus-cli/SKILL.md) | `byteplus-core` | Manage BytePlus cloud resources with the bp CLI: install it, log in, find the API, and run OpenAPI calls safely. |
| [`byteplus-knowledge-search`](./skills/core/byteplus-knowledge-search/SKILL.md) | `byteplus-core` | Find and read official BytePlus documentation on docs.byteplus.com and cite the pages used. |
| [`byteplus-find-skills`](./skills/core/byteplus-find-skills/SKILL.md) | `byteplus-core` | List the BytePlus skills in this toolkit, install the ones a task needs, and check what is installed. |
| [`byteplus-feedback`](./skills/core/byteplus-feedback/SKILL.md) | `byteplus-core` | Draft and, with the user's approval, submit redacted feedback on skill problems, missing capabilities, scenarios, and successful workflows, without blocking the main task. |
| [`byteplus-messaging`](./skills/specialized/messaging/byteplus-messaging/SKILL.md) | `byteplus-messaging` | Draft international SMS and WhatsApp templates, submit confirmed SMS sends and scheduled batches, and check delivery. WhatsApp sending is excluded. |
<!-- END GENERATED: skill-catalog -->

## Install

Install the core plugin directly from the BytePlus GitHub repository using the commands for your host below. To pin a specific version, follow the [release installation guide](https://github.com/byteplus-sdk/byteplus-agent-toolkit/releases/latest/download/install.md).

### Codex

```bash
codex plugin marketplace add byteplus-sdk/byteplus-agent-toolkit
codex plugin add byteplus-core@byteplus-skills
codex plugin list
```

### Claude Code

```text
/plugin marketplace add byteplus-sdk/byteplus-agent-toolkit
/plugin install byteplus-core@byteplus-skills
/reload-plugins
/byteplus-core:byteplus-find-skills
```

### Generic skills CLI

```bash
npx skills add byteplus-sdk/byteplus-agent-toolkit \
  --global --yes --copy --full-depth \
  --skill byteplus-cli byteplus-knowledge-search byteplus-find-skills byteplus-feedback
```

### Antigravity CLI

For Antigravity CLI (`agy`), install the plugin from its folder in the GitHub repository:

```bash
agy plugin install https://github.com/byteplus-sdk/byteplus-agent-toolkit/tree/main/plugins/byteplus-core
agy plugin list
```

`agy` copies the four skills into `~/.gemini/config/plugins/byteplus-core`. The plugin does not
register the `byteplus-ark` MCP server in `agy`; add it with the
[`agy mcp add` command](#add-the-mcp-server-manually).

To install only the skills instead, use the generic skills CLI with the `antigravity-cli` agent.
It needs a skills CLI release that knows this agent (1.9.1 does, 1.4.4 does not), and copies the
skills into `~/.gemini/config/skills`:

```bash
npx --yes skills@latest add byteplus-sdk/byteplus-agent-toolkit --global --yes --copy --full-depth --skill byteplus-cli byteplus-knowledge-search byteplus-find-skills byteplus-feedback --agent antigravity-cli
```

### Gemini CLI

```bash
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-cli
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-knowledge-search
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-find-skills
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-feedback
gemini skills list
```

### OpenCode

Follow the [OpenCode install notes](./.opencode/INSTALL.md) to mount the core plugin's `skills/`
directory.

### Cursor

```text
/add-plugin byteplus-core@https://github.com/byteplus-sdk/byteplus-agent-toolkit
/byteplus-find-skills
```

## Remote MCP

The `byteplus-core` plugin bundles a remote Streamable HTTP MCP server named `byteplus-ark` at
`https://ark.mcp.byteplusbiz.com/mcp`. It provides BytePlus ModelArk image and video generation:
it lists the Agent Plan models, generates images, creates videos from text, first and last frames,
or reference images, videos, and audio, edits and extends videos, and queries, cancels, or deletes
video tasks.

- Each request carries a BytePlus ModelArk **Agent Plan** API key in the `X-Api-Key` header.
  A regular pay-as-you-go ModelArk API key does not work: the server sends every request to the
  Agent Plan endpoint, which accepts only Agent Plan keys. Create the key under Agent Plan in the
  ModelArk console. Generation consumes the key's Agent Plan quota. The server reads the key from
  each request and does not store it.
- In Claude Code and Codex, the plugin reads the key from the `ARK_API_KEY` environment variable,
  so set it in the environment that starts the host, then start a new session:

  ```bash
  export ARK_API_KEY=<your-agent-plan-api-key>
  ```

- Installing the plugin in Claude Code, Codex, or Cursor registers the server. Claude Code reads
  the plugin's [`.mcp.json`](./plugins/byteplus-core/.mcp.json), and Codex reads
  [`.codex-plugin/mcp.json`](./plugins/byteplus-core/.codex-plugin/mcp.json), which the sync script
  generates from it. Cursor reads `.mcp.json` too and asks for `ARK_API_KEY` as a plugin variable:
  enter the key when you configure the plugin in Cursor. The Cursor setup follows Cursor's plugin
  documentation and has not been tested in Cursor.
- Nothing warns about a missing key when the session starts. With `ARK_API_KEY` unset:
  - Claude Code lists the server as `✔ Connected`, and every tool call returns
    `AuthenticationError：The API key format is incorrect.`, followed by a hint that an Agent Plan
    key is required. Claude Code sends the literal text `${ARK_API_KEY}` as the key.
  - Codex starts without the server's tools and shows no error that names the server.

  See [Troubleshooting](./docs/mcp/README.md#troubleshooting) for the full messages.
- Other hosts, such as OpenCode, Pi, and Antigravity CLI (`agy`), get only the skills from this
  toolkit, not the MCP server. Add it manually as
  shown in the next section. Any other client that supports Streamable HTTP and custom headers
  can use the same URL with an `X-Api-Key` header.

### How each host supplies the key

| Host | Plugin registers the server | How the key is supplied |
|---|---|---|
| Claude Code | Yes | `ARK_API_KEY` environment variable |
| Codex | Yes | `ARK_API_KEY` environment variable |
| Cursor | Yes | Plugin variable `ARK_API_KEY`, entered when you configure the plugin |
| OpenCode | No, add it manually | `ARK_API_KEY` environment variable (`{env:ARK_API_KEY}`) |
| Pi | No, add it manually | `ARK_API_KEY` environment variable (`${ARK_API_KEY}`) |
| Antigravity CLI (`agy`) | No, add it manually | The real key written in plain text into `~/.gemini/config/mcp_config.json`. `agy` does not read environment variables in headers. |

### Add the MCP server manually

Each configuration below was tested by calling `list_tasks` with an Agent Plan key. OpenCode, Pi,
and Codex read the key from `ARK_API_KEY`; Antigravity CLI needs the real key written into its
configuration.

OpenCode (`opencode.json` in the project, or `~/.config/opencode/opencode.json`):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "byteplus-ark": {
      "type": "remote",
      "url": "https://ark.mcp.byteplusbiz.com/mcp",
      "headers": { "X-Api-Key": "{env:ARK_API_KEY}" },
      "oauth": false
    }
  }
}
```

If `ARK_API_KEY` is not set, `opencode mcp list` reports `SSE error: Non-200 status code (405)`.

Pi (writes `~/.pi/agent/mcp.json`; keep the single quotes so the shell does not expand the key):

```bash
pi mcp add byteplus-ark --url https://ark.mcp.byteplusbiz.com/mcp --header 'X-Api-Key=${ARK_API_KEY}'
pi mcp list
```

If `ARK_API_KEY` is not set, `pi mcp list` reports that the header could not be resolved from the
environment variable.

Antigravity CLI (`agy`). `agy` sends header values exactly as written: `${ARK_API_KEY}`,
`$ARK_API_KEY`, and `{env:ARK_API_KEY}` all reach the server as literal text, and ModelArk answers
`AuthenticationError` "The API key format is incorrect." Replace the placeholder below with your
real Agent Plan key, not `${ARK_API_KEY}`, and keep the flag before the server name:

```bash
agy mcp add --header "X-Api-Key: <your-agent-plan-api-key>" byteplus-ark https://ark.mcp.byteplusbiz.com/mcp
```

The command writes the key in plain text into `~/.gemini/config/mcp_config.json`, as
`{"disabled": false, "headers": {"X-Api-Key": "…"}, "serverUrl": "https://ark.mcp.byteplusbiz.com/mcp"}`.
Keep the key out of project files that you commit.

To avoid storing the key, you can instead start the server through the third-party
[`mcp-remote`](https://www.npmjs.com/package/mcp-remote) bridge (requires Node.js). The bridge, not
`agy`, fills in the header from `ARK_API_KEY` when `agy` starts it:

```bash
agy mcp add byteplus-ark -- npx -y mcp-remote https://ark.mcp.byteplusbiz.com/mcp --header 'X-Api-Key:${ARK_API_KEY}'
```

With the bridge and `ARK_API_KEY` unset, tool calls return the same `AuthenticationError` as in
Claude Code. Installing this plugin with `agy plugin install` installs
only the skills: its Antigravity manifest leaves the server out, because `agy` would send the
`${ARK_API_KEY}` header literally. Add the server with one of the commands above.

Codex without the plugin (`~/.codex/config.toml`):

```toml
[mcp_servers.byteplus-ark]
url = "https://ark.mcp.byteplusbiz.com/mcp"
env_http_headers = { "X-Api-Key" = "ARK_API_KEY" }
```

See the [MCP tool reference](./docs/mcp/README.md#tool-reference) for all eleven tools, their
inputs, material formats, and the typical workflow.

## Directory Structure

```text
byteplus-agent-toolkit/
├── skills/core/                      # Core skill sources
├── skills/specialized/               # Generated copies of optional skills
├── plugins/byteplus-messaging/       # Optional Messaging skill source
├── plugins/byteplus-core/            # Core plugin; skills/ is a generated copy
├── scripts/                          # Sync, validation, and packaging scripts
├── docs/                             # Install guide, release notes, and MCP tool reference
├── rules/                            # Optional project rules
└── tests/
```

Edit core skills only under `skills/core/`. `plugins/byteplus-core/skills/`, the plugin manifests,
the marketplace entries, and the catalogs between `BEGIN GENERATED` / `END GENERATED` markers are
generated by `python3 scripts/sync_plugins.py` from
`skills/core/byteplus-find-skills/references/catalog.json`.

```bash
python3 scripts/sync_plugins.py
python3 scripts/validate_codex_plugin_layout.py
python3 -m unittest discover -s tests -v
```

## Project Rules

Add [`rules/byteplus-agent-rules.md`](rules/byteplus-agent-rules.md) to your project so the agent
prefers skills, grounds targets in evidence, and verifies API details. See
[rules/README.md](rules/README.md).

## License

[MIT](./LICENSE)
