# Install BytePlus Agent Toolkit

Choose the instructions for your host. The GitHub repository is
[`byteplus-sdk/byteplus-agent-toolkit`](https://github.com/byteplus-sdk/byteplus-agent-toolkit).
The `byteplus-core` plugin includes `byteplus-cli`, `byteplus-knowledge-search`,
`byteplus-find-skills`, and `byteplus-feedback`.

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

Clone the release tag into a directory you can keep. For example, to register version 0.1.0
in Codex:

```sh
git clone --branch v0.1.0 --depth 1 https://github.com/byteplus-sdk/byteplus-agent-toolkit.git byteplus-toolkit-0.1.0
cd byteplus-toolkit-0.1.0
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
