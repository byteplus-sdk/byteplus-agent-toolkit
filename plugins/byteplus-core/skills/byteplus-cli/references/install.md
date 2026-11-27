# Install or upgrade `bp`

This skill needs **`bp >= 1.0.23`**: device-code `bp login`, `--output` / `--query`, `--force`, and `--help --detail`. Older builds are not supported; upgrade instead of working around them. Before v1.0.20 the binary was named `byteplus-cli`.

```bash
bp version
```

If `bp` is missing, older than `1.0.23`, or prints no version, install or upgrade it, then run `bp version` again before any other `bp` command.

## Install

### macOS and Linux

Run the bundled installer from the `byteplus-cli` skill directory:

```sh
sh scripts/install_bp.sh
```

By default the script downloads the archive for your OS and CPU from the
[BytePlus CLI GitHub releases](https://github.com/byteplus-sdk/byteplus-cli/releases) and verifies it against the same release's `SHA256SUMS`.
It installs to `/usr/local/bin` when writable or `~/.local/bin` otherwise. If the destination is outside `PATH`, the script prints the command to add it.

| Option or variable | Effect |
| --- | --- |
| `--version <ver>` / `BP_VERSION` | Install this version instead of the latest |
| `--install-dir <dir>` / `BP_INSTALL_DIR` | Install into this directory |
| `--dry-run` | Print the version, platform, URLs and directory, and change nothing |
| `BYTEPLUS_CLI_DOWNLOAD_BASE_URL` | Download from this base URL or local mirror directory |

### Windows

Download the Windows archive for your CPU and the checksum file from the same
[BytePlus CLI GitHub release](https://github.com/byteplus-sdk/byteplus-cli/releases/latest).
Verify the archive's SHA-256, extract `bp.exe`, and add its directory to `PATH`.

## Upgrade

For a standalone GitHub installation, rerun the bundled installer on macOS or Linux, or download the new Windows archive. Use the same install directory and run `bp version` to confirm the update.

For an existing npm or Homebrew installation, `bp upgrade --yes` delegates to its package manager.

## Capability check

```bash
bp login --help 2>&1 | grep -- --no-browser
bp sts GetCallerIdentity --help 2>&1 | grep -- --output
```

Both must print a line. If either prints nothing, the binary on `PATH` is not the one just installed: check `command -v bp` and the `PATH` order.
