#!/usr/bin/env python3
# Copyright (c) 2026 BytePlus
# SPDX-License-Identifier: MIT
"""Find and read pages of the official BytePlus documentation.

docs.byteplus.com publishes an index for agents: one file that lists every
documentation library (one per product), one index per library that lists its
pages, and a Markdown copy of every page. This script searches those indexes
and prints pages, so no web search tool and no browser is needed.

    python3 search_docs.py products [<keyword> ...]
    python3 search_docs.py search <library> <keyword> [<keyword> ...] [--limit N]
    python3 search_docs.py read <page> [--max-chars N]

<library> is a library code from `products` (for example `ecs`), or a product
name that matches exactly one library. <page> is a page URL from `search`, a
docs.byteplus.com page link, or `<library>/<page-code>`.

Every keyword must match; matching ignores case. Indexes are cached in the
system temporary directory for a day; pass --refresh to read them again.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

DOCS_HOST = "docs.byteplus.com"
INDEX_URL = "https://%s/docs/en/llms.txt" % DOCS_HOST
LIBRARY_INDEX_URL = "https://%s/docs/en/%%s/llms.txt" % DOCS_HOST
PAGE_MARKDOWN_URL = "https://%s/docs/en/%%s/%%s.md" % DOCS_HOST
PAGE_URL = "https://%s/en/docs/%%s/%%s" % DOCS_HOST
USER_AGENT = "byteplus-knowledge-search-skill/1.0"
TIMEOUT_SECONDS = 30
CACHE_TTL_SECONDS = 24 * 60 * 60
ENTRY_RE = re.compile(r"^- \[(?P<title>.+)\]\((?P<url>https://[^)\s]+)\)\s*(?::\s*(?P<summary>.*))?$")
LIBRARY_URL_RE = re.compile(r"^https://docs\.byteplus\.com/docs/en/(?P<code>[^/]+)/llms\.txt$")
PAGE_MD_RE = re.compile(r"^https://docs\.byteplus\.com/docs/en/(?P<library>[^/]+)/(?P<page>.+)\.md$")
PAGE_HTML_RE = re.compile(
    r"^https://docs\.byteplus\.com/(?:en/)?docs/(?P<library>[^/?#]+)/(?:doc/)?(?P<page>[^?#]+?)/?(?:[?#].*)?$"
)
SHORT_PAGE_RE = re.compile(r"^(?P<library>[A-Za-z0-9_.-]+)/(?P<page>[^\s?#]+)$")


class DocsError(Exception):
    """A documentation index or page could not be read."""

    def __init__(self, message: str, not_found: bool = False) -> None:
        super().__init__(message)
        self.not_found = not_found


def fetch_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.read().decode("utf-8", "replace").lstrip("﻿")
    except urllib.error.HTTPError as error:
        if error.code in (403, 404):
            raise DocsError("not found: %s" % url, not_found=True)
        raise DocsError("HTTP %s from %s" % (error.code, url))
    except (urllib.error.URLError, OSError) as error:
        raise DocsError("cannot read %s: %s" % (url, error))


def cache_file(url: str) -> str:
    uid = os.getuid() if hasattr(os, "getuid") else "user"
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    return os.path.join(tempfile.gettempdir(), "byteplus-docs-%s-%s.txt" % (uid, digest))


def cached_text(url: str, refresh: bool) -> str:
    path = cache_file(url)
    if not refresh:
        try:
            if time.time() - os.path.getmtime(path) < CACHE_TTL_SECONDS:
                with open(path, encoding="utf-8") as handle:
                    return handle.read()
        except OSError:
            pass
    text = fetch_text(url)
    try:
        with open(path + ".tmp", "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(path + ".tmp", path)
    except OSError:
        pass  # The cache only saves time.
    return text


def parse_libraries(index_text: str) -> list[dict]:
    libraries = []
    category = ""
    for line in index_text.splitlines():
        if line.startswith("## "):
            category = line[3:].strip()
            continue
        entry = ENTRY_RE.match(line.strip())
        if not entry:
            continue
        library = LIBRARY_URL_RE.match(entry.group("url"))
        if not library:
            continue
        libraries.append(
            {
                "library": library.group("code"),
                "name": entry.group("title").strip(),
                "category": category,
                "summary": (entry.group("summary") or "").strip(),
            }
        )
    return libraries


def parse_pages(library_text: str) -> list[dict]:
    pages = []
    for line in library_text.splitlines():
        entry = ENTRY_RE.match(line.strip())
        if not entry:
            continue
        page = PAGE_MD_RE.match(entry.group("url"))
        if not page:
            continue
        pages.append(
            {
                "title": entry.group("title").strip(),
                "url": PAGE_URL % (page.group("library"), page.group("page")),
                "markdown_url": entry.group("url"),
                "summary": (entry.group("summary") or "").strip(),
            }
        )
    return pages


def all_match(keywords: list[str], *fields: str) -> bool:
    haystack = " ".join(fields).lower()
    return all(keyword.lower() in haystack for keyword in keywords)


def shorten(text: str, limit: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def load_libraries(refresh: bool) -> list[dict]:
    libraries = parse_libraries(cached_text(INDEX_URL, refresh))
    if not libraries:
        raise DocsError("no documentation library found in %s" % INDEX_URL)
    return libraries


def resolve_library(wanted: str, libraries: list[dict]) -> dict:
    folded = wanted.lower()
    exact = [item for item in libraries if item["library"].lower() == folded]
    if len(exact) == 1:
        return exact[0]
    by_name = [item for item in libraries if item["name"].lower() == folded]
    if len(by_name) == 1:
        return by_name[0]
    partial = [
        item
        for item in libraries
        if folded in item["library"].lower() or folded in item["name"].lower()
    ]
    if len(partial) == 1:
        return partial[0]
    if not partial:
        raise DocsError(
            "no documentation library matches %r. List them with: search_docs.py products" % wanted,
            not_found=True,
        )
    raise DocsError(
        "%r matches several libraries: %s. Pass one library code."
        % (wanted, ", ".join(item["library"] for item in partial)),
        not_found=True,
    )


def run_products(args: argparse.Namespace) -> int:
    libraries = load_libraries(args.refresh)
    found = [
        item
        for item in libraries
        if all_match(args.keywords, item["library"], item["name"], item["category"], item["summary"])
    ]
    if args.json:
        print(json.dumps(found, indent=2))
        return 0
    if not found:
        print("No documentation library matches %r." % " ".join(args.keywords))
        return 0
    # A keyword in the name or code outranks a keyword that only the summary mentions.
    found.sort(
        key=lambda item: (
            0 if all_match(args.keywords, item["library"], item["name"]) else 1,
            item["category"],
            item["name"].lower(),
        )
    )
    width = max(len(item["library"]) for item in found)
    for item in found:
        print("%s  %s  [%s]" % (item["library"].ljust(width), item["name"], item["category"]))
    print("\nNext: search_docs.py search <library> <keyword> ...")
    return 0


def run_search(args: argparse.Namespace) -> int:
    library = resolve_library(args.library, load_libraries(args.refresh))
    pages = parse_pages(cached_text(LIBRARY_INDEX_URL % library["library"], args.refresh))
    found = [page for page in pages if all_match(args.keywords, page["title"], page["summary"])]
    found.sort(
        key=lambda page: (
            0 if all_match(args.keywords, page["title"]) else 1,
            0 if any(keyword.lower() in page["title"].lower() for keyword in args.keywords) else 1,
            len(page["title"]),
        )
    )
    shown = found[: args.limit]
    if args.json:
        print(json.dumps(shown, indent=2))
        return 0
    print("Library: %s (%s), %d pages" % (library["name"], library["library"], len(pages)))
    if not shown:
        print(
            "No page matches %r. Try fewer or different keywords: the product's own "
            "term, a console label, or an API action name." % " ".join(args.keywords)
        )
        return 0
    for page in shown:
        print("\n%s\n  %s" % (page["title"], page["url"]))
        if page["summary"]:
            print("  %s" % shorten(page["summary"], 220))
    if len(found) > len(shown):
        print("\n%d more match; add a keyword or raise --limit." % (len(found) - len(shown)))
    print("\nNext: search_docs.py read <url>")
    return 0


def page_location(target: str) -> tuple[str, str]:
    """Return (library, page code) for a page URL or a `library/page` reference."""
    target = target.strip()
    for pattern in (PAGE_MD_RE, PAGE_HTML_RE):
        match = pattern.match(target)
        if match:
            return match.group("library"), urllib.parse.unquote(match.group("page"))
    if "://" in target:
        raise DocsError(
            "%s is not a docs.byteplus.com documentation page; this script reads only that site."
            % target,
            not_found=True,
        )
    match = SHORT_PAGE_RE.match(target)
    if match:
        return match.group("library"), match.group("page")
    raise DocsError(
        "cannot tell which page %r is. Pass a page URL or <library>/<page-code>." % target,
        not_found=True,
    )


def run_read(args: argparse.Namespace) -> int:
    library, page = page_location(args.page)
    if page.endswith(".md"):
        page = page[:-3]
    markdown_url = PAGE_MARKDOWN_URL % (library, urllib.parse.quote(page))
    text = fetch_text(markdown_url)
    limit = args.max_chars
    truncated = bool(limit) and len(text) > limit
    print("Source: %s" % (PAGE_URL % (library, page)))
    print("Markdown: %s" % markdown_url)
    print("Characters: %d%s\n" % (len(text), " (showing the first %d)" % limit if truncated else ""))
    print(text[:limit] if truncated else text)
    if truncated:
        print("\n[Truncated. Rerun with a larger --max-chars, or --max-chars 0 for the whole page.]")
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Find and read official BytePlus documentation.")
    parser.add_argument("--refresh", action="store_true", help="ignore the cached indexes")
    commands = parser.add_subparsers(dest="command", required=True)

    products = commands.add_parser("products", help="list documentation libraries")
    products.add_argument("keywords", nargs="*")
    products.add_argument("--json", action="store_true")
    products.set_defaults(handler=run_products)

    search = commands.add_parser("search", help="search the pages of one library")
    search.add_argument("library")
    search.add_argument("keywords", nargs="+")
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--json", action="store_true")
    search.set_defaults(handler=run_search)

    read = commands.add_parser("read", help="print one page as Markdown")
    read.add_argument("page")
    read.add_argument(
        "--max-chars",
        type=int,
        default=20000,
        help="print at most this many characters (default 20000; 0 for no limit)",
    )
    read.set_defaults(handler=run_read)

    args = parser.parse_args(argv)
    if getattr(args, "limit", 1) < 1:
        parser.error("--limit must be at least 1")
    if getattr(args, "max_chars", 0) < 0:
        parser.error("--max-chars cannot be negative")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return args.handler(args)
    except DocsError as error:
        print("ERROR: %s" % error, file=sys.stderr)
        if not error.not_found:
            print(
                "The documentation site could not be reached. Open the page in a browser "
                "or with the host's web tools instead.",
                file=sys.stderr,
            )
        return 1


if __name__ == "__main__":
    sys.exit(main())
