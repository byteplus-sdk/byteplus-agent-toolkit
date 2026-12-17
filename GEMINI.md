# BytePlus Skills (for Gemini CLI)

This extension installs the BytePlus core plugin. For BytePlus tasks, load the matching core
skill from `plugins/byteplus-core/skills/<skill-name>/SKILL.md`.

<!-- BEGIN GENERATED: skill-catalog -->
Core skills:

- `byteplus-cli` — Manage BytePlus cloud resources with the bp CLI: install it, log in, find the API, and run OpenAPI calls safely.
- `byteplus-knowledge-search` — Find and read official BytePlus documentation on docs.byteplus.com and cite the pages used.
- `byteplus-find-skills` — List the BytePlus skills in this toolkit, install the ones a task needs, and check what is installed.
- `byteplus-feedback` — Draft and, with the user's approval, submit redacted feedback on skill problems, missing capabilities, scenarios, and successful workflows, without blocking the main task.

Optional catalogued skills:

- `byteplus-messaging` — `byteplus-messaging`; Draft international SMS and WhatsApp templates, submit confirmed SMS sends and scheduled batches, and check delivery. WhatsApp sending is excluded.
<!-- END GENERATED: skill-catalog -->

When an active BytePlus task exceeds the capabilities of the currently loaded or installed skills,
load `byteplus-find-skills` and follow its discovery and installation workflow. Install the exact
selected skills, not their owning plugins.

Trigger on BytePlus keywords, `bp` commands, or `BYTEPLUS_ACCESS_KEY` / `BYTEPLUS_SECRET_KEY` /
`BYTEPLUS_REGION` usage.
