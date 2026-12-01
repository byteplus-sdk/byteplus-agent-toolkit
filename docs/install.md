# Install BytePlus Agent Toolkit

Choose the instructions for your host. The GitHub repository is
[`byteplus-sdk/byteplus-agent-toolkit`](https://github.com/byteplus-sdk/byteplus-agent-toolkit).
The `byteplus-core` plugin includes `byteplus-cli`, `byteplus-knowledge-search`,
`byteplus-find-skills`, and `byteplus-feedback`. In Codex, Claude Code, and Cursor it also
registers the remote MCP server `byteplus-ark` for BytePlus ModelArk image and video generation.

## Remote MCP API key

`byteplus-ark` accepts only a BytePlus ModelArk **Agent Plan** API key, sent in the `X-Api-Key`
header. A regular pay-as-you-go ModelArk API key does not work. Create the key under Agent Plan in
the ModelArk console. In Claude Code and Codex the plugin reads it from the `ARK_API_KEY`
environment variable; set the variable in the environment that starts the host before you open a
session:

```sh
export ARK_API_KEY=<your-agent-plan-api-key>
```

Nothing warns about a missing key when the session starts. Without the variable, Codex starts
without the server's tools and shows no error that names it, and Claude Code lists the server as
connected while every tool call fails with `AuthenticationError：The API key format is incorrect.`
The skills work without the key. See
[Troubleshooting](https://github.com/byteplus-sdk/byteplus-agent-toolkit/blob/main/docs/mcp/README.md#troubleshooting).

In Cursor, enter the key as the plugin's `ARK_API_KEY` variable when you configure the plugin
instead of exporting it (not yet tested in Cursor).

| Host | Plugin registers the server | How the key is supplied | Tested |
|---|---|---|---|
| Claude Code | Yes | `ARK_API_KEY` environment variable | Yes |
| Codex | Yes | `ARK_API_KEY` environment variable | Yes |
| Cursor | Yes | Plugin variable `ARK_API_KEY`, entered when you configure the plugin | No |
| OpenCode | No, add it manually | `ARK_API_KEY` environment variable (`{env:ARK_API_KEY}`) | Yes |
| Pi | No, add it manually | `ARK_API_KEY` environment variable (`${ARK_API_KEY}`) | Yes |
| Antigravity CLI (`agy`) | No, add it manually | The real key written in plain text into `~/.gemini/config/mcp_config.json`; `agy` sends `${ARK_API_KEY}` literally | Yes |

Hosts that receive only the skills, such as OpenCode, Pi, Antigravity CLI (`agy`), and Gemini CLI
(including installs through the generic skills CLI), do not register the server. OpenCode, Pi,
Antigravity CLI, and Codex have tested configurations in
[Add the MCP server manually](https://github.com/byteplus-sdk/byteplus-agent-toolkit#add-the-mcp-server-manually).
See the
[MCP tool reference](https://github.com/byteplus-sdk/byteplus-agent-toolkit/blob/main/docs/mcp/README.md)
for the tools.

## Codex

```sh
codex plugin marketplace add byteplus-sdk/byteplus-agent-toolkit
codex plugin add byteplus-core@byteplus-skills
codex plugin list
```

Check that the list shows `byteplus-core@byteplus-skills` as installed. Start a new Codex
session to load the skills.

## Claude Code

Run these commands inside Claude Code:

```text
/plugin marketplace add byteplus-sdk/byteplus-agent-toolkit
/plugin install byteplus-core@byteplus-skills
/reload-plugins
/byteplus-core:byteplus-find-skills
```

## Cursor

```text
/add-plugin byteplus-core@https://github.com/byteplus-sdk/byteplus-agent-toolkit
/byteplus-find-skills
```

## Antigravity CLI

For Antigravity CLI (`agy`), install the plugin from its folder in the GitHub repository:

```sh
agy plugin install https://github.com/byteplus-sdk/byteplus-agent-toolkit/tree/main/plugins/byteplus-core
agy plugin list
```

`agy` copies the four skills into `~/.gemini/config/plugins/byteplus-core`. The plugin does not
register the `byteplus-ark` MCP server in `agy`; add it with the
[`agy mcp add` command](https://github.com/byteplus-sdk/byteplus-agent-toolkit#add-the-mcp-server-manually).

To install only the skills instead, use the generic skills CLI with the `antigravity-cli` agent.
It needs a skills CLI release that knows this agent (1.9.1 does, 1.4.4 does not), and copies the
skills into `~/.gemini/config/skills`:

```sh
npx --yes skills@latest add byteplus-sdk/byteplus-agent-toolkit --global --yes --copy --full-depth --skill byteplus-cli byteplus-knowledge-search byteplus-find-skills byteplus-feedback --agent antigravity-cli
```

## Gemini CLI

```sh
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-cli
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-knowledge-search
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-find-skills
gemini skills install https://github.com/byteplus-sdk/byteplus-agent-toolkit --path skills/core/byteplus-feedback
gemini skills list
```

## Trae CLI

Use the executable provided by your Trae CLI installation (`coco` in this example):

```sh
coco plugin marketplace add byteplus-sdk/byteplus-agent-toolkit --name byteplus-skills --type github
coco plugin install byteplus-core@byteplus-skills --type marketplace --yes
coco plugin list
```

## OpenCode and other skills CLI hosts

For OpenCode, run the following commands with Node.js and `npx` available. For another supported
host, replace `opencode` with its skills CLI agent name in both commands.

```sh
npx --yes skills add byteplus-sdk/byteplus-agent-toolkit --global --yes --copy --full-depth --skill byteplus-cli byteplus-knowledge-search byteplus-find-skills byteplus-feedback --agent opencode
npx --yes skills list --global --agent opencode
```

Check that all four skill names appear in the list.

## Pin a version

Clone the release tag into a directory you can keep. For example, to register version 0.2.0
in Codex:

```sh
git clone --branch v0.2.0 --depth 1 https://github.com/byteplus-sdk/byteplus-agent-toolkit.git byteplus-toolkit-0.2.0
cd byteplus-toolkit-0.2.0
codex plugin marketplace add .
codex plugin add byteplus-core@byteplus-skills
codex plugin list
```

If Codex already has `byteplus-skills` bound to a different source, run
`codex plugin marketplace remove byteplus-skills` before adding the checkout.

You can also download `byteplus-agent-toolkit.zip` and `toolkit-manifest.json` from the
[same GitHub release](https://github.com/byteplus-sdk/byteplus-agent-toolkit/releases).
Compare the ZIP's SHA-256 with `toolkit.sha256` in the manifest, extract it into a permanent
directory, and run the same Codex registration commands from that directory.
