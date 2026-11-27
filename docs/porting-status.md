# BytePlus toolkit 0.1.0 release notes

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

Push a tag that matches the version in `package.json`, such as `v0.1.0`. The GitHub Actions
workflow validates the catalog and tests, builds the five assets, and attaches them to a
stable GitHub Release. It downloads the published assets, compares them with the build, and
checks the archives and marketplace layout. The repository must allow Actions and grant its automatic
token `contents: write`. Enable Issues for the feedback form.
