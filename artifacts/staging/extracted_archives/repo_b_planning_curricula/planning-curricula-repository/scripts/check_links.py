"""Check HTTP(S) links embedded in structured data; writes a status CSV."""
import argparse
import concurrent.futures
import csv
import json
import socket
import ssl
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def classify_exception(url, exc):
    reason = getattr(exc, "reason", exc)
    if isinstance(reason, ssl.SSLCertVerificationError):
        return url, "TLS_INCONCLUSIVE", url, "Inconclusive: TLS certificate chain could not be verified by this runtime"
    if isinstance(reason, (TimeoutError, socket.timeout)) or "timed out" in str(reason).lower():
        return url, "TIMEOUT", url, "Inconclusive: request timed out"
    return url, "NETWORK_ERROR", url, f"Inconclusive: network request failed ({reason})"


def collect(obj, found):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in {"url", "open_access_link"} and isinstance(v, str) and v.startswith(("http://", "https://")):
                found.add(v)
            collect(v, found)
    elif isinstance(obj, list):
        for item in obj:
            collect(item, found)


def check(url, timeout):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "PlanningCurriculaRepositoryLinkCheck/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return url, response.status, response.geturl(), "OK"
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 405, 501):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "PlanningCurriculaRepositoryLinkCheck/1.0", "Range": "bytes=0-0"})
                with urllib.request.urlopen(req, timeout=timeout) as response:
                    return url, response.status, response.geturl(), "OK (GET fallback)"
            except Exception as retry:
                code = getattr(retry, "code", "")
                if code in (401, 403):
                    return url, code, url, "Restricted / access check required"
                if isinstance(retry, urllib.error.HTTPError) and retry.code >= 500:
                    return url, retry.code, retry.geturl() or url, "Inconclusive: HTTP server error"
                return classify_exception(url, retry)
        if exc.code in (401, 403):
            return url, exc.code, exc.geturl() or url, "Restricted / access check required"
        if exc.code >= 500:
            return url, exc.code, exc.geturl() or url, "Inconclusive: HTTP server error"
        return url, exc.code, exc.geturl() or url, f"Broken: HTTP {exc.code}"
    except Exception as exc:
        return classify_exception(url, exc)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=15)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    urls = set()
    for name in ("concepts.json", "readings.json", "institutes.json", "sources.json"):
        collect(json.loads((ROOT / "data" / name).read_text(encoding="utf-8")), urls)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(check, url, args.timeout): url for url in sorted(urls)}
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    results.sort(key=lambda r: r[0])
    out = ROOT / "data" / "link_check.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["url", "http_status", "final_url", "result"])
        writer.writerows(results)
    ok = sum(r[3].startswith("OK") for r in results)
    restricted = sum(r[3].startswith("Restricted") for r in results)
    inconclusive = sum(r[3].startswith("Inconclusive") for r in results)
    broken = sum(r[3].startswith("Broken") for r in results)
    print(f"Checked {len(results)} unique URLs: {ok} reachable, {restricted} restricted, {broken} broken, {inconclusive} inconclusive; details in data/link_check.csv")
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
