from __future__ import annotations
import importlib.util, json, shutil, socket, sqlite3, subprocess, sys, threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

BASE=Path(__file__).resolve().parents[1]
REPORT=BASE/"artifacts"/"reports"/"environment_probe.json"

class QuietHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200);self.end_headers();self.wfile.write(b"ok")
    def log_message(self,*args):pass

def command_version(name,args):
    path=shutil.which(name)
    if not path:return {"available":False}
    try:
        p=subprocess.run([path,*args],capture_output=True,text=True,timeout=8)
        return {"available":True,"path":path,"version":(p.stdout or p.stderr).strip().splitlines()[0] if (p.stdout or p.stderr).strip() else "unknown"}
    except Exception as e:return {"available":True,"path":path,"error":str(e)}

def main():
    py_modules=["openpyxl","pypdf","pdfplumber","chardet","charset_normalizer","fastapi","flask"]
    mods={m:bool(importlib.util.find_spec(m)) for m in py_modules}
    c=sqlite3.connect(":memory:")
    try:c.execute("CREATE VIRTUAL TABLE fts_probe USING fts5(text)");fts={"available":True}
    except sqlite3.OperationalError as e:fts={"available":False,"reason":str(e)}
    c.close()
    loopback={"available":False}
    try:
        srv=ThreadingHTTPServer(("127.0.0.1",0),QuietHandler);thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
        with urlopen(f"http://127.0.0.1:{srv.server_port}",timeout=2) as response:loopback={"available":response.status==200,"http_status":response.status}
        srv.shutdown();srv.server_close();thread.join(timeout=2)
    except Exception as e:loopback={"available":False,"error":str(e)}
    try:
        with socket.create_connection(("example.com",443),timeout=2):outbound={"available":True,"probe":"TCP connection to example.com:443"}
    except Exception as e:outbound={"available":False,"reason":str(e)}
    report={"tested_at_iso":datetime.now(timezone.utc).isoformat(),"runtimes":{"python":{"path":sys.executable,"version":sys.version.split()[0]},"node":command_version("node",["--version"]),"npm":command_version("npm",["--version"]),"pnpm":command_version("pnpm",["--version"]),"yarn":command_version("yarn",["--version"]),"python3":command_version("python3",["--version"]),"sqlite3_cli":command_version("sqlite3",["--version"])},"python_packages":mods,"sqlite":{"version":sqlite3.sqlite_version,"fts5":fts},"loopback_http":loopback,"outbound_network":outbound}
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
