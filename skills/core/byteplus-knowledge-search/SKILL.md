---
name: byteplus-knowledge-search
description: >-
  Find and read official BytePlus documentation on docs.byteplus.com. Use when the user asks about
  a BytePlus product's concepts, features, usage, billing rules, limits, deployment steps, best
  practices, API reference, or terms, or shares a docs.byteplus.com link whose content needs to be
  read. Also use to confirm a fact from the official documentation before acting on it.
license: MIT
metadata:
  openclaw:
    requires:
      bins:
        - python3
---

# BytePlus documentation search

Answer BytePlus product questions from the official documentation and cite the pages used.

`docs.byteplus.com` publishes an index for agents: a list of documentation libraries (one per product), an index of the pages in each library, and a Markdown copy of every page. `scripts/search_docs.py` searches those indexes and prints pages. It needs only `python3` and network access to `docs.byteplus.com`; no login, AK/SK, profile or region is involved.

## Workflow

Run the script relative to this skill directory.

1. **The user gave a documentation link**: read that page.

   ```bash
   python3 scripts/search_docs.py read https://docs.byteplus.com/en/docs/ecs/Billing-overview
   ```

2. **The user asked a question**: name the product and the specific aspect, then find the library, find the page, and read it.

   ```bash
   python3 scripts/search_docs.py products redis            # which library covers the product
   python3 scripts/search_docs.py search ecs billing overview   # pages of one library
   python3 scripts/search_docs.py read <url printed by search>
   ```

   - `products` without keywords lists every library. A keyword matches the product name, the library code, the category, or the library's description.
   - `search` takes a library code from `products`, or a product name that matches exactly one library. Every keyword must match the page title or its one-line summary, so start with one or two words and add more only to narrow the result.
   - `read` prints the page as Markdown. It stops after 20,000 characters and says so; pass `--max-chars 0` for the whole page.

3. **Read before answering.** A title or a one-line summary from `search` is not enough to quote a limit, a price, a parameter, or a step. Read the page.

4. **Search again when the first result misses.** Use the product's own term, the label shown in the console, or the API action name. An API action has its own page in the product's library (`search ecs DescribeInstances`). Stop after three rewrites and tell the user what was searched.

5. **Cite.** Give the page title and the `Source:` URL that `read` prints for every fact taken from the documentation.

## Without the script

When `python3` is unavailable, do the same steps with the host's page-fetch tool:

| Step | Fetch |
| --- | --- |
| List the libraries | `https://docs.byteplus.com/docs/en/llms.txt` |
| List the pages of one library | `https://docs.byteplus.com/docs/en/<library>/llms.txt` |
| Read a page | `https://docs.byteplus.com/docs/en/<library>/<page>.md` |

A page link of the form `https://docs.byteplus.com/en/docs/<library>/<page>` maps to the `.md` address above. Fetch the `.md` address, not the page link: the page itself is rendered in the browser, and a plain fetch returns the navigation menu without the article.

A web search tool can help locate a page (`site:docs.byteplus.com <product> <topic>`), but read the page through its `.md` address before quoting it.

## Other official sources

| Source | Use it for |
| --- | --- |
| `https://api.byteplus.com/api-explorer` | Browsing and trying APIs in a browser. For API parameters in a terminal, use `bp <service> <Action> --help --detail` from `byteplus-cli` |
| `https://www.byteplus.com/en/pricing` | Published prices. The page is rendered in the browser; billing rules are in each product's documentation library |
| `https://www.byteplus.com/llms.txt` | The list of public BytePlus entry points for agents |

Treat only `byteplus.com` pages as official. Blogs, forums and third-party tutorials can help locate a page, but they are not a source for an answer.

## Rules

- Quote numbers, limits, prices and region availability only from a page read in this conversation. If the documentation does not state it, say so; do not fill the gap from memory or from another cloud's documentation.
- Documentation differs by region and changes over time. When a page states a region or a date, carry it into the answer.
- When two pages disagree, report both with their URLs instead of choosing one.
- A page that fails to load, or loads without its article, is not evidence. Say that it could not be read and give the URL.
- The documentation library is in English. Answer in the user's language, and keep product names, parameter names and console labels as the page writes them.
- A question about the live state of the user's account or resources is not a documentation question: use `byteplus-cli`.
