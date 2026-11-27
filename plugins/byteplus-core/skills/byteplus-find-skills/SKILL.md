---
name: byteplus-find-skills
description: >-
  List, select, and install BytePlus skills from the byteplus-skills marketplace. Use when a
  user asks which BytePlus skill handles a task, wants to see every available skill, needs a
  skill that is not installed in the current host, or asks to install, reinstall, or check the
  installation status of a BytePlus skill. Also use as a fallback during a BytePlus operation when
  the currently loaded or installed skills cannot cover the required product, tool, or workflow:
  inspect the full catalog, select the missing capability, and install it.
license: MIT
metadata:
  openclaw:
    requires:
      bins:
        - python3
        - npx
---

# BytePlus Skills Finder

The catalog bundled with this skill lists every skill the BytePlus Agent Toolkit provides. Use it to answer "is there a skill for this?", to install a skill into the current host, and to check what is installed.

## Decision flow

1. Decide what started this: a question about skills, or a BytePlus task that reached something the loaded skills do not cover.
2. For a task in progress, keep the completed work and pause only the part that is not covered.
3. List the complete catalog. Listing does not change anything.
4. Read every name, summary and keyword, then select the smallest set of skills that covers the request. Decide yourself when the catalog gives enough information.
5. Install by exact skill name. A plugin name is a grouping in the catalog, not an install target.
6. Verify the installed state after installing. A zero exit code alone is not proof.
7. If the host cannot load a newly installed skill into the current conversation, tell the user to start a new one and to restate the task and what is already done.

## List and select

Run the script relative to this skill directory:

```bash
python3 scripts/find_skills.py list
python3 scripts/find_skills.py list --json
python3 scripts/find_skills.py info <skill-or-plugin>
```

Read the whole `list` output before selecting. `--json` adds the keywords and the Chinese summaries, which help when two skills look similar. Choose by what a skill is responsible for, not by its name alone, and install several skills only when the request crosses several responsibilities.

If no listed skill covers the request, say that the toolkit does not provide one yet, and continue with what the installed skills can do: `byteplus-cli` can locate and call supported BytePlus APIs, and `byteplus-knowledge-search` reads the official documentation. At the summary you may mention the [feedback form](https://github.com/byteplus-sdk/byteplus-agent-toolkit/issues/new?template=feedback.yml) once, so the user can describe the scenario they need. Do not install anything, log in, or restart the conversation for feedback.

## Install

```bash
python3 scripts/find_skills.py install <skill> [<skill> ...] --agent <agent-name>
python3 scripts/find_skills.py install byteplus-knowledge-search --agent codex
```

The script runs `npx skills add --skill ... --full-depth`, accepts only exact skill names, and checks every selected name with `skills list` afterwards. `--agent` is the host name the skills CLI understands (`claude-code`, `codex`, `cursor`, `opencode`, ...); omit it only when the skills CLI should detect the host itself.

- `--scope global` (default) installs for the user; `--scope project` installs into the current project.
- `--source <path-or-repository>` installs from a reviewed local checkout or another repository instead of the catalog's repository.
- `--dry-run` prints the command without running it.

By default the finder installs from `byteplus-sdk/byteplus-agent-toolkit` on GitHub. To install from a downloaded release, pass `--source` with the path to the unpacked toolkit.

Installing a skill only copies files. Any later change to cloud resources is still governed by the confirmation rules of the skill that makes it.

## Check status

```bash
python3 scripts/find_skills.py status --agent codex
```

"Installed" means the files are in the host's skill directory. It does not mean the skill is loaded in this conversation: when the host cannot load a new skill on the fly, start a new conversation.
