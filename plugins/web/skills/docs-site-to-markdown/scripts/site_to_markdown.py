#!/usr/bin/env python3
"""Save the pages listed in a site's sitemap as Markdown files, through two Apify Actors.

Without --convert, only lists the pages and prints the maximum cost. Python 3.9+, standard library only.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.apify.com/v2"
LIST_PRICE, PAGE_PRICE = 0.0001, 0.001  # USD, Apify free plan
BATCH = 100


def call(method, path, token, body=None):
    req = urllib.request.Request(API + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            message = json.load(e)["error"]["message"]
        except Exception:
            message = e.reason
        sys.exit(f"Apify answered {e.code}: {message}")
    except urllib.error.URLError as e:
        sys.exit(f"Could not reach Apify: {e.reason}")


def run_actor(actor, body, token, max_usd):
    cap = f"{max(max_usd, 0.01):.4f}"
    run = call("POST", f"/acts/plainprobe~{actor}/runs?maxTotalChargeUsd={cap}", token, body)["data"]
    deadline = time.time() + 1800
    while run["status"] in ("READY", "RUNNING"):
        if time.time() > deadline:
            sys.exit(f"Run {run['id']} is still going after 30 minutes. See it in the Apify Console.")
        run = call("GET", f"/actor-runs/{run['id']}?waitForFinish=30", token)["data"]
    if run["status"] != "SUCCEEDED":
        sys.exit(f"Run {run['id']} ended as {run['status']}. See its log in the Apify Console.")
    return call("GET", f"/datasets/{run['defaultDatasetId']}/items?clean=true", token)


def file_name(url):
    """A flat, safe name: no folder, no '..', and a short hash so two links never share a file."""
    parts = urllib.parse.urlsplit(url)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", urllib.parse.unquote(parts.path)).strip("-")[:80] or "index"
    return f"{slug}-{hashlib.sha256(url.encode()).hexdigest()[:8]}.md"


def save_json(path, data):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(path + ".tmp", path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("site", help="domain or URL, for example docs.example.com")
    p.add_argument("--out", required=True, help="folder to write")
    p.add_argument("--include", help="keep only links matching this regular expression")
    p.add_argument("--exclude", help="drop links matching this regular expression")
    p.add_argument("--max-pages", type=int, default=100)
    p.add_argument("--convert", action="store_true", help="convert the pages (paid); without it, only list them")
    a = p.parse_args()
    if not 1 <= a.max_pages <= 5000:
        p.error("--max-pages must be between 1 and 5000")
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("APIFY_TOKEN is not set. Create a token at https://console.apify.com/settings/integrations")

    query = {"sites": [a.site], "maxUrlsPerSite": a.max_pages}
    query.update({k: v for k, v in (("include", a.include), ("exclude", a.exclude)) if v})
    rows = run_actor("sitemap-url-extractor", query, token, a.max_pages * LIST_PRICE * 1.2)
    urls = list(dict.fromkeys(r["url"] for r in rows if r.get("type") == "url"))
    if not urls:
        why = [f"{e.get('code')}: {e.get('message')}" for r in rows for e in r.get("errors") or []]
        if any(r.get("sitemapsFound") for r in rows) and not why:
            sys.exit("The sitemap was read, but no link matches --include / --exclude. Run again without them to see the links.")
        sys.exit("No page found in the sitemap. " + ("; ".join(why) or "This site may not publish one."))

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "manifest.json")
    pages = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            pages = json.load(f)["pages"]
    known = {u: pages[u]["hash"] for u in urls
             if pages.get(u, {}).get("hash") and os.path.exists(os.path.join(a.out, pages[u]["file"]))}
    print(f"{len(urls)} pages found" + (f" (stopped at --max-pages {a.max_pages}, there may be more)" if len(urls) >= a.max_pages else ""))
    for u in urls[:15]:
        print("  " + u)
    if len(urls) > 15:
        print(f"  ... and {len(urls) - 15} more")
    print(f"{len(known)} already saved. Maximum cost to convert: ${len(urls) * PAGE_PRICE:.3f}; unchanged pages are free.")
    if not a.convert:
        save_json(path, {"site": a.site, "listed": urls, "pages": pages})
        print("Nothing converted. Add --convert to write the Markdown files.")
        return

    count = {"written": 0, "unchanged": 0, "failed": 0}
    for i in range(0, len(urls), BATCH):
        part = urls[i:i + BATCH]
        body = {"urls": part, "maxCharsPerPage": 0}
        hashes = {u: known[u] for u in part if u in known}
        if hashes:
            body["knownHashes"] = hashes
        seen = set()
        for r in run_actor("url-to-markdown", body, token, len(part) * PAGE_PRICE * 1.2):
            url, status = r.get("url"), r.get("status")
            seen.add(url)
            if status == "unchanged":
                count["unchanged"] += 1
            elif status == "ok" and r.get("markdown"):
                name = file_name(url)
                head = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in
                               (("source", r.get("finalUrl") or url), ("title", r.get("title")), ("fetched_at", r.get("fetchedAt"))))
                with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
                    f.write(f"---\n{head}---\n\n{r['markdown']}\n")
                pages[url] = {"file": name, "hash": r.get("contentHash"), "title": r.get("title")}
                count["written"] += 1
            else:
                count["failed"] += 1
                error = r.get("error") or {}
                print(f"FAILED {url}: {error.get('code')} {error.get('message') or ''}")
        for u in part:
            if u not in seen:
                count["failed"] += 1
                print(f"FAILED {u}: no result returned")
        save_json(path, {"site": a.site, "listed": urls, "pages": pages})
    gone = [u for u in pages if u not in set(urls)]
    if gone:
        print(f"{len(gone)} saved pages are not in this list any more (kept):", *gone[:10], sep="\n  ")
    print(f"Done in {a.out}: {count['written']} written, {count['unchanged']} unchanged, {count['failed']} failed.")


if __name__ == "__main__":
    main()
