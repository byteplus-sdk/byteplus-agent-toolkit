# Run an API call

```text
bp <service> <Action> [--Param value ...] [system flags]
```

System flags come after the Action, in any order relative to the parameters.

## System flags

| Flag | Purpose |
| --- | --- |
| `--profile <name>` | Use this profile for this call only |
| `--region <region>` | Send this call to another region |
| `--endpoint <host>` | Use this endpoint for this call |
| `--version <YYYY-MM-DD>` | API version; the bundled default when omitted |
| `--method GET\|POST` | HTTP method; the bundled default when omitted, otherwise `GET` |
| `--force` | Skip the metadata check ([locate-api.md](locate-api.md)); presence only |
| `--output <format>` | `json` (default), `table`, `table-num`, `text`, `yaml`, `off` |
| `--query <jmespath>` | Select part of the response before it is formatted |
| `--header Name=Value` | Add an HTTP header; repeatable |
| `--body '{...}'` | JSON request body; cannot be combined with parameter flags |

Every flag uses two hyphens and is separated from its value by a space. `--Name=value` is rejected with `does not support '=' syntax`. API parameters are PascalCase (`--Region`, `--InstanceIds.1`) and system flags are lowercase (`--region`), so they do not collide.

`--version` after an Action is the API version. The version of the CLI itself is `bp version`.

## Passing parameters

```bash
# Scalars
bp ecs DescribeInstances --Status RUNNING --MaxResults 20

# Arrays: .N index, starting at 1, without gaps
bp ecs DescribeInstances --InstanceIds.1 "$first_id" --InstanceIds.2 "$second_id"

# Arrays of objects and nested fields: dot notation
bp ecs DescribeInstances --TagFilters.1.Key env --TagFilters.1.Values.1 prod

# JSON-body actions (help shows "Parameter Form" and "JSON Form"): flags ...
bp redis DescribeDBInstances --PageNumber 1 --PageSize 10

# ... or one body, never both
bp redis DescribeDBInstances --body '{"PageNumber":1,"PageSize":10}'
```

Take every parameter name from `--help`. Quote values that contain spaces or shell characters, and keep IDs in shell variables instead of retyping them.

## Output and `--query`

| `--output` | Use |
| --- | --- |
| `json` | The full response; the form to read yourself |
| `table` / `table-num` | A list for the user; `table-num` adds a row-number column |
| `text` | Plain values, for capturing one field or a list of IDs in a shell variable |
| `yaml` | Nested detail for the user |
| `off` | Runs the call and prints nothing; only when the response is not needed |

`--query` is a JMESPath expression evaluated on the full response, so paths start at `Result.` or `ResponseMetadata.`:

```bash
# One field
bp sts GetCallerIdentity --query 'Result.AccountId' --output text

# A list for the user
bp ecs DescribeInstances \
  --query 'Result.Instances[].{Id:InstanceId,Name:InstanceName,Status:Status,Zone:ZoneId}' \
  --output table

# Filter, then capture IDs
ids=$(bp ecs DescribeInstances --query "Result.Instances[?Status=='RUNNING'].InstanceId" --output text)

# Count
bp vpc DescribeVpcs --query 'length(Result.Vpcs)' --output text
```

- Keep `json` when you need to read the response; switch to `table` or `yaml` only for what you show the user.
- `--query` selects what is printed, not what is requested. Pagination is unchanged.
- A syntax error in `--query` is reported before the request is sent.
- Do not use `--output off` on `Create*`, `Run*` or `Allocate*`: the response is the only place the new resource ID appears.

## Responses

A successful call prints JSON on stdout and exits 0:

```json
{ "ResponseMetadata": { "RequestId": "...", "Action": "...", "Region": "..." }, "Result": { } }
```

A failed call prints nothing on stdout, writes the error to stderr, and exits non-zero:

```text
AccessDenied: User is not authorized to perform: ecs:StartInstance on resource: <resource-trn>
	status code: 403, request id: <request-id>
```

Errors do not pass through `--query` or `--output`. Check the exit code, and capture stderr (`2>&1`) when you need the error text. Keep the request ID in what you report: support needs it. Next step: [errors.md](errors.md).

## Pagination

A list call returns one page. Read the pagination fields from `--help` (commonly `MaxResults` with `NextToken`, or `PageNumber` with `PageSize`) and keep requesting until the response carries no next token or the last page is short. Tell the user when a result is partial.

```bash
bp ecs DescribeInstances --MaxResults 100 --query 'Result.NextToken' --output text
bp ecs DescribeInstances --MaxResults 100 --NextToken "$token"
```

## Waiting for asynchronous resources

Creating or changing a resource often returns before the resource is ready. Poll the matching `Describe*` call until it reaches the target status, with a deadline, and stop when the call itself fails.

```text
max_attempts=40   # 40 x 30 s = 20 min; size it to the resource
for attempt in $(seq 1 "$max_attempts"); do
  if ! status=$(bp <service> Describe<Resource> --<IdParam> "$id" --query 'Result.<Path>.Status' --output text 2>&1); then
    echo "describe failed: $status"; break
  fi
  echo "$(date +%H:%M:%S) $status"
  case "$status" in
    <ready-status>) break ;;
    <failed-status>) echo "resource entered $status"; break ;;
  esac
  [ "$attempt" -eq "$max_attempts" ] && echo "timed out waiting for <ready-status>"
  sleep 30
done
```

The response path and the status names differ per product. Take them from `--help --detail` and from one real response; do not assume `Running`.
