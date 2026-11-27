---
name: byteplus-cli
description: >-
  Create and manage BytePlus cloud resources with the BytePlus CLI (`bp`). Use whenever the user
  asks to query, create, modify, or delete resources on BytePlus (ECS, VPC, CLB, ALB, VKE, RDS,
  Redis, IAM, and the other services `bp` bundles), mentions the `bp` command or "BytePlus CLI",
  describes an infrastructure task such as "list my ECS instances", "create a VPC", "allocate an
  EIP", needs to install `bp` or log in to BytePlus from a terminal, or hits an error from a `bp`
  command.
license: MIT
metadata:
  openclaw:
    requires:
      bins:
        - bp
    install:
      - kind: node
        package: "@byteplus/cli"
        bins: [bp]
    envVars:
      - name: BYTEPLUS_ACCESS_KEY
        required: false
      - name: BYTEPLUS_SECRET_KEY
        required: false
      - name: BYTEPLUS_SESSION_TOKEN
        required: false
      - name: BYTEPLUS_REGION
        required: false
      - name: BYTEPLUS_ENDPOINT
        required: false
      - name: BYTEPLUS_PROFILE
        required: false
      - name: BYTEPLUS_CLI_DOWNLOAD_BASE_URL
        required: false
      - name: BP_VERSION
        required: false
      - name: BP_INSTALL_DIR
        required: false
      - name: TMPDIR
        required: false
        description: Temporary directory shared by the login helper subcommands
      - name: BP_LOGIN_URL_TIMEOUT
        required: false
---

# BytePlus CLI

`bp` is the command-line entry point for BytePlus OpenAPIs:
`bp <service> <Action> [--Param value ...] [system flags]`.

## Credential safety (mandatory)

`bp` finds its credentials by itself. You never need to see them, in whole or in part.

- **Never print or dump environment variables**: no `env`, `printenv`, `set`, `export -p`, `declare -x`, `echo $BYTEPLUS_*`, no reading `/proc/*/environ`. "Pre-flight" and "environment" checks are no exception.
- **Never read `~/.byteplus/config.json`** or the login and SSO caches next to it, and never pass `--show-sensitive` to `bp configure get` or `bp configure list`.
- **No self-made redaction**: do not pipe any of the above through `sed`, `grep`, `awk` or `cut` to mask values, and do not print a prefix, suffix or length of a secret. Such filters are easy to get wrong and leak it.
- **The only credential check is `bp sts GetCallerIdentity`.** Success = usable. Failure = follow [references/auth.md](references/auth.md); do not inspect or edit the credentials to debug it.
- Never put an AccessKey, SecretKey or session token in a reply, file or log.

## Native OpenAPI essentials

Details and examples: [locate-api.md](references/locate-api.md) and [execute-api.md](references/execute-api.md).

- **Find the API**: `bp <service> 2>&1 | grep -i <keyword>` for the Action, `bp 2>&1 | grep -i <keyword>` for the service, then `python3 scripts/find_api.py <keyword>`. Help text goes to stderr for some commands, so keep the `2>&1`. A non-default API version is a separate command (`ecs` v2025-11-01 is `ecs20251101`).
- **Parameters**: `bp <svc> <Action> --help`; add `--detail` for write and destructive actions, or after an `Invalid*` / `Missing*` error. Never guess parameter names.
- **Shape**: API parameters are PascalCase (`--InstanceIds.1 i-xxx`, `--Tags.1.Key k`); system flags are lowercase and follow the Action (`--region`, `--profile`, `--output`, `--query`). Separate a flag from its value with a space: `--Name=value` is rejected. When `--help` shows a `JSON Form`, the action takes a JSON body: pass the flags or one `--body '{...}'`, never both.
- **Output**: keep the default `json` for your own reading; `--query '<JMESPath from Result.>'` with `--output text` to capture IDs, `--output table` to show lists to the user. Do not use `--output off` on `Create*` / `Run*` / `Allocate*`.
- **Errors**: a failed call exits non-zero and prints `<Code>: <Message>` with the status code and request ID on stderr, not a JSON body. Read [errors.md](references/errors.md) before diagnosing.
- **API missing from `bp`** (`unknown service`, `is not a supported action`): `--force` with `--version`, plus `--endpoint` for an unknown service. Take the version, method and parameters from `python3 scripts/find_api.py --describe <service> <Action>`.
- **Async resources**: poll the `Describe*` call with a deadline until the target status; take the status names from `--help --detail`.

## References

Read the reference for your step before acting on it.

- Install or upgrade `bp`: [install.md](references/install.md)
- Credentials, profiles, login: [auth.md](references/auth.md); Console Login procedure: [console-login.md](references/console-login.md)
- Confirmation rules and DryRun: [safety.md](references/safety.md)
- Find the API, parameters, `--force`: [locate-api.md](references/locate-api.md)
- System flags, parameters, `--output` / `--query`, polling: [execute-api.md](references/execute-api.md)
- CLI and API errors: [errors.md](references/errors.md)

## Mandatory rules

1. **Version** — before any other `bp` command in a task, run `bp version` and require `bp >= 1.0.23`. Missing or older: [references/install.md](references/install.md).
2. **Read-only by default** — change resources only when the user explicitly asks.
3. **Confirm changes** — `bp` runs whatever it is given, so these rules are the only gate. `Describe*` / `List*` / `Get*` / `Query*` run directly. `Create*` / `Run*` / `Allocate*` / `Attach*` / `Associate*` / `Authorize*`: show the full command and wait for confirmation. `Delete*` / `Terminate*` / `Release*` / `Revoke*` / `Modify*` / `Stop*` / `Detach*`: show the command and its impact; confirmation is required. Read [references/safety.md](references/safety.md) before any write or destructive call.
4. **Profile and region** — never choose or switch them yourself. Pass `--profile` / `--region` only when the user selected one or a login step told you to, then keep it for the conversation.
5. **Login** — never call `bp login` directly and never ask the user to run it. Read [references/auth.md](references/auth.md) and use `scripts/bp_login_remote.sh`, also when a session expires mid-task.
6. **Stay inside `bp`** — use only commands and flags that `bp --help` or `bp <service> <Action> --help` lists. Take regions, service names, and error meanings from BytePlus sources; do not carry them over from another cloud.

## Native OpenAPI execution flow

```text
1. bp version (rule 1)
2. Run `bp sts GetCallerIdentity`. This IS the credential check: do not look at environment
   variables or config files. Report the identity and region.
3. Is the user querying or changing something?
4. Locate the API: bp <service> 2>&1 | grep -> scripts/find_api.py -> --force if bp lacks it
5. Parameters: --help; --help --detail for write and destructive actions
6. Dependent IDs: Describe*/List* with --query
7. Read  -> execute and show results (--output table for lists)
   Write -> show the command -> DryRun if supported -> user confirms -> execute
8. Parse the response and report; on failure read references/errors.md
```

Credential reminder: never run `env`, `printenv`, `set`, `export -p` or `echo $BYTEPLUS_*`, with or without a `sed`/`grep` filter, never read `~/.byteplus/config.json`, and never pass `--show-sensitive`. `bp sts GetCallerIdentity` is the only credential check; if it fails, follow references/auth.md instead of inspecting the credentials.
