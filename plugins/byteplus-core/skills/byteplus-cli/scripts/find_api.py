#!/usr/bin/env python3
# Copyright (c) 2026 BytePlus
# SPDX-License-Identifier: MIT
"""Search the BytePlus API index and print the definition of one API.

The index is the public catalog behind the BytePlus API Explorer
(https://api.byteplus.com/api-explorer). It lists every published service,
API version, and action, including the ones `bp` does not bundle yet.

Search (every keyword must match; matching ignores case):

    python3 find_api.py <keyword> [<keyword> ...] [--service <code>] [--limit N] [--json]

    python3 find_api.py DescribeInstances --service ecs
    python3 find_api.py trail
    python3 find_api.py key pair --limit 5

Describe one action (HTTP method, parameter style, parameters):

    python3 find_api.py --describe <service> <Action> [--version <YYYY-MM-DD>] [--json]

    python3 find_api.py --describe cloud_trail DescribeTrails

The first search without --service reads the whole index, which takes about
10 seconds; the result is cached in the system temporary directory for a day.
Pass --refresh to rebuild the cache.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://api.byteplus.com/api/common/explorer"
USER_AGENT = "byteplus-cli-skill/1.0"
TIMEOUT_SECONDS = 20
CACHE_TTL_SECONDS = 24 * 60 * 60
MAX_WORKERS = 8
FORCE_ENDPOINT = "open.byteplusapi.com"


class ApiIndexError(Exception):
    """The API index could not be read, or does not hold what was asked for."""

    def __init__(self, message: str, not_found: bool = False) -> None:
        super().__init__(message)
        self.not_found = not_found


def fetch(path: str, **query: str) -> dict:
    url = "%s/%s" % (BASE_URL, path)
    if query:
        url += "?" + urllib.parse.urlencode(query)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            payload = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = ""
        try:
            body = json.loads(error.read())
            detail = body.get("ResponseMetadata", {}).get("Error", {}).get("Message", "")
        except (ValueError, OSError):
            pass
        if error.code == 404:
            raise ApiIndexError(detail or "not found: %s" % url, not_found=True)
        raise ApiIndexError("HTTP %s from %s%s" % (error.code, url, ": " + detail if detail else ""))
    except (urllib.error.URLError, OSError, ValueError) as error:
        raise ApiIndexError("cannot read %s: %s" % (url, error))
    result = payload.get("Result")
    if not isinstance(result, dict):
        raise ApiIndexError("unexpected response from %s" % url)
    return result


def list_services() -> list[dict]:
    services = []
    for category in fetch("services").get("Categories", []):
        for service in category.get("Services", []):
            code = service.get("ServiceCode")
            if code:
                services.append(
                    {
                        "service": code,
                        "name": service.get("ServiceCn", ""),
                        "category": category.get("CategoryName", ""),
                    }
                )
    return services


def list_versions(service: str) -> list[dict]:
    return [
        {"version": item["Version"], "default": bool(item.get("IsDefault"))}
        for item in fetch("versions", ServiceCode=service).get("Versions", [])
        if item.get("Version")
    ]


def list_actions(service: dict) -> list[dict]:
    rows = []
    for version in list_versions(service["service"]):
        groups = fetch(
            "apis", ServiceCode=service["service"], APIVersion=version["version"]
        ).get("Groups", [])
        for group in groups:
            for api in group.get("Apis", []):
                if not api.get("Action"):
                    continue
                rows.append(
                    {
                        "action": api["Action"],
                        "service": service["service"],
                        "service_name": service["name"],
                        "version": version["version"],
                        "default_version": version["default"],
                        "group": group.get("Name", ""),
                    }
                )
    return rows


def cache_path() -> str:
    uid = os.getuid() if hasattr(os, "getuid") else "user"
    return os.path.join(tempfile.gettempdir(), "byteplus-api-index-%s.json" % uid)


def load_cache() -> list[dict] | None:
    try:
        with open(cache_path(), encoding="utf-8") as handle:
            cached = json.load(handle)
    except (OSError, ValueError):
        return None
    if time.time() - cached.get("created", 0) > CACHE_TTL_SECONDS:
        return None
    rows = cached.get("rows")
    return rows if isinstance(rows, list) else None


def save_cache(rows: list[dict]) -> None:
    path = cache_path()
    try:
        with open(path + ".tmp", "w", encoding="utf-8") as handle:
            json.dump({"created": time.time(), "rows": rows}, handle)
        os.replace(path + ".tmp", path)
    except OSError:
        pass  # The cache only saves time; a read-only temp directory is fine.


def build_index(services: list[dict]) -> tuple[list[dict], list[str]]:
    rows: list[dict] = []
    failed: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(list_actions, service): service for service in services}
        for future in concurrent.futures.as_completed(futures):
            try:
                rows.extend(future.result())
            except ApiIndexError:
                failed.append(futures[future]["service"])
    rows.sort(key=lambda row: (row["service"].lower(), row["version"], row["action"]))
    return rows, sorted(failed)


def select_services(services: list[dict], wanted: str) -> list[dict]:
    folded = wanted.lower().replace("_", "").replace("-", "")
    exact = [
        service
        for service in services
        if service["service"].lower().replace("_", "") == folded
    ]
    if exact:
        return exact
    return [
        service
        for service in services
        if folded in service["service"].lower().replace("_", "")
        or wanted.lower() in service["name"].lower()
    ]


def matches(row: dict, keywords: list[str]) -> bool:
    haystack = " ".join(
        (row["action"], row["service"], row["service_name"], row["group"])
    ).lower()
    return all(keyword.lower() in haystack for keyword in keywords)


def rank(row: dict, keywords: list[str]) -> tuple:
    action = row["action"].lower()
    joined = "".join(keywords).lower()
    return (
        0 if action == joined else 1,
        0 if any(keyword.lower() in action for keyword in keywords) else 1,
        0 if row["default_version"] else 1,
        row["service"].lower(),
        row["action"],
        row["version"],
    )


def print_table(rows: list[dict], columns: list[tuple[str, str]]) -> None:
    widths = {
        key: max(len(title), *(len(str(row[key])) for row in rows))
        for key, title in columns
    }
    print("  ".join(title.ljust(widths[key]) for key, title in columns).rstrip())
    print("  ".join("-" * widths[key] for key, _ in columns))
    for row in rows:
        print("  ".join(str(row[key]).ljust(widths[key]) for key, _ in columns).rstrip())


def run_search(args: argparse.Namespace) -> int:
    services = list_services()
    failed: list[str] = []
    if args.service:
        selected = select_services(services, args.service)
        if not selected:
            print("No service matches %r in the BytePlus API index." % args.service)
            return 0
        rows, failed = build_index(selected)
    else:
        rows = None if args.refresh else load_cache()
        if rows is None:
            print("Reading the BytePlus API index (about 10 seconds) ...", file=sys.stderr)
            rows, failed = build_index(services)
            if not failed:
                save_cache(rows)

    found = sorted(
        (row for row in rows if matches(row, args.keywords)),
        key=lambda row: rank(row, args.keywords),
    )
    shown = found[: args.limit]
    if failed:
        print(
            "WARNING: could not read these services, results may be incomplete: %s"
            % ", ".join(failed),
            file=sys.stderr,
        )
    if args.json:
        print(json.dumps(shown, indent=2))
        return 0
    if not shown:
        print("No API matches %r." % " ".join(args.keywords))
        return 0
    display = [
        dict(row, default="yes" if row["default_version"] else "") for row in shown
    ]
    print_table(
        display,
        [
            ("action", "Action"),
            ("service", "Service"),
            ("version", "Version"),
            ("default", "Default"),
            ("group", "Group"),
            ("service_name", "Product"),
        ],
    )
    if len(found) > len(shown):
        print(
            "\n%d more match; narrow the keywords, add --service, or raise --limit."
            % (len(found) - len(shown))
        )
    print(
        "\nService is the API service code. `bp` may name its command differently "
        "(for example without underscores, or with the version appended): confirm "
        "with `bp 2>&1 | grep -i <name>`."
    )
    return 0


def schema_type(schema: dict) -> str:
    kind = schema.get("type", "")
    if kind == "array":
        return "array[%s]" % schema_type(schema.get("items", {}) or {})
    return kind or ("object" if schema.get("properties") or schema.get("$ref") else "")


def first_line(text: str, limit: int = 100) -> str:
    line = " ".join((text or "").strip().split("\n", 1)[0].split())
    return line if len(line) <= limit else line[: limit - 3] + "..."


def describe_parameters(operation: dict, components: dict) -> tuple[str, list[dict]]:
    """Return the parameter style ("query" or "body") and the top-level parameters."""
    rows = []
    body = operation.get("requestBody", {}).get("content", {})
    if body:
        schema = next(iter(body.values())).get("schema", {})
        reference = schema.get("$ref", "")
        if reference:
            schema = components.get("schemas", {}).get(reference.rsplit("/", 1)[-1], {})
        required = set(schema.get("required", []))
        for name, item in schema.get("properties", {}).items():
            rows.append(
                {
                    "name": name,
                    "type": schema_type(item),
                    "required": "yes" if name in required else "",
                    "description": first_line(item.get("description", "")),
                }
            )
        return "body", rows
    for item in operation.get("parameters", []):
        schema = item.get("schema", {})
        rows.append(
            {
                "name": item.get("name", ""),
                "type": schema_type(schema),
                "required": "yes" if item.get("required") else "",
                "description": first_line(item.get("description", "")),
            }
        )
    return "query", rows


def run_describe(args: argparse.Namespace) -> int:
    wanted_service, action = args.describe
    services = select_services(list_services(), wanted_service)
    if len(services) != 1:
        names = ", ".join(service["service"] for service in services) or "none"
        print(
            "ERROR: %r does not name exactly one service in the BytePlus API index "
            "(matches: %s)." % (wanted_service, names),
            file=sys.stderr,
        )
        return 1
    service = services[0]["service"]
    versions = list_versions(service)
    if args.version:
        version = args.version
    else:
        version = next(
            (item["version"] for item in versions if item["default"]),
            versions[-1]["version"] if versions else "",
        )
    if not version:
        print("ERROR: %s has no published API version." % service, file=sys.stderr)
        return 1
    definition = fetch(
        "api-swagger",
        ServiceCode=service,
        Version=version,
        APIVersion=version,
        ActionName=action,
    ).get("Api", {})
    paths = definition.get("paths", {})
    if not paths:
        print(
            "ERROR: %s %s (version %s) has no definition in the index." % (service, action, version),
            file=sys.stderr,
        )
        return 1
    method, operation = next(iter(next(iter(paths.values())).items()))
    style, parameters = describe_parameters(operation, definition.get("components", {}))
    result = {
        "service": service,
        "action": action,
        "version": version,
        "versions": [item["version"] for item in versions],
        "method": method.upper(),
        "parameter_style": style,
        "parameters": parameters,
    }
    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print("Service:  %s" % service)
    print("Action:   %s" % action)
    print("Version:  %s  (published: %s)" % (version, ", ".join(result["versions"])))
    print("Method:   %s" % result["method"])
    if style == "body":
        print("Pass parameters as one JSON body: --body '{...}'")
    else:
        print("Pass parameters as flags: --Name value (arrays: --Name.1 value)")
    print()
    if parameters:
        print_table(
            parameters,
            [
                ("name", "Parameter"),
                ("type", "Type"),
                ("required", "Required"),
                ("description", "Description"),
            ],
        )
    else:
        print("No request parameters.")
    method_flag = " --method POST" if result["method"] == "POST" else ""
    print(
        "\nWhen `bp` bundles this service, use its own command and `--help`. "
        "When it does not:\n"
        "  bp %s %s --force --version %s --endpoint %s%s%s"
        % (
            service,
            action,
            version,
            FORCE_ENDPOINT,
            method_flag,
            " --body '{...}'" if style == "body" else " [--Name value ...]",
        )
    )
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Search the BytePlus API index, or describe one API.",
    )
    parser.add_argument("keywords", nargs="*", help="keywords; every one must match")
    parser.add_argument("--service", help="search only this service code or product name")
    parser.add_argument("--limit", type=int, default=20, help="rows to print (default 20)")
    parser.add_argument("--refresh", action="store_true", help="rebuild the cached index")
    parser.add_argument(
        "--describe",
        nargs=2,
        metavar=("SERVICE", "ACTION"),
        help="print the method and parameters of one action",
    )
    parser.add_argument("--version", help="API version for --describe (default: the service default)")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    if args.describe and args.keywords:
        parser.error("pass either keywords or --describe, not both")
    if not args.describe and not args.keywords:
        parser.error("pass at least one keyword, or --describe <service> <Action>")
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run_describe(args) if args.describe else run_search(args)
    except ApiIndexError as error:
        print("ERROR: %s" % error, file=sys.stderr)
        if error.not_found:
            print(
                "Check the service code, action, and version with a keyword search first.",
                file=sys.stderr,
            )
            return 1
        print(
            "The API index is unreachable. Use `bp <service> --help` for bundled "
            "services, or the official API reference on docs.byteplus.com.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
