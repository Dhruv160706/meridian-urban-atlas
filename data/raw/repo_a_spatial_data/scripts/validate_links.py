#!/usr/bin/env python3
"""Check distinct access/source URLs in master_catalog.csv with bounded concurrency.

HTTP 401/403/429 and 5xx responses are reported for human review, not called dead.
The checker sends HEAD first, then a small ranged GET when HEAD is unsupported,
blocked, or reports 404 (some valid sites reject HEAD). It never logs in, follows
forms, or attempts to bypass access controls.
"""
from __future__ import annotations

import argparse
import csv
import concurrent.futures
import datetime as dt
import json
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = BASE / "data" / "master_catalog.csv"
DEFAULT_OUTPUT = BASE / "data" / "link_validation.csv"

def urls_from_csv(path: Path):
    refs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for field in ("access_url", "source_metadata_url"):
                url = (row.get(field) or "").strip()
                if url.startswith(("https://", "http://")):
                    refs[url].append(row.get("id", ""))
    return refs

def request(url, method, timeout):
    headers = {"User-Agent": "SpatialDataRepository-LinkCheck/1.0 (catalog maintenance)", "Accept": "*/*"}
    if method == "GET": headers["Range"] = "bytes=0-1023"
    req = urllib.request.Request(url, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.geturl(), r.headers.get("Content-Type", "")[:100], ""
    except urllib.error.HTTPError as e:
        return e.code, e.geturl(), e.headers.get("Content-Type", "")[:100], str(e.reason)
    except Exception as e:
        return None, url, "", f"{type(e).__name__}: {e}"

def check_one(item, timeout):
    url, ids = item
    status, final, ctype, detail = request(url, "HEAD", timeout)
    if status in (403, 404, 405, 501, None):
        g_status, g_final, g_type, g_detail = request(url, "GET", timeout)
        # GET is better evidence when HEAD is blocked, unsupported, or lies about a live page.
        if g_status is not None and (status is None or g_status < 500 or status in (403, 404, 405, 501)):
            status, final, ctype, detail = g_status, g_final, g_type, g_detail
        elif status is None:
            detail = g_detail
    if status is None:
        verdict = "error / check manually"
    elif 200 <= status < 400:
        verdict = "reachable"
    elif status in (401, 403, 429):
        verdict = "access-controlled / check manually"
    elif status >= 500:
        verdict = "server error / check manually"
    elif status in (404, 410):
        verdict = "dead candidate"
    else:
        verdict = "HTTP error / check manually"
    return {"checked_at": dt.date.today().isoformat(), "url": url, "status": status or "", "verdict": verdict,
            "final_url": final, "content_type": ctype, "record_count": len(set(ids)), "record_ids": ";".join(sorted(set(ids))), "detail": detail}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--timeout", type=int, default=18)
    ap.add_argument("--limit", type=int, help="Optional URL limit for a quick sample; omit to check all unique URLs.")
    args = ap.parse_args()
    refs = urls_from_csv(args.input)
    items = sorted(refs.items())
    if args.limit: items = items[:args.limit]
    print(f"Checking {len(items)} unique URLs from {args.input}")
    start = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,args.workers)) as pool:
        results = list(pool.map(lambda x: check_one(x,args.timeout), items))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    fields = ["checked_at","url","status","verdict","final_url","content_type","record_count","record_ids","detail"]
    with args.output.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(results)
    summary = defaultdict(int)
    for r in results: summary[r["verdict"]]+=1
    print(f"Finished in {time.monotonic()-start:.1f}s. Results: {json.dumps(dict(summary),ensure_ascii=False)}")
    print(f"Wrote {args.output}")
    for r in results:
        if r["verdict"] != "reachable": print(f"{r['verdict']}: {r['status']} {r['url']} ({r['record_count']} records)")

if __name__ == "__main__": main()
