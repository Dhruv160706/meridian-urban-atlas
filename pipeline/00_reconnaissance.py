from __future__ import annotations

import csv
import hashlib
import html.parser
import json
import mimetypes
import re
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

BASE = Path(__file__).resolve().parents[1]
ARTIFACTS = BASE / "artifacts"
INVENTORY_DIR = ARTIFACTS / "inventory"
STAGING = ARTIFACTS / "staging" / "extracted_archives"
STATE_FILE = ARTIFACTS / "state" / "_pipeline_state.json"
JSONL_FILE = INVENTORY_DIR / ".file_inventory.jsonl"
INVENTORY_FILE = INVENTORY_DIR / "file_inventory.json"
REPORT_FILE = BASE / "docs" / "FILE_INVENTORY_REPORT.md"
ARCHIVE_SOURCE = BASE / "data" / "raw" / "repo_b_planning_curricula.zip"
ARCHIVE_STAGE = STAGING / "repo_b_planning_curricula"
AUX_ROOT = BASE.parent.parent / "work" / "earthengine-catalog"
A_ROOT = BASE / "data" / "raw" / "repo_a_spatial_data"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_state() -> dict[str, Any]:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8-sig"))
        except Exception:
            pass
    return {"current_phase": 0, "phase_status": "in_progress", "processed_files": 0}


def save_state(state: dict[str, Any]) -> None:
    state["last_updated_iso"] = now_iso()
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE_FILE)


def file_digest(path_value: str, open_bytes) -> str:
    digest = hashlib.sha256()
    digest.update(path_value.replace("\\", "/").encode("utf-8"))
    digest.update(b"\0")
    with open_bytes() as stream:
        while True:
            block = stream.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def detect_encoding(data: bytes) -> str | None:
    if data.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return "utf-16"
    try:
        data.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        try:
            data.decode("utf-16")
            return "utf-16"
        except UnicodeDecodeError:
            try:
                data.decode("cp1252")
                return "cp1252"
            except UnicodeDecodeError:
                return None


class HTMLProbe(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables = 0
        self.anchors = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "table":
            self.tables += 1
        elif tag.lower() == "a":
            self.anchors += 1


def probe_text_file(path: Path, ext: str) -> tuple[str, dict[str, Any], str | None]:
    raw = path.read_bytes()
    encoding = detect_encoding(raw[:65536])
    if encoding is None:
        return "UNSUPPORTED_BINARY", {"size_bytes": len(raw)}, None
    text = raw.decode(encoding, errors="replace")
    notes: dict[str, Any] = {"line_count": len(text.splitlines()), "encoding": encoding}
    if ext in {".csv", ".tsv"}:
        sample = text[:65536]
        delimiter = "\t" if ext == ".tsv" else ","
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            delimiter = dialect.delimiter
            quotechar = dialect.quotechar
        except csv.Error:
            quotechar = '"'
        malformed: list[int] = []
        rows = 0
        cols = 0
        try:
            reader = csv.reader(text.splitlines(), delimiter=delimiter, quotechar=quotechar, strict=True)
            for line_no, row in enumerate(reader, start=1):
                if not row or all(not str(cell).strip() for cell in row):
                    continue
                rows += 1
                cols = max(cols, len(row))
        except csv.Error as exc:
            malformed.append(getattr(reader, "line_num", 0) or 0)
            notes["csv_error"] = str(exc)
        first = next(csv.reader(text.splitlines()[:1], delimiter=delimiter, quotechar=quotechar), [])
        notes.update({
            "delimiter": repr(delimiter),
            "quote_character": quotechar,
            "header_row_index": 1 if first else None,
            "header": first,
            "row_count_including_header": rows,
            "data_record_count": max(0, rows - (1 if first else 0)),
            "column_count": cols,
            "malformed_line_numbers": malformed,
        })
        return ("PARTIALLY_PARSEABLE" if malformed else "PARSEABLE"), notes, encoding
    if ext == ".json":
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                notes["top_level_keys"] = list(obj.keys())
                notes["top_level_item_count"] = len(obj)
                records = obj.get("profiles") or obj.get("items") or obj.get("records")
                notes["record_count"] = len(records) if isinstance(records, list) else 1
            elif isinstance(obj, list):
                notes["array_length"] = len(obj)
                notes["record_count"] = len(obj)
            else:
                notes["top_level_type"] = type(obj).__name__
                notes["record_count"] = 1
            return "PARSEABLE", notes, encoding
        except json.JSONDecodeError as exc:
            notes["json_error"] = f"line {exc.lineno}, column {exc.colno}: {exc.msg}"
            return "CORRUPTED", notes, encoding
    if ext in {".md", ".markdown"}:
        headings = re.findall(r"(?m)^(#{1,6})\s+(.+?)\s*$", text)
        notes["heading_hierarchy"] = [{"level": len(h), "title": t} for h, t in headings]
        notes["markdown_table_count"] = sum(1 for line in text.splitlines() if re.match(r"^\s*\|.*\|\s*$", line))
        notes["record_count"] = 1
        return "PARSEABLE", notes, encoding
    if ext in {".html", ".htm"}:
        parser = HTMLProbe()
        parser.feed(text)
        notes.update({"html_table_count": parser.tables, "anchor_count": parser.anchors, "record_count": 1})
        return "PARSEABLE", notes, encoding
    if ext in {".yaml", ".yml", ".xml", ".txt", ".jsonnet", ".libsonnet", ".r", ".py", ".gitignore"}:
        notes["record_count"] = 1
        return "PARSEABLE", notes, encoding
    notes["record_count"] = 1
    return "PARTIALLY_PARSEABLE", notes, encoding


def probe_pdf(path: Path) -> tuple[str, dict[str, Any]]:
    notes: dict[str, Any] = {}
    try:
        from pypdf import PdfReader  # type: ignore
        reader = PdfReader(str(path))
        counts = []
        for page in reader.pages:
            txt = page.extract_text() or ""
            counts.append(len(txt))
        notes["page_count"] = len(reader.pages)
        notes["extractable_characters_per_page"] = counts
        notes["uri_annotation_count"] = 0
        for page in reader.pages:
            for annot in page.get("/Annots", []):
                try:
                    action = annot.get_object().get("/A", {})
                    if action.get("/URI"):
                        notes["uri_annotation_count"] += 1
                except Exception:
                    continue
        notes["record_count"] = len(reader.pages)
        return ("OCR_REQUIRED" if any(count < 20 for count in counts) else "PARSEABLE"), notes
    except Exception as exc:
        notes["pdf_probe_error"] = str(exc)
        notes["record_count"] = None
        return "PARTIALLY_PARSEABLE", notes


def probe_file(path: Path, assignment: str) -> tuple[str, dict[str, Any], str | None]:
    ext = path.suffix.lower()
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    try:
        if assignment == "Unassigned_Auxiliary":
            return "PARTIALLY_PARSEABLE", {"note": "Auxiliary Earth Engine source checkout; inventoried as auxiliary and not ingested as a second repository."}, None
        if ext == ".zip":
            with zipfile.ZipFile(path) as zf:
                members = [item for item in zf.infolist() if not item.is_dir()]
            return "ARCHIVE_CONTAINER", {"archive_member_count": len(members), "member_names": [x.filename for x in members], "record_count": len(members)}, None
        if ext == ".pdf":
            status, notes = probe_pdf(path)
            return status, notes, None
        if ext in {".csv", ".tsv", ".json", ".md", ".markdown", ".html", ".htm", ".yaml", ".yml", ".xml", ".txt", ".jsonnet", ".libsonnet", ".r", ".py", ".gitignore"}:
            status, notes, encoding = probe_text_file(path, ext)
            return status, notes, encoding
        if ext in {".xlsx", ".xlsm"}:
            try:
                import openpyxl  # type: ignore
                wb = openpyxl.load_workbook(path, read_only=False, data_only=True)
                sheets = []
                for ws in wb.worksheets:
                    nonempty = [row for row in ws.iter_rows() if any(cell.value is not None for cell in row)]
                    headers = next((list(row) for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 5), values_only=True) if any(v is not None for v in row)), [])
                    links = sum(1 for row in ws.iter_rows() for cell in row if cell.hyperlink and cell.hyperlink.target)
                    sheets.append({"sheet_name": ws.title, "total_rows": ws.max_row, "total_columns": ws.max_column, "non_empty_rows": len(nonempty), "header_row_index": 1 if headers else None, "headers": headers, "embedded_hyperlink_count": links})
                wb.close()
                return "PARSEABLE", {"sheets": sheets, "record_count": sum(s["non_empty_rows"] for s in sheets)}, None
            except Exception as exc:
                return "PARTIALLY_PARSEABLE", {"spreadsheet_probe_error": str(exc)}, None
        if ext == ".docx":
            try:
                from docx import Document  # type: ignore
                doc = Document(path)
                table_sizes = [{"rows": len(t.rows), "columns": len(t.columns)} for t in doc.tables]
                return "PARSEABLE", {"paragraph_count": len(doc.paragraphs), "heading_count": sum(1 for p in doc.paragraphs if p.style and p.style.name.startswith("Heading")), "table_count": len(doc.tables), "table_sizes": table_sizes, "record_count": len(doc.paragraphs) + sum(x["rows"] for x in table_sizes)}, None
            except Exception as exc:
                return "PARTIALLY_PARSEABLE", {"docx_probe_error": str(exc)}, None
        raw = path.read_bytes()[:4096]
        if b"\x00" in raw:
            return "UNSUPPORTED_BINARY", {"mime_type": mime}, None
        return "PARTIALLY_PARSEABLE", {"mime_type": mime, "note": "Format inventoried; no specialised structural parser is configured."}, detect_encoding(raw)
    except Exception as exc:
        return "CORRUPTED", {"probe_error": str(exc)}, None


def extract_archive() -> None:
    if not ARCHIVE_SOURCE.exists():
        return
    STAGING.mkdir(parents=True, exist_ok=True)
    if ARCHIVE_STAGE.exists():
        resolved = ARCHIVE_STAGE.resolve()
        if STAGING.resolve() not in resolved.parents:
            raise RuntimeError("Refusing to clean archive staging outside the expected staging root.")
        shutil.rmtree(ARCHIVE_STAGE)
    ARCHIVE_STAGE.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE_SOURCE) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            member = PurePosixPath(info.filename)
            if member.is_absolute() or ".." in member.parts:
                continue
            target = ARCHIVE_STAGE.joinpath(*member.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as source, target.open("wb") as dest:
                shutil.copyfileobj(source, dest)


def make_entry(path: Path, relative_path: str, assignment: str, parent_archive: str | None = None) -> dict[str, Any]:
    file_id = file_digest(relative_path, lambda: path.open("rb"))
    status, notes, encoding = probe_file(path, assignment)
    st = path.stat()
    return {
        "file_id": file_id,
        "repository_assignment": assignment,
        "relative_path": relative_path.replace("\\", "/"),
        "filename": path.name,
        "extension": path.suffix.lower(),
        "mime_type": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
        "size_bytes": st.st_size,
        "last_modified_iso": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
        "encoding": encoding,
        "parse_status": status,
        "parse_notes": notes,
        "parent_archive": parent_archive,
    }


def write_report(items: list[dict[str, Any]]) -> None:
    totals: dict[str, int] = {}
    for item in items:
        assignment = item["repository_assignment"]
        totals[assignment] = totals.get(assignment, 0) + 1
    lines = [
        "# File Inventory Report",
        "",
        f"Generated: {now_iso()}",
        "",
        "Sources are bundled read-only snapshots of the discovered repositories. Git internals are excluded from Repository A because they are version-control metadata rather than repository content. Repository B was found as a ZIP archive, preserved in data/raw/, and safely extracted to artifacts/staging/extracted_archives/ for inspection. The Earth Engine checkout is inventoried as Unassigned_Auxiliary and is not ingested as a second dataset source.",
        "",
        "| Repository assignment | Files |",
        "|---|---:|",
    ]
    lines.extend(f"| {key} | {value} |" for key, value in sorted(totals.items()))
    lines.extend(["", f"Total inventoried files: **{len(items)}**.", "", "## Per-file inventory", "", "| Assignment | Relative path | Format | Status | Structure / diagnostic notes |", "|---|---|---|---|"])
    for item in sorted(items, key=lambda x: (x["repository_assignment"], x["relative_path"])):
        notes = json.dumps(item.get("parse_notes", {}), ensure_ascii=False, separators=(",", ":")).replace("|", "\\|")
        lines.append(f"| {item['repository_assignment']} | {item['relative_path']} | {item['extension'] or '[no extension]'} | {item['parse_status']} | {notes} |")
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    for folder in (INVENTORY_DIR, REPORT_FILE.parent, STATE_FILE.parent):
        folder.mkdir(parents=True, exist_ok=True)
    extract_archive()

    state = load_state()
    processed_by_path: dict[str, dict[str, Any]] = {}
    if JSONL_FILE.exists():
        with JSONL_FILE.open("r", encoding="utf-8") as stream:
            for line in stream:
                try:
                    item = json.loads(line)
                    processed_by_path[item["relative_path"]] = item
                except Exception:
                    continue

    candidates: list[tuple[Path, str, str, str | None]] = []
    if A_ROOT.exists():
        for path in A_ROOT.rglob("*"):
            if path.is_file() and ".git" not in path.parts:
                candidates.append((path, "Repo_A_Spatial_Data/" + path.relative_to(A_ROOT).as_posix(), "Repo_A_Spatial_Data", None))
    if ARCHIVE_SOURCE.exists():
        candidates.append((ARCHIVE_SOURCE, "Repo_B_Planning_Schools/repo_b_planning_curricula.zip", "Repo_B_Planning_Schools", None))
    if ARCHIVE_STAGE.exists():
        for path in ARCHIVE_STAGE.rglob("*"):
            if path.is_file():
                rel = "Repo_B_Planning_Schools/" + path.relative_to(ARCHIVE_STAGE).as_posix()
                candidates.append((path, rel, "Repo_B_Planning_Schools", "repo_b_planning_curricula.zip"))
    if AUX_ROOT.exists():
        for path in AUX_ROOT.rglob("*"):
            if path.is_file() and ".git" not in path.parts:
                candidates.append((path, "Unassigned_Auxiliary/earthengine-catalog/" + path.relative_to(AUX_ROOT).as_posix(), "Unassigned_Auxiliary", None))

    JSONL_FILE.parent.mkdir(parents=True, exist_ok=True)
    with JSONL_FILE.open("a", encoding="utf-8") as stream:
        for path, rel, assignment, parent in candidates:
            if rel in processed_by_path:
                continue
            entry = make_entry(path, rel, assignment, parent)
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
            stream.flush()
            processed_by_path[rel] = entry
            state["current_phase"] = 0
            state["phase_status"] = "in_progress"
            state["processed_files"] = len(processed_by_path)
            state["last_processed_file"] = rel
            save_state(state)

    items = sorted(processed_by_path.values(), key=lambda x: (x["repository_assignment"], x["relative_path"]))
    tmp = INVENTORY_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(INVENTORY_FILE)
    write_report(items)

    source_counts = {
        assignment: sum(1 for item in items if item["repository_assignment"] == assignment)
        for assignment in ("Repo_A_Spatial_Data", "Repo_B_Planning_Schools", "Unassigned_Auxiliary")
    }
    state["phase_status"] = "complete"
    state["phase_checkpoints"] = state.get("phase_checkpoints", {})
    state["phase_checkpoints"]["phase_0"] = {
        "completed_at_iso": now_iso(),
        "files_inventoried": len(items),
        "assignment_counts": source_counts,
        "inventory_path": str(INVENTORY_FILE),
        "report_path": str(REPORT_FILE),
    }
    state["resume_note"] = "Phase 0 complete. Inventory and structural report are generated."
    save_state(state)

    log = ARTIFACTS / "state" / "PROGRESS_LOG.md"
    with log.open("a", encoding="utf-8") as stream:
        stream.write(f"\n## Phase 0 — Reconnaissance complete\n\n- Completed at: {now_iso()}\n- Inventoried files: {len(items)}\n- Repo A files: {source_counts['Repo_A_Spatial_Data']}\n- Repo B archive and extracted files: {source_counts['Repo_B_Planning_Schools']}\n- Auxiliary files: {source_counts['Unassigned_Auxiliary']}\n- Verification: inventory JSON, report, and per-file checkpoint ledger written.\n")
    print("| Phase | Files | Repo A | Repo B | Auxiliary | Status |")
    print("|---|---:|---:|---:|---:|---|")
    print(f"| 0 | {len(items)} | {source_counts['Repo_A_Spatial_Data']} | {source_counts['Repo_B_Planning_Schools']} | {source_counts['Unassigned_Auxiliary']} | complete |")


if __name__ == "__main__":
    main()
