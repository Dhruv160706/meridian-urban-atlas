import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import nullcontext
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
TEST_DIR = Path(__file__).resolve().parent
def _pick_port():
    env_p = os.environ.get("PLANNING_TEST_PORT")
    if env_p: return int(env_p)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]
PORT = _pick_port()

def main():
    source_db = BASE / "data" / "knowledge.sqlite"
    workdir=os.environ.get("PLANNING_TEST_WORKDIR")
    context=nullcontext(workdir) if workdir else tempfile.TemporaryDirectory(prefix="planning-tests-")
    with context as td:
        test_db = Path(td) / "knowledge.sqlite"
        shutil.copy2(source_db, test_db)
        env = os.environ.copy()
        env["PLANNING_KNOWLEDGE_DB"] = str(test_db)
        env["PLANNING_PORT"] = str(PORT)
        env["TEST_BASE_URL"] = f"http://127.0.0.1:{PORT}"
        os.environ["TEST_BASE_URL"] = env["TEST_BASE_URL"]
        logs = open(Path(td) / "server.log", "w", encoding="utf-8")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", PORT))
        startup_started = time.perf_counter()
        server = subprocess.Popen([sys.executable, str(BASE / "backend" / "server.py")], cwd=BASE, env=env, stdout=logs, stderr=subprocess.STDOUT)
        try:
            ready = False
            for _ in range(100):
                if server.poll() is not None: raise RuntimeError("Test server exited before becoming ready; see captured server log.")
                try:
                    with urllib.request.urlopen(env["TEST_BASE_URL"] + "/api/summary", timeout=1) as response:
                        ready = response.status == 200
                    if ready: break
                except Exception: time.sleep(0.15)
            if not ready: raise RuntimeError("Test server did not become ready.")
            server_start_ms = round((time.perf_counter() - startup_started) * 1000, 2)
            node = shutil.which("node")
            if not node: raise RuntimeError("Node.js is required for the frontend smoke check.")
            subprocess.run([node, "--check", str(BASE / "frontend" / "app.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "learning.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "school-showcase.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "studio-extra.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "studio.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "atlas.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "atlas-polish.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "urbanos.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "urbanos-views.js")], cwd=BASE, check=True)
            subprocess.run([node, "--check", str(BASE / "frontend" / "atlas-map-worker.js")], cwd=BASE, check=True)
            html = (BASE / "frontend" / "index.html").read_text(encoding="utf-8")
            lenses = tuple('data-uo-lens="' + x + '"' for x in ("command", "pulse", "network", "vault", "lab", "desk"))
            if "module-view" not in html or not all(x in html for x in lenses):
                raise RuntimeError("Frontend smoke check did not find all six Meridian lens entry points.")
            print("Frontend smoke check passed: JavaScript syntax and all six Meridian lens entry points.")
            sys.path.insert(0, str(TEST_DIR)); sys.path.insert(0, str(BASE))
            suite = unittest.defaultTestLoader.discover(str(TEST_DIR), pattern="test_*.py", top_level_dir=str(BASE))
            result = unittest.TextTestRunner(verbosity=2).run(suite)
            report = {"tests_run":result.testsRun,"failures":[str(x[1]) for x in result.failures],"errors":[str(x[1]) for x in result.errors],"successful":result.wasSuccessful(),"server_start_ms":server_start_ms}
            (BASE / "artifacts" / "reports").mkdir(parents=True, exist_ok=True)
            (BASE / "artifacts" / "reports" / "automated_tests.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
            print("\nIsolated test database used; production database was not modified.")
            return 0 if result.wasSuccessful() else 1
        finally:
            server.terminate()
            try: server.wait(timeout=5)
            except subprocess.TimeoutExpired: server.kill(); server.wait()
            logs.close()

if __name__ == "__main__": raise SystemExit(main())
