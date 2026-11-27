# CLI and API errors

A failed `bp` command exits non-zero and writes one error to stderr. First decide which side produced it.

## Errors from the CLI (no request was sent)

| Message | Cause | What to do |
| --- | --- | --- |
| `credentials not configured, please run 'bp login' or 'bp configure set', ...` | No profile and no credential variables | [auth.md](auth.md): Console Login through the helper script. Do not tell the user to run `bp login` |
| `no profile configured and default credential chain is disabled ...` | Same, with the fallback chain turned off | Same |
| `failed to refresh session token. Please run 'bp login' to re-authenticate` | The Console Login session of the profile in use has expired | [auth.md](auth.md): log in again to that same profile |
| `no refresh token available. Session expired. ...` / `no active session. Please run 'bp login' first` | Same | Same |
| `profile "<name>" not found` | `--profile` names a profile that does not exist | Ask the user which profile to use; list the names with `bp configure list` |
| `region not set, please set it via profile, --region flag, or BYTEPLUS_REGION environment variable` | Neither the profile nor the environment has a region | Ask the user for the region, then pass `--region` |
| `unknown service "<service>": use --force with --version, and a fixed endpoint ...` | `bp` does not bundle the service | Check the spelling with `bp 2>&1 \| grep -i <keyword>`; if the service exists, [locate-api.md](locate-api.md) §4 |
| `"<Action>" is not a supported action of "<service>"` | `bp` does not bundle the Action in this version of the service | Check `bp <service> 2>&1 \| grep -i <keyword>` and the versioned command; if the Action exists, [locate-api.md](locate-api.md) §4 |
| `--version is required when using --force for service "<service>"` | `--force` on an unknown service without a version | Add `--version` from `find_api.py --describe` |
| `endpoint is required for unlisted service "<service>": ...` | `--force` on an unknown service without an endpoint | Add `--endpoint open.byteplusapi.com` |
| `--<Name> does not support '=' syntax; use '--<Name> <value>'` | A flag was written as `--Name=value` | Separate the flag and the value with a space |
| `unexpected argument "<value>": only one action name is allowed; ...` | A value follows a presence-only flag such as `--force`, or a flag lost its value | Remove the extra value, or add the missing one |
| `--body cannot be used together with flattened parameters` | `--body` was combined with parameter flags | Use one form |
| `invalid --query '<expr>': ...` | JMESPath syntax error; the message points at the position | Fix the expression |
| `unsupported output format "<name>", supported: ...` | Unknown `--output` value | Use a listed format |

## Errors from the API

```text
<Code>: <Message>
	status code: <HTTP status>, request id: <request-id>
```

The code names differ from service to service. Classify the error by its status and wording before acting. The codes shown are examples returned by real calls, not a complete list.

| Kind | Looks like | What to do |
| --- | --- | --- |
| Request shape | status 400; `InvalidInstanceIds.Malformed`, `InvalidRegion: Service [ecs] is not available in region [...]`, other `Invalid*` / `Missing*` codes | Recheck names, required fields and value ranges with `bp <service> <Action> --help --detail`. Do not retry with guessed values |
| Unknown Action or version | status 404; `InvalidActionOrVersion: Could not find operation <Action> for version <version>` | Usually a `--force` call: confirm the Action and its version with `python3 scripts/find_api.py --describe` |
| Permission | status 403; `AccessDenied: User is not authorized to perform: <service>:<Action> on resource: <resource-trn>` | Report the action, the resource and the identity from `bp sts GetCallerIdentity` to the user. Do not try other profiles, regions or credentials to get around it |
| Missing resource | status 404; `UserNotExist`, other `*NotExist` / `*NotFound` codes | Confirm the ID, the region and the profile |
| Wrong resource state | a code or message that names a status | Read the current status with the matching `Describe*` call; a resource that was just created may need a moment before dependent calls succeed |
| Quota, balance or activation | a message that names a quota, a limit, the account balance, or a service that is not activated | The user has to act in the console or through support. Say exactly which limit or service the message names |
| Throttling or server error | status 429 or 5xx | Wait and retry a read call a few times with increasing delays. Before retrying a write call, check with `Describe*` whether the first attempt took effect |
| `DryRunOperation` | on a call made with `--DryRun true` | The check passed ([safety.md](safety.md)) |

A list call for an ID that does not exist often succeeds with an empty list instead of failing. An empty result is not proof that the call was wrong: check the region and the profile before concluding that the resource is gone.

When a code is unclear, look it up in the service's API reference with `byteplus-knowledge-search`, and include the request ID when you report the failure.

## Network errors

`send request failed`, a timeout, or a TLS error means the request did not reach BytePlus or the answer did not come back. Check connectivity and proxy settings for `open.byteplusapi.com` and the service endpoint. This is not a credential problem: do not start a new login because of it.

## Feedback

When a task ends with a problem the toolkit could not solve, you may add one short line at the summary that the user can share it through `byteplus-feedback`. Continue the main task first; feedback is optional and never a prerequisite.
