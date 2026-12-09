"""Run the complete Release Closure A localization regression gate."""
import json
import os
import subprocess
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = APP_DIR.parent
TESTS = [
    ("A.1 browser localization", [sys.executable, "-X", "utf8", "tests/browser_i18n_a1.py"]),
    ("A.2 document editors", [sys.executable, "-X", "utf8", "tests/browser_i18n_a2.py"]),
    ("A.3.1 documents, clients, catalog and scan", [sys.executable, "-X", "utf8", "tests/browser_i18n_a3_1.py"]),
    ("A.3.2 settings, backups, billing, help and legal", [sys.executable, "-X", "utf8", "tests/browser_i18n_a3_2.py"]),
    ("Global localization, route and responsive matrix", [sys.executable, "-X", "utf8", "tests/browser_i18n_coverage.py"]),
    ("In-memory workflow regression", [sys.executable, "-X", "utf8", "tests/browser_in_memory.py"]),
    ("A.4 localized PDF and formatting locale", [sys.executable, "-X", "utf8", "tests/browser_i18n_a4_pdf.py"]),
    ("A.4 PWA offline localization and data retention", [sys.executable, "-X", "utf8", "tests/browser_i18n_a4_offline.py"]),
]


def main():
    class CompanyToolsPagesHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(REPO_DIR), **kwargs)

        def log_message(self, format, *args):
            return

        def translate_path(self, path):
            prefix = "/CompanyTools"
            if path == prefix or path.startswith(prefix + "/"):
                path = path[len(prefix):] or "/"
            return super().translate_path(path)

    handler = CompanyToolsPagesHandler
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    env = os.environ.copy()
    env["INVOICEPICO_TEST_URL"] = f"http://127.0.0.1:{port}/CompanyTools/InvoicePico/"
    env["PYTHONIOENCODING"] = "utf-8"
    results = []
    started = time.time()
    try:
        for label, command in [("Unit tests", None), ("Syntax checks", None), *TESTS]:
            print(f"\n=== {label} ===", flush=True)
            if label == "Unit tests":
                process = subprocess.run("npm.cmd test", cwd=APP_DIR, env=env, shell=True)
            elif label == "Syntax checks":
                process = subprocess.run("npm.cmd run check", cwd=APP_DIR, env=env, shell=True)
            else:
                process = subprocess.run(command, cwd=APP_DIR, env=env)
            results.append({"label": label, "command": command or label, "exitCode": process.returncode})
            if process.returncode:
                print(f"FAILED: {label} (exit {process.returncode})", flush=True)
            else:
                print(f"PASSED: {label}", flush=True)
    finally:
        server.shutdown()
        server.server_close()
    report = {
        "acceptance": "Release Closure A.4",
        "basePath": "/CompanyTools/InvoicePico/",
        "results": results,
        "passed": all(item["exitCode"] == 0 for item in results),
        "durationSeconds": round(time.time() - started, 2),
    }
    output = APP_DIR / "docs" / "RELEASE_CLOSURE_A_4_TEST_RESULTS.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{json.dumps(report, ensure_ascii=False, indent=2)}", flush=True)
    print(f"Saved {output}", flush=True)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
