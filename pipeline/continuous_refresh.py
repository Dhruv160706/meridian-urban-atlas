"""Continuous, safe, local-first live refresh engine for NagarLens.

Polls openly published, login-free global feeds on app open (with cooldown) or
manual Refresh button / Windows Task Scheduler:
  1. OpenAlex Open-Access Urban Planning Research (global + India, quality-filtered)
  2. World Bank Projects API v2 (global urban, transit & climate resilience operations)
  3. Reputable Urban Planning News RSS feeds (Planetizen, Next City, Cities Today,
     UN-Habitat, WRI TheCityFix — stdlib XML parsing, zero external dependencies)

Never bypasses logins/CAPTCHAs, never overwrites human-verified records,
deduplicates strictly by URL/ID, and records every run in `atlas_refresh_runs`.

Usage:
    python pipeline/continuous_refresh.py              # run full refresh
    python pipeline/continuous_refresh.py --status     # print last run JSON
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DEFAULT_DB = Path(os.environ.get("PLANNING_KNOWLEDGE_DB", str(BASE / "data" / "knowledge.sqlite")))
UA = "NagarLensContinuousRefresh/2.0 (+local urban planning atlas; respectful rate limit)"

AUTO_REFRESH_COOLDOWN_SECONDS = 900  # 15 minutes between automatic open-triggered syncs

NEWS_RSS_FEEDS = [
    ("Cities Today", "https://cities-today.com/feed/", "Global", "Transit & Policy"),
    ("Guardian Cities", "https://www.theguardian.com/cities/rss", "Global", "Urban Affairs"),
    ("ArchDaily", "https://www.archdaily.com/feed/rss/", "Global", "Urban Design"),
    ("Dezeen Architecture", "https://www.dezeen.com/architecture/feed/", "Global", "Architecture & Cities"),
    ("Smart Cities Dive", "https://www.smartcitiesdive.com/feeds/news/", "North America / Global", "Smart Cities"),
    ("Streetsblog USA", "https://usa.streetsblog.org/feed/", "North America", "Streets & Mobility"),
    ("ITDP News", "https://itdp.org/feed/", "Global South", "BRT & Active Mobility"),
    ("Railway Gazette", "https://www.railwaygazette.com/rss", "Global", "Rail & Metro"),
    ("Global Construction Review", "https://www.globalconstructionreview.com/feed/", "Global", "Megaprojects"),
    ("Urbanet", "https://www.urbanet.info/feed/", "Global South", "Urban Policy"),
    ("Citizen Matters India", "https://citizenmatters.in/feed/", "India", "Civic Planning"),
]

# Skip obvious generic/low-quality or typo venues from automated scholarly feeds
BLOCKED_VENUE_PATTERNS = re.compile(
    r"interantional journal|ijmr|ijsrem|ijraset|irjet|ssrn electronic|researchgate|preprint",
    re.I,
)

_REFRESH_LOCK = threading.Lock()
_REFRESH_RUNNING = False


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def today_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _strip_html(text: str | None, limit: int = 260) -> str:
    if not text:
        return ""
    s = re.sub(r"<[^>]+>", " ", text)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return (s[:limit].rstrip() + "…") if len(s) > limit else s


def _stable_id(prefix: str, key: str) -> str:
    return f"{prefix}-{hashlib.sha256(key.encode('utf-8')).hexdigest()[:16]}"


def _iso_date_from_rss(raw: str | None) -> str:
    if not raw:
        return today_iso()
    try:
        return parsedate_to_datetime(raw.strip()).strftime("%Y-%m-%d")
    except Exception:
        m = re.search(r"(20\d{2}-\d{2}-\d{2})", raw)
        return m.group(1) if m else today_iso()


def ensure_refresh_tables(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS atlas_refresh_runs (
            run_id TEXT PRIMARY KEY,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            status TEXT NOT NULL,
            trigger_source TEXT NOT NULL,
            new_research INTEGER DEFAULT 0,
            new_projects INTEGER DEFAULT 0,
            new_news INTEGER DEFAULT 0,
            sources_checked INTEGER DEFAULT 0,
            summary TEXT,
            details_json TEXT
        )"""
    )
    # Backwards-compat column add for DBs created by v1
    cols = {r[1] for r in conn.execute("PRAGMA table_info(atlas_refresh_runs)").fetchall()}
    if "new_news" not in cols:
        conn.execute("ALTER TABLE atlas_refresh_runs ADD COLUMN new_news INTEGER DEFAULT 0")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS atlas_news (
            news_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_url TEXT NOT NULL UNIQUE,
            published_date TEXT,
            region TEXT,
            topic TEXT,
            summary TEXT,
            fetched_at TEXT NOT NULL
        )"""
    )
    conn.commit()


def _fetch_bytes(url: str, timeout: float = 12.0, accept: str = "*/*"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None, f"HTTP {resp.status}"
            return resp.read(2_500_000), None
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, ValueError) as exc:
        return None, str(exc)[:140]


def _fetch_json(url: str, timeout: float = 14.0):
    raw, err = _fetch_bytes(url, timeout=timeout, accept="application/json")
    if err or not raw:
        return None, err
    try:
        return json.loads(raw.decode("utf-8", errors="replace")), None
    except json.JSONDecodeError:
        return None, "invalid JSON"


def _sync_openalex_research(conn: sqlite3.Connection) -> tuple[int, str]:
    """Fetch recent global & India open-access urban planning papers (no API key)."""
    queries = [
        "urban planning climate resilience transit oriented development",
        "spatial planning housing affordability India cities",
        "bus rapid transit urban heat island walkability GIS",
    ]
    stamp = utcnow()
    today = today_iso()
    added = 0
    ok_any = False
    for q in queries:
        params = urllib.parse.urlencode({
            "search": q,
            "filter": f"is_oa:true,type:article,language:en,from_publication_date:2025-01-01,to_publication_date:{today}",
            "sort": "publication_date:desc",
            "per-page": "15",
        })
        data, err = _fetch_json(f"https://api.openalex.org/works?{params}")
        if err or not isinstance(data, dict):
            continue
        ok_any = True
        for w in data.get("results", []):
            title = (w.get("title") or "").strip()
            src_url = (w.get("doi") or w.get("id") or "").strip()
            if not title or len(title) < 12 or not src_url.startswith("http"):
                continue
            if sum(1 for ch in title if ord(ch) > 127) > max(4, len(title) * 0.15):
                continue
            if not re.search(r"\b(urban|city|cities|transit|metro|rail|housing|zoning|land use|spatial|planning|mobility|walkab|climate|flood|heat|resilien|municip|corridor|tod|street|pedestrian)\b", title, re.I):
                continue
            venue = (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "").strip()
            if not venue or BLOCKED_VENUE_PATTERNS.search(venue):
                continue
            rid = _stable_id("oa", src_url)
            if conn.execute(
                "SELECT 1 FROM atlas_research_outputs WHERE research_id=? OR source_url=?",
                (rid, src_url),
            ).fetchone():
                continue
            pub_date = (w.get("publication_date") or "")[:10] or today
            concepts = [c.get("display_name") for c in (w.get("concepts") or [])[:4] if c.get("display_name")] or ["urban planning"]
            summary = f"Auto-discovered via OpenAlex ({pub_date}) in {venue}."
            conn.execute(
                """INSERT OR IGNORE INTO atlas_research_outputs
                  (research_id,title,output_type,publisher,publication_date,themes_json,geography,
                   open_access_status,source_url,source_reported_date,date_accessed,last_checked_date,
                   verification_status,evidence_summary,license_or_reuse_terms,created_at,updated_at)
                  VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (rid, title[:480], "Journal article (OA)", venue[:180], pub_date, json.dumps(concepts),
                 "Global / comparative" if "India" not in q else "India / comparative", "Open Access",
                 src_url, pub_date, today, today, "Single-Source", summary,
                 "Metadata & source link only; check publisher reuse terms.", stamp, stamp),
            )
            conn.execute(
                "INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
                (_stable_id("ev", f"oa-{rid}"), "research", rid, "auto_refresh",
                 f"OA research · {venue[:60]}", title[:240], src_url, pub_date, stamp, "Single-Source"),
            )
            added += 1
    conn.commit()
    return added, (f"OpenAlex OK (+{added})" if ok_any else "OpenAlex offline/skipped")


def _sync_world_bank_projects(conn: sqlite3.Connection) -> tuple[int, str]:
    """Fetch recent global + India urban, transport, and climate projects from World Bank API v2."""
    queries = [
        {"format": "json", "qterm": "urban transport metro resilience", "rows": "18", "os": "0", "sort": "boardapprovaldate"},
        {"format": "json", "countrycode_exact": "IN", "qterm": "urban planning water transport", "rows": "14", "os": "0"},
        {"format": "json", "qterm": "climate resilient cities housing", "rows": "14", "os": "0", "sort": "boardapprovaldate"},
    ]
    stamp = utcnow()
    today = today_iso()
    added = 0
    ok_any = False
    for qp in queries:
        data, err = _fetch_json("https://search.worldbank.org/api/v2/projects?" + urllib.parse.urlencode(qp))
        if err or not isinstance(data, dict):
            continue
        projects = data.get("projects") or {}
        if not isinstance(projects, dict):
            continue
        ok_any = True
        for wb_id, item in projects.items():
            if not isinstance(item, dict):
                continue
            title = (item.get("project_name") or "").strip()
            if not title:
                continue
            src_url = (item.get("url") or f"https://projects.worldbank.org/en/projects-operations/project-detail/{wb_id}").strip()
            pid = _stable_id("wb", str(wb_id))
            if conn.execute("SELECT 1 FROM atlas_projects WHERE project_id=? OR source_url=?", (pid, src_url)).fetchone():
                continue
            raw_status = str(item.get("status") or "").lower()
            status = "Completed" if "closed" in raw_status else "Under Construction" if "active" in raw_status else "Proposed" if "pipeline" in raw_status else "Status Unclear"
            sector = (item.get("sector1") or {}).get("Name") if isinstance(item.get("sector1"), dict) else "Urban and regional planning"
            sector = str(sector or "Urban and regional planning")[:140]
            country = str(item.get("countryname") or "Global")
            if isinstance(item.get("countryname"), list) and item["countryname"]:
                country = str(item["countryname"][0])
            reported = str(item.get("boardapprovaldate") or "")[:10] or None
            try:
                cost_raw = item.get("totalcommamt")
                cost_val = round(float(str(cost_raw).replace(",", "")) / 1_000_000, 2) if cost_raw else None
            except (TypeError, ValueError):
                cost_val = None
            summary = f"Auto-discovered via World Bank Projects API v2 ({wb_id}, {country}). Reported status: {item.get('status') or 'unspecified'}."
            conn.execute(
                """INSERT OR IGNORE INTO atlas_projects
                  (project_id,title,sector,project_type,place_id,status,description,
                   cost_amount,currency,cost_date,source_reported_date,date_accessed,last_checked_date,
                   verification_status,evidence_summary,source_url,secondary_urls_json,
                   license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
                  VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (pid, title[:480], sector, "World Bank operation", None, status,
                 str(item.get("project_abstract") or summary)[:1400],
                 cost_val, "USD million" if cost_val else None, reported, reported, today, today,
                 "Verified Official", summary, src_url, "[]",
                 "World Bank Open Data · CC BY 4.0", "Official source", f"Country-level only ({country[:60]}) · unmapped", None, stamp, stamp),
            )
            conn.execute(
                "INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
                (_stable_id("ev", f"wb-{pid}"), "project", pid, "auto_refresh",
                 f"World Bank project · {country[:30]}", title[:240], src_url, reported or today, stamp, "Verified Official"),
            )
            added += 1
    conn.commit()
    return added, (f"World Bank OK (+{added})" if ok_any else "World Bank offline/skipped")


def _sync_planning_news_rss(conn: sqlite3.Connection) -> tuple[int, str]:
    """Fetch latest urban planning headlines from public RSS/Atom feeds."""
    stamp = utcnow()
    added = 0
    ok_feeds = 0
    for name, feed_url, region, topic in NEWS_RSS_FEEDS:
        raw, err = _fetch_bytes(feed_url, timeout=10.0, accept="application/rss+xml,application/xml,text/xml")
        if err or not raw:
            continue
        try:
            text = raw.lstrip(b"\xef\xbb\xbf \t\r\n")
            root = ET.fromstring(text)
        except ET.ParseError:
            continue
        ok_feeds += 1
        items = root.findall(".//item")[:14]
        if not items:
            # Atom fallback
            ns = {"a": "http://www.w3.org/2005/Atom"}
            items = root.findall(".//a:entry", ns)[:14]
            for entry in items:
                title = _strip_html(entry.findtext("a:title", "", ns), 220)
                link_el = entry.find("a:link", ns)
                url = (link_el.get("href") if link_el is not None else "") or ""
                pdate = _iso_date_from_rss(entry.findtext("a:published", "", ns) or entry.findtext("a:updated", "", ns))
                summ = _strip_html(entry.findtext("a:summary", "", ns) or entry.findtext("a:content", "", ns), 240)
                if not title or not url.startswith("http"):
                    continue
                cur = conn.execute(
                    "INSERT OR IGNORE INTO atlas_news(news_id,title,source_name,source_url,published_date,region,topic,summary,fetched_at) VALUES(?,?,?,?,?,?,?,?,?)",
                    (_stable_id("news", url), title, name, url, pdate, region, topic, summ, stamp),
                )
                added += cur.rowcount
            continue
        for item in items:
            title = _strip_html(item.findtext("title"), 220)
            url = (item.findtext("link") or "").strip()
            pdate = _iso_date_from_rss(item.findtext("pubDate") or item.findtext("{http://purl.org/dc/elements/1.1/}date"))
            summ = _strip_html(item.findtext("description"), 240)
            if not title or not url.startswith("http"):
                continue
            cur = conn.execute(
                "INSERT OR IGNORE INTO atlas_news(news_id,title,source_name,source_url,published_date,region,topic,summary,fetched_at) VALUES(?,?,?,?,?,?,?,?,?)",
                (_stable_id("news", url), title, name, url, pdate, region, topic, summ, stamp),
            )
            added += cur.rowcount
    conn.commit()
    return added, (f"News RSS OK ({ok_feeds}/{len(NEWS_RSS_FEEDS)} feeds, +{added})" if ok_feeds else "News RSS offline/skipped")


def should_auto_refresh(conn: sqlite3.Connection, cooldown_seconds: int = AUTO_REFRESH_COOLDOWN_SECONDS) -> bool:
    ensure_refresh_tables(conn)
    row = conn.execute(
        "SELECT started_at FROM atlas_refresh_runs ORDER BY started_at DESC LIMIT 1"
    ).fetchone()
    if not row or not row[0]:
        return True
    try:
        last = datetime.fromisoformat(row[0].replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - last).total_seconds() >= cooldown_seconds
    except ValueError:
        return True


def run_refresh(db_path: Path | None = None, trigger: str = "manual") -> dict:
    """Execute one idempotent continuous refresh cycle across research, projects, and news."""
    global _REFRESH_RUNNING
    target = Path(db_path or DEFAULT_DB)
    if not _REFRESH_LOCK.acquire(blocking=False):
        return {"status": "already_running", "message": "A refresh is already in progress."}
    _REFRESH_RUNNING = True
    run_id = "refresh-" + uuid.uuid4().hex[:14]
    started = utcnow()
    conn = sqlite3.connect(target, timeout=20)
    conn.row_factory = sqlite3.Row
    try:
        ensure_refresh_tables(conn)
        conn.execute(
            "INSERT INTO atlas_refresh_runs(run_id,started_at,status,trigger_source,summary) VALUES(?,?,?,?,?)",
            (run_id, started, "running", trigger, "Checking global open APIs & news feeds…"),
        )
        conn.commit()

        oa_added, oa_msg = _sync_openalex_research(conn)
        wb_added, wb_msg = _sync_world_bank_projects(conn)
        news_added, news_msg = _sync_planning_news_rss(conn)
        total_new = oa_added + wb_added + news_added
        finished = utcnow()
        details = {"sources": [oa_msg, wb_msg, news_msg]}
        any_ok = any("OK" in m for m in details["sources"])
        status = "ok" if any_ok else "offline"
        summary = f"{total_new} new item{'s' if total_new != 1 else ''} · {oa_msg} · {wb_msg} · {news_msg}"

        conn.execute(
            """UPDATE atlas_refresh_runs
               SET finished_at=?, status=?, new_research=?, new_projects=?, new_news=?,
                   sources_checked=?, summary=?, details_json=?
               WHERE run_id=?""",
            (finished, status, oa_added, wb_added, news_added, 6, summary, json.dumps(details), run_id),
        )
        conn.commit()
        return {
            "run_id": run_id,
            "status": status,
            "started_at": started,
            "finished_at": finished,
            "new_research": oa_added,
            "new_projects": wb_added,
            "new_news": news_added,
            "sources_checked": 6,
            "summary": summary,
            "details": details,
        }
    except Exception as exc:
        finished = utcnow()
        try:
            conn.execute(
                "UPDATE atlas_refresh_runs SET finished_at=?, status=?, summary=? WHERE run_id=?",
                (finished, "error", str(exc)[:300], run_id),
            )
            conn.commit()
        except Exception:
            pass
        return {"run_id": run_id, "status": "error", "summary": str(exc)[:300]}
    finally:
        conn.close()
        _REFRESH_RUNNING = False
        _REFRESH_LOCK.release()


def start_background_refresh(db_path: Path | None = None, trigger: str = "ui", respect_cooldown: bool = False) -> dict:
    """Kick off a non-blocking refresh thread for the local web API."""
    if _REFRESH_RUNNING:
        return {"started": False, "running": True, "message": "Refresh is already running."}
    if respect_cooldown and db_path:
        try:
            c = sqlite3.connect(db_path, timeout=5)
            try:
                if not should_auto_refresh(c):
                    return {"started": False, "running": False, "skipped": True, "message": "Atlas was synced recently."}
            finally:
                c.close()
        except Exception:
            pass
    t = threading.Thread(target=run_refresh, kwargs={"db_path": db_path, "trigger": trigger}, daemon=True)
    t.start()
    return {"started": True, "running": True, "message": "Global refresh started (research, projects & news)."}


def get_refresh_status(conn: sqlite3.Connection) -> dict:
    ensure_refresh_tables(conn)
    rows = conn.execute("SELECT * FROM atlas_refresh_runs ORDER BY started_at DESC LIMIT 8").fetchall()
    items = []
    for r in rows:
        d = dict(r)
        try:
            d["details"] = json.loads(d.pop("details_json") or "{}")
        except json.JSONDecodeError:
            d["details"] = {}
        items.append(d)
    news_count = conn.execute("SELECT count(*) FROM atlas_news").fetchone()[0]
    return {
        "running": _REFRESH_RUNNING,
        "latest": items[0] if items else None,
        "history": items,
        "news_count": news_count,
        "auto_refresh_cooldown_seconds": AUTO_REFRESH_COOLDOWN_SECONDS,
        "sources": [
            {"id": "openalex", "name": "OpenAlex OA Research", "cadence": "On app open + Refresh", "license": "CC0 metadata"},
            {"id": "worldbank", "name": "World Bank Global & India Projects", "cadence": "On app open + Refresh", "license": "CC BY 4.0"},
            {"id": "news_rss", "name": f"Global Urban News RSS ({len(NEWS_RSS_FEEDS)} live feeds)", "cadence": "On app open + Refresh", "license": "Headlines & links only"},
        ],
    }


def get_news(conn: sqlite3.Connection, limit: int = 30, q: str = "") -> dict:
    ensure_refresh_tables(conn)
    limit = max(1, min(300, int(limit)))
    qv = (q or "").strip()
    if qv:
        like = f"%{qv}%"
        rows = conn.execute(
            """SELECT * FROM atlas_news
               WHERE title LIKE ? OR source_name LIKE ? OR topic LIKE ? OR region LIKE ? OR summary LIKE ?
               ORDER BY published_date DESC, fetched_at DESC LIMIT ?""",
            (like, like, like, like, like, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM atlas_news ORDER BY published_date DESC, fetched_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return {"items": [dict(r) for r in rows], "total": conn.execute("SELECT count(*) FROM atlas_news").fetchone()[0]}


def main() -> int:
    parser = argparse.ArgumentParser(description="Continuous global refresh engine for NagarLens Atlas")
    parser.add_argument("--status", action="store_true", help="Print refresh status JSON and exit")
    parser.add_argument("--trigger", default="cli", help="Trigger label (cli, schedule, n8n, ui)")
    args = parser.parse_args()
    if args.status:
        conn = sqlite3.connect(DEFAULT_DB, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            print(json.dumps(get_refresh_status(conn), indent=2))
        finally:
            conn.close()
        return 0
    result = run_refresh(DEFAULT_DB, trigger=args.trigger)
    print(json.dumps(result, indent=2))
    return 0 if result.get("status") in {"ok", "offline", "already_running"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
