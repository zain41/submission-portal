"""Host-side receiver for reports sent by the Jenkins Agent."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import re
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
REPORT_DIR = PROJECT_DIR / "reports"


class ReportReceiver(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/report":
            self.send_error(404, "Use POST /report")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 2_000_000:
                self.send_error(413, "Invalid report size")
                return
            report = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(report, dict):
                raise ValueError("Report must be a JSON object")

            metadata = report.get("metadata") or {}
            build = str(metadata.get("build_number", "local"))
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", build):
                build = "local"
            status = str(report.get("status", "unknown")).lower()
            if status not in {"passed", "failed", "unknown"}:
                status = "unknown"

            REPORT_DIR.mkdir(exist_ok=True)
            content = json.dumps(report, indent=2) + "\n"
            (PROJECT_DIR / "test-report.json").write_text(content, encoding="utf-8")
            (REPORT_DIR / f"{build}-{status}.json").write_text(content, encoding="utf-8")

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Report saved successfully.")
            print(f"Received build {build} report ({status}).")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            print(f"Rejected invalid report: {error}")
            self.send_error(400, "Invalid JSON report")

    def log_message(self, format_string, *args):
        print("%s - %s" % (self.address_string(), format_string % args))


if __name__ == "__main__":
    port = 5001
    print(f"Receiver listening on http://0.0.0.0:{port}/report")
    HTTPServer(("0.0.0.0", port), ReportReceiver).serve_forever()
