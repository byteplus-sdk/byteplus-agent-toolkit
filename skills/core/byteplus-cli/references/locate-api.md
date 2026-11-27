# Find the API and its parameters

## 1. Find the service and the Action

```text
Service and Action known?   -> use them; go to "Parameters"
Service known, Action not?  -> bp <service> 2>&1 | grep -i <keyword>
Service not known?          -> bp 2>&1 | grep -i <keyword>
Not listed by bp?           -> python3 scripts/find_api.py <keyword> [<keyword> ...]
```

`bp` prints some help text on stderr, so keep the `2>&1` in front of `grep`.

`scripts/find_api.py` searches the public BytePlus API index, the catalog behind the API Explorer at `api.byteplus.com`. It lists every published service, API version and Action, including the ones `bp` does not bundle. Every keyword must match the Action, the service, or the API group; matching ignores case.

```text
python3 scripts/find_api.py key pair
python3 scripts/find_api.py DescribeInstances --service ecs
python3 scripts/find_api.py trail --limit 10
python3 scripts/find_api.py mysql backup --json
```

It prints `Action`, `Service`, `Version`, whether that version is the service default, the API group and the product name. The first search without `--service` reads the whole index (about 10 seconds) and caches it in the temporary directory for a day; `--refresh` rebuilds the cache.

`Service` in the output is the API service code. The `bp` command for the same service can be spelled differently: without underscores (`storage_ebs` is `storageebs`), with a suffix (`rds_mysql` is `rdsmysqlv2`), or with a version appended. Find the command with `bp 2>&1 | grep -i <product keyword>`.

## 2. API versions

`bp` gives each non-default API version its own command: the service name followed by the version without hyphens. `ecs` is the default ECS version and `ecs20251101` is ECS version 2025-11-01; `iam` and `iam20210801`, `vpc` and `vpc20250901` follow the same pattern. Use the default command unless the user asked for another version or the Action exists only there.

## 3. Parameters

| Situation | Command |
| --- | --- |
| Read action (`Describe*` / `List*` / `Get*`) | `bp <service> <Action> --help`: names, types, Required or Optional |
| Write or destructive action | `bp <service> <Action> --help --detail`: descriptions, allowed values, constraints, examples |
| An `Invalid*` or `Missing*` error | `--help --detail`, then recheck names, required fields and ranges |

```text
bp ecs DescribeInstances --help
bp ecs RunInstances --help --detail
```

`--detail` on its own does nothing; it only extends `--help`. The help text is the CLI's copy of the API reference, so no other lookup is needed for a bundled Action. It is in English.

Read the shape of the parameter list:

- A plain list of `--Name type` entries: pass each as `--Name value`.
- `--Name.N`: an array; pass `--Name.1 a --Name.2 b`, counting from 1 without gaps.
- A `Parameter Form` and a `JSON Form` section: the Action takes a JSON body. Pass the flags, or one `--body '{...}'` with the same fields, never both.

## 4. An API that `bp` does not list: `--force`

`bp` answers `unknown service "<service>"` or `"<Action>" is not a supported action of "<service>"` when its bundled metadata lacks the API. If the API exists (the user gave it, or `find_api.py` found it), call it with `--force`, which skips the metadata check. You then supply what the metadata would have:

```text
python3 scripts/find_api.py --describe <service> <Action> [--version <YYYY-MM-DD>]
```

prints the version, the HTTP method, whether parameters go in flags or in a JSON body, and the parameter list, followed by the matching `bp ... --force` command line.

```bash
bp <service> <Action> --force \
  --version <YYYY-MM-DD> \
  --endpoint open.byteplusapi.com \
  --SomeParam value
```

- **Unknown service**: `--version` and `--endpoint` are both required. Use the service code exactly as `find_api.py` prints it.
- **Known service, unknown Action**: `bp` falls back to the service's bundled version and endpoint; pass `--version` when the Action belongs to another version.
- `--method POST` when `--describe` reports `POST`; without metadata the default is `GET`.
- A JSON-body API takes `--body '{...}'`; flags and `--body` cannot be mixed.
- `--force` is a presence flag: write `--force`, not `--force true`.
- `--force` does not validate parameters. Take them from `--describe` or from the user's material; never guess them.
- The confirmation rules in [safety.md](safety.md) apply exactly as for a listed Action.

When `find_api.py` cannot reach the index, use `bp` help for bundled services and the API reference on `docs.byteplus.com` for the rest.
