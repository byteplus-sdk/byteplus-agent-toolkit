# Credentials, profiles and login

## Check the identity

```bash
bp sts GetCallerIdentity
```

This is the only credential check. On success, tell the user who the caller is (`Result.Trn`, `Result.IdentityType`) and which region answered (`ResponseMetadata.Region`), then continue with the task. On failure, go to [No usable credentials](#no-usable-credentials).

## Profiles

`bp` keeps credentials in named profiles. One of them is the *current* profile, and a call without `--profile` uses it.

- The user did not select a profile: run commands without `--profile`. Do not list the profiles and pick one.
- The user selected a profile: pass `--profile <name>` on every call for the rest of the conversation, for example `bp ecs DescribeInstances --profile prod`.
- Do not infer the profile from its name, its region, its position in a list, which one worked last, or the task.
- When the identity does not fit the task, or a choice is needed, tell the user the current identity, list the profile names, and wait for their choice. `bp configure list` prints every profile with the secrets masked; show the user only the `name` values, and never add `--show-sensitive`.
- `bp configure profile --profile <name>` changes the current profile for every later call, in every terminal. Run it only when the user asks.

## Region

`--region <region>` after the Action sends that one call to another region; the response's `ResponseMetadata.Region` changes with it. Without the flag, `bp` uses the profile's region, then `BYTEPLUS_REGION`. A region override changes where the request goes, not who the caller is. Pass `--region` only when the user named a region.

## No usable credentials

`bp sts GetCallerIdentity`, or any later command, fails with one of these:

| Message | Meaning |
| --- | --- |
| `credentials not configured, please run 'bp login' or 'bp configure set', ...` | No profile and no credential variables |
| `no profile configured and default credential chain is disabled ...` | Same, with the fallback chain turned off |
| `failed to refresh session token. Please run 'bp login' to re-authenticate` | The Console Login session of the profile in use has expired |
| `no refresh token available. Session expired. ...` / `no active session. Please run 'bp login' first` | Same |
| a request to run `bp sso login` | The SSO session of the profile in use has expired; see [SSO](#sso) |

Default plan: **Console Login through `scripts/bp_login_remote.sh`**. Tell the user up front that this is what you are doing and that they can say "use AK/SK" or "use SSO" to switch, then start. Do not present a menu of login methods.

The messages above tell a human to run `bp login`. Do not pass that instruction on, and do not ask the user to run `bp login` in their own terminal: run the procedure in [console-login.md](console-login.md) yourself and hand the user only the sign-in link. This also applies when a working session expires in the middle of a task, whichever skill issued the failing command.

**Which profile to log in to.** `bp login` writes the session to one profile, and that profile becomes the current one only when no current profile exists yet.

- A session expired: log in to that same profile. It is the one you passed with `--profile`; without one, it is the current profile, named on the first line of `bp configure list` (`*** current profile: <name> ***`).
- The user fixed a profile earlier: log in to that profile.
- Otherwise pass no profile; the login lands on `default`.

When `verify` succeeds it prints `PROFILE=`, `CURRENT_PROFILE=` and a `NEXT=` line. If the two differ, add `--profile <PROFILE>` to every later `bp` call in the conversation, as `NEXT` says; plain calls would still use the other profile.

## Alternatives

Use these when the user asks, or when Console Login cannot work (no browser on any device, `start` exits 4 after an upgrade, the sign-in service is unreachable).

### AK/SK

```text
bp configure set --profile <name> --region <region> \
  --access-key <AK> --secret-key <SK>
```

For temporary credentials add `--session-token <TOKEN>`. Creating or updating a profile with `bp configure set` also makes it the current profile.

Ask the user to run this command in their own terminal instead of sending you the keys: a secret passed on a command line lands in the shell history and the process list, and a secret pasted into the conversation stays in it. For one shell session only, the user can export `BYTEPLUS_ACCESS_KEY`, `BYTEPLUS_SECRET_KEY`, `BYTEPLUS_REGION` and, for temporary credentials, `BYTEPLUS_SESSION_TOKEN` before starting the agent.

### SSO

Ask the user for the SSO start URL, then:

```text
bp configure sso-session --name <session-name> \
  --start-url https://<sso-host>/userportal \
  --region <region>

bp configure sso --profile <profile-name> --sso-session <session-name> --no-browser
```

`bp configure sso` runs a device authorization and asks for the account and role on the terminal, so the user has to run it. It does not switch the current profile: pass `--profile <profile-name>` afterwards, or let the user switch with `bp configure profile --profile <profile-name>`.

When an SSO session expires, the user refreshes it with `bp sso login --profile <profile-name> --no-browser`.

### Other credential modes

`bp configure set --mode ramrolearn|oidc|ecsrole` covers role assumption, OIDC tokens and ECS instance roles. The required fields for each mode are in `bp configure set --help`.

## Logging out

`bp logout --profile <name>` clears the cached Console Login session of one profile (`default` when omitted). Run it only when the user asks.
