from __future__ import annotations
import argparse, json, sqlite3
from datetime import datetime, timezone
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]

def main():
    ap=argparse.ArgumentParser(description="Verify per-file source record accounting.")
    ap.add_argument("--db",type=Path,default=BASE/"data"/"knowledge.sqlite")
    args=ap.parse_args()
    c=sqlite3.connect(args.db);c.row_factory=sqlite3.Row
    rows=[dict(r) for r in c.execute("SELECT relative_path,repository_assignment,source_count,loaded_count,merged_duplicate_count,excluded_count,unexplained_delta,exclusions_json FROM file_reconciliation ORDER BY repository_assignment,relative_path")]
    failures=[]
    for r in rows:
        accounted=r["loaded_count"]+r["merged_duplicate_count"]+r["excluded_count"]
        if r["source_count"]!=accounted or r["unexplained_delta"]!=0:failures.append({"relative_path":r["relative_path"],"source_count":r["source_count"],"accounted":accounted,"unexplained_delta":r["unexplained_delta"]})
    totals={k:sum(r[k] or 0 for r in rows) for k in ("source_count","loaded_count","merged_duplicate_count","excluded_count","unexplained_delta")}
    report={"generated_at_iso":datetime.now(timezone.utc).isoformat(),"database":str(args.db.resolve()),"files_reconciled":len(rows),"totals":totals,"failed_files":failures,"passed":not failures,"files":rows}
    target=BASE/"artifacts"/"reports"/"reconciliation_report.json";target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    c.close()
    print(json.dumps({"files_reconciled":len(rows),"totals":totals,"passed":not failures,"report":str(target),"failed_files":failures[:10]},ensure_ascii=False,indent=2))
    if failures:raise SystemExit(1)

if __name__=="__main__":main()
