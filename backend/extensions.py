import hashlib, json, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path

STATUSES = {"Verified", "Partly verified", "Needs user review"}
PERSONAL_TYPES = {"dataset", "university", "programme", "course", "planning_source", "project", "organization", "research", "place"}

def utcnow():
    return datetime.now(timezone.utc).isoformat()

def ensure_extensions(conn, base):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS planning_sources(
      source_id TEXT PRIMARY KEY, title TEXT NOT NULL, publisher TEXT, category TEXT,
      landing_url TEXT NOT NULL, related_dataset_id TEXT, related_urls_json TEXT NOT NULL DEFAULT '[]', retrieval_date TEXT,
      vintage TEXT, frequency TEXT, geography TEXT, formats TEXT, access TEXT, reuse TEXT,
      access_notes TEXT, limitations TEXT, verification_status TEXT NOT NULL,
      content_origin TEXT NOT NULL, planning_guidance TEXT NOT NULL, keywords_json TEXT NOT NULL DEFAULT '[]',
      duplicate_note TEXT, review_notes TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_sources_category_status ON planning_sources(category, verification_status);
    CREATE TABLE IF NOT EXISTS planning_source_reviews(
      review_id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES planning_sources(source_id),
      old_status TEXT NOT NULL, new_status TEXT NOT NULL, reviewer_note TEXT, reviewed_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS user_favourites(
      entity_type TEXT NOT NULL, entity_id TEXT NOT NULL, label TEXT NOT NULL, saved_at TEXT NOT NULL,
      PRIMARY KEY(entity_type, entity_id));
    CREATE TABLE IF NOT EXISTS user_collections(
      collection_id TEXT PRIMARY KEY, name TEXT NOT NULL, notes TEXT NOT NULL DEFAULT '', tags_json TEXT NOT NULL DEFAULT '[]',
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS user_collection_items(
      collection_id TEXT NOT NULL REFERENCES user_collections(collection_id) ON DELETE CASCADE,
      entity_type TEXT NOT NULL, entity_id TEXT NOT NULL, label TEXT NOT NULL, added_at TEXT NOT NULL,
      PRIMARY KEY(collection_id, entity_type, entity_id));
    CREATE TABLE IF NOT EXISTS user_activity(
      activity_id TEXT PRIMARY KEY, action TEXT NOT NULL, entity_type TEXT NOT NULL DEFAULT '',
      entity_id TEXT NOT NULL DEFAULT '', label TEXT NOT NULL DEFAULT '', occurred_at TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_user_activity_time ON user_activity(occurred_at DESC);
    """)
    conn.execute("INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES(2, ?)", (utcnow(),))
    seed = Path(base) / "data" / "planning_sources.jsonl"
    if seed.exists():
        columns = ("source_id","title","publisher","category","landing_url","related_dataset_id","related_urls_json","retrieval_date","vintage","frequency","geography","formats","access","reuse","access_notes","limitations","verification_status","content_origin","planning_guidance","keywords_json","duplicate_note","review_notes","created_at","updated_at")
        for line in seed.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip(): continue
            item = json.loads(line)
            values = [item.get("source_id"),item.get("title"),item.get("publisher"),item.get("category"),item.get("landing_url"),item.get("related_dataset_id"),json.dumps(item.get("related_urls",[]),ensure_ascii=False),item.get("retrieval_date"),item.get("vintage"),item.get("frequency"),item.get("geography"),item.get("formats"),item.get("access"),item.get("reuse"),item.get("access_notes"),item.get("limitations"),item.get("verification_status","Needs user review"),item.get("content_origin","External metadata only"),item.get("planning_guidance","AI-synthesized planning guidance: verify source material before use."),json.dumps(item.get("keywords",[]),ensure_ascii=False),item.get("duplicate_note"),item.get("review_notes"),utcnow(),utcnow()]
            placeholders = ",".join("?" for _ in columns)
            conn.execute(f"INSERT OR IGNORE INTO planning_sources({','.join(columns)}) VALUES({placeholders})", values)
    conn.commit()

def personal_snapshot(conn):
    favourites = [dict(type=r[0], id=r[1], label=r[2], at=r[3]) for r in conn.execute("SELECT entity_type,entity_id,label,saved_at FROM user_favourites ORDER BY saved_at DESC")]
    collections = []
    for r in conn.execute("SELECT * FROM user_collections ORDER BY created_at"):
        items = [dict(type=x[0], id=x[1], label=x[2]) for x in conn.execute("SELECT entity_type,entity_id,label FROM user_collection_items WHERE collection_id=? ORDER BY added_at", (r["collection_id"],))]
        collections.append(dict(id=r["collection_id"],name=r["name"],notes=r["notes"],tags=json.loads(r["tags_json"] or "[]"),items=items,created_at=r["created_at"],updated_at=r["updated_at"]))
    activity = [dict(type=r["action"],id=r["entity_id"],label=r["label"],at=r["occurred_at"]) for r in conn.execute("SELECT * FROM user_activity ORDER BY occurred_at DESC LIMIT 100")]
    return {"bookmarks":favourites,"collections":collections,"activity":activity}

def sync_personal(conn, payload):
    stamp=utcnow()
    for item in (payload.get("bookmarks") or [])[:2000]:
        typ=str(item.get("type") or ""); eid=str(item.get("id") or "")
        if typ not in PERSONAL_TYPES or not eid: continue
        conn.execute("INSERT OR IGNORE INTO user_favourites VALUES(?,?,?,?)",(typ,eid,str(item.get("label") or eid)[:500],str(item.get("at") or stamp)))
    for item in (payload.get("collections") or [])[:200]:
        name=str(item.get("name") or "").strip()[:200]
        if not name: continue
        cid=str(item.get("id") or item.get("collection_id") or "")[:120] or uuid.uuid4().hex
        tags=item.get("tags") or []
        conn.execute("INSERT OR IGNORE INTO user_collections VALUES(?,?,?,?,?,?)",(cid,name,str(item.get("notes") or "")[:4000],json.dumps(tags[:100],ensure_ascii=False),str(item.get("created_at") or stamp),stamp))
        for entry in (item.get("items") or [])[:2000]:
            typ=str(entry.get("type") or "");eid=str(entry.get("id") or "")
            if typ in PERSONAL_TYPES and eid:
                conn.execute("INSERT OR IGNORE INTO user_collection_items VALUES(?,?,?,?,?)",(cid,typ,eid,str(entry.get("label") or eid)[:500],stamp))
    for item in (payload.get("activity") or [])[:200]:
        action=str(item.get("type") or "view")[:80];eid=str(item.get("id") or "")[:200];label=str(item.get("label") or "")[:500]
        at=str(item.get("at") or stamp)
        event_id=hashlib.sha256(f"{action}|{eid}|{label}|{at}".encode("utf-8")).hexdigest()[:32]
        conn.execute("INSERT OR IGNORE INTO user_activity VALUES(?,?,?,?,?,?)",(event_id,action,"",eid,label,at))
    conn.commit()
    return personal_snapshot(conn)

def save_collection(conn, item):
    name=str(item.get("name") or "").strip()[:200]
    if not name: raise ValueError("Enter a name for the collection.")
    stamp=utcnow();cid=str(item.get("id") or item.get("collection_id") or uuid.uuid4().hex)[:120]
    conn.execute("INSERT INTO user_collections VALUES(?,?,?,?,?,?) ON CONFLICT(collection_id) DO UPDATE SET name=excluded.name,notes=excluded.notes,tags_json=excluded.tags_json,updated_at=excluded.updated_at",(cid,name,str(item.get("notes") or "")[:4000],json.dumps((item.get("tags") or [])[:100],ensure_ascii=False),str(item.get("created_at") or stamp),stamp))
    conn.execute("DELETE FROM user_collection_items WHERE collection_id=?",(cid,))
    for entry in (item.get("items") or [])[:2000]:
        typ=str(entry.get("type") or "");eid=str(entry.get("id") or "")
        if typ in PERSONAL_TYPES and eid: conn.execute("INSERT OR IGNORE INTO user_collection_items VALUES(?,?,?,?,?)",(cid,typ,eid,str(entry.get("label") or eid)[:500],stamp))
    conn.commit()
    return personal_snapshot(conn)


def merge_personal_import(conn, payload):
    """Merge a portable personal-library file without deleting existing saves."""
    if isinstance(payload, list):
        payload = {"bookmarks": payload}
    if not isinstance(payload, dict):
        raise ValueError("Choose a Planning Knowledge personal-library JSON file.")
    if payload.get("format") not in (None, "planning-personal-library"):
        raise ValueError("This file is not a Planning Knowledge personal-library backup.")

    bookmarks = payload.get("bookmarks", payload.get("favourites", []))
    collections = payload.get("collections", [])
    activity = payload.get("activity", [])
    if not isinstance(bookmarks, list) or not isinstance(collections, list) or not isinstance(activity, list):
        raise ValueError("The backup must contain saved items, collections, and activity as lists.")
    if len(bookmarks) > 2000 or len(collections) > 200 or len(activity) > 500:
        raise ValueError("This backup has more items than the safe import limit.")
    if sum(len(x.get("items", [])) for x in collections if isinstance(x, dict) and isinstance(x.get("items", []), list)) > 20000:
        raise ValueError("This backup has more collection items than the safe import limit.")

    counts = {"bookmarks": 0, "collections": 0, "collection_items": 0, "activity": 0, "skipped": 0}
    stamp = utcnow()
    conn.execute("SAVEPOINT personal_library_import")
    try:
        for item in bookmarks:
            if not isinstance(item, dict):
                counts["skipped"] += 1
                continue
            typ = str(item.get("type") or "")[:40]
            eid = str(item.get("id") or "")[:240]
            if typ not in PERSONAL_TYPES or not eid:
                counts["skipped"] += 1
                continue
            label = str(item.get("label") or eid)[:500]
            saved_at = str(item.get("at") or stamp)[:80]
            cur = conn.execute("INSERT OR IGNORE INTO user_favourites VALUES(?,?,?,?)", (typ, eid, label, saved_at))
            if cur.rowcount:
                counts["bookmarks"] += 1
            else:
                counts["skipped"] += 1

        for item in collections:
            if not isinstance(item, dict):
                counts["skipped"] += 1
                continue
            name = str(item.get("name") or "").strip()[:200]
            if not name:
                counts["skipped"] += 1
                continue
            cid = str(item.get("id") or item.get("collection_id") or "")[:120]
            if not cid:
                cid = uuid.uuid5(uuid.NAMESPACE_URL, "planning-import:" + name.casefold()).hex
            existing = conn.execute("SELECT * FROM user_collections WHERE collection_id=?", (cid,)).fetchone()
            if existing and existing["name"].casefold() != name.casefold():
                cid = uuid.uuid5(uuid.NAMESPACE_URL, "planning-import:" + cid + ":" + name.casefold()).hex
                existing = conn.execute("SELECT * FROM user_collections WHERE collection_id=?", (cid,)).fetchone()
            incoming_tags = item.get("tags") if isinstance(item.get("tags"), list) else []
            incoming_notes = str(item.get("notes") or "")[:4000]
            if existing:
                old_tags = json.loads(existing["tags_json"] or "[]")
                merged_tags = list(dict.fromkeys([str(x)[:100] for x in old_tags + incoming_tags if str(x).strip()]))[:100]
                old_notes = str(existing["notes"] or "")
                if incoming_notes and incoming_notes not in old_notes:
                    room = max(0, 4000 - len(old_notes) - (2 if old_notes else 0))
                    merged_notes = (old_notes + ("\n\n" if old_notes else "") + incoming_notes[:room])[:4000]
                else:
                    merged_notes = old_notes
                conn.execute("UPDATE user_collections SET notes=?,tags_json=?,updated_at=? WHERE collection_id=?", (merged_notes, json.dumps(merged_tags, ensure_ascii=False), stamp, cid))
            else:
                tags = list(dict.fromkeys([str(x)[:100] for x in incoming_tags if str(x).strip()]))[:100]
                conn.execute("INSERT INTO user_collections VALUES(?,?,?,?,?,?)", (cid, name, incoming_notes, json.dumps(tags, ensure_ascii=False), str(item.get("created_at") or stamp)[:80], stamp))
                counts["collections"] += 1
            entries = item.get("items") if isinstance(item.get("items"), list) else []
            for entry in entries[:2000]:
                if not isinstance(entry, dict):
                    counts["skipped"] += 1
                    continue
                typ = str(entry.get("type") or "")[:40]
                eid = str(entry.get("id") or "")[:240]
                if typ not in PERSONAL_TYPES or not eid:
                    counts["skipped"] += 1
                    continue
                cur = conn.execute("INSERT OR IGNORE INTO user_collection_items VALUES(?,?,?,?,?)", (cid, typ, eid, str(entry.get("label") or eid)[:500], stamp))
                if cur.rowcount:
                    counts["collection_items"] += 1
                else:
                    counts["skipped"] += 1

        for item in activity:
            if not isinstance(item, dict):
                counts["skipped"] += 1
                continue
            action = str(item.get("type") or "view")[:80]
            eid = str(item.get("id") or "")[:200]
            label = str(item.get("label") or "")[:500]
            at = str(item.get("at") or stamp)[:80]
            event_id = hashlib.sha256(f"{action}|{eid}|{label}|{at}".encode("utf-8")).hexdigest()[:32]
            cur = conn.execute("INSERT OR IGNORE INTO user_activity VALUES(?,?,?,?,?,?)", (event_id, action, "", eid, label, at))
            if cur.rowcount:
                counts["activity"] += 1
            else:
                counts["skipped"] += 1
        conn.execute("RELEASE SAVEPOINT personal_library_import")
        conn.commit()
    except Exception:
        conn.execute("ROLLBACK TO SAVEPOINT personal_library_import")
        conn.execute("RELEASE SAVEPOINT personal_library_import")
        conn.rollback()
        raise
    return {"saved": personal_snapshot(conn), "imported": counts}
