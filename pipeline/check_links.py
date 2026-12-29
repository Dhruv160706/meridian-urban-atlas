from __future__ import annotations
import argparse, ipaddress, sqlite3, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

BASE=Path(__file__).resolve().parents[1]
DB=BASE/"data"/"knowledge.sqlite"
AGENT="PlanningKnowledgeLinkAudit/1.0 (+local user initiated check)"

def iso_now():return datetime.now(timezone.utc).isoformat()
def valid_uri(url):
    try:
        p=urlsplit(url.strip())
        if p.scheme.lower() not in {"http","https","ftp"} or not p.hostname:return False
        host=p.hostname
        try:ipaddress.ip_address(host)
        except ValueError:
            if "." not in host and host.lower()!="localhost":return False
            if any(not part or len(part)>63 for part in host.split(".")):return False
        if any(ch.isspace() for ch in url):return False
        return True
    except Exception:return False

def probe(url,timeout):
    headers={"User-Agent":AGENT,"Accept":"*/*"}
    for method in ("HEAD","GET"):
        try:
            req=Request(url,headers=headers,method=method)
            with urlopen(req,timeout=timeout) as resp:
                code=resp.status;final=resp.geturl()
                if method=="GET":resp.read(1)
                return code,final,None
        except HTTPError as exc:
            if method=="HEAD" and exc.code in (405,501):continue
            return exc.code,exc.geturl(),str(exc)
        except (URLError,TimeoutError,OSError) as exc:
            if method=="HEAD":continue
            return None,None,str(exc)
    return None,None,"No response"

def health(code,final,url,error):
    if code is None:return "BLOCKED_OR_INCONCLUSIVE"
    if final and final.rstrip("/")!=url.rstrip("/"):return "REDIRECTED"
    if 200<=code<400:return "OK"
    if code in (403,429):return "BLOCKED_OR_INCONCLUSIVE"
    if code>=400:return "BROKEN"
    return "BLOCKED_OR_INCONCLUSIVE"

def main():
    ap=argparse.ArgumentParser(description="Validate stored resource URLs and optionally check live HTTP status.")
    ap.add_argument("--live",action="store_true",help="Perform rate-limited HEAD/GET checks. Without this flag, check syntax only.")
    ap.add_argument("--limit",type=int,default=0,help="Maximum number of URLs to check; 0 means all.")
    ap.add_argument("--delay",type=float,default=.5,help="Seconds between live requests (default: 0.5).")
    ap.add_argument("--timeout",type=float,default=8.0,help="Per-request timeout in seconds.")
    args=ap.parse_args()
    con=sqlite3.connect(DB);con.row_factory=sqlite3.Row
    rows=con.execute("SELECT link_id,url_original FROM resource_links ORDER BY link_id").fetchall()
    if args.limit:rows=rows[:max(0,args.limit)]
    counts={}
    for i,row in enumerate(rows):
        url=row["url_original"]
        if not valid_uri(url):
            status="SYNTAX_INVALID";code=None;final=None;checked=iso_now()
        elif not args.live:
            status="NOT_YET_CHECKED";code=None;final=None;checked=None
        else:
            if i:time.sleep(max(0,args.delay))
            code,final,error=probe(url,args.timeout);status=health(code,final,url,error);checked=iso_now()
        con.execute("UPDATE resource_links SET http_status_code=?,link_health_status=?,final_redirect_url=?,last_checked_at_iso=? WHERE link_id=?",
                    (str(code) if code is not None else None,status,final,checked,row["link_id"]))
        counts[status]=counts.get(status,0)+1
    con.commit();con.close()
    print(f"URLs reviewed: {len(rows)}")
    print("Network probing: "+("enabled" if args.live else "not attempted; run with --live to check reachability"))
    for key,value in sorted(counts.items()):print(f"{key}: {value}")
if __name__=="__main__":main()
