"""Build a compact JSON report from pytest's JUnit XML output."""

from __future__ import annotations

import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


def make_report(junit_path: Path) -> dict:
    root = ET.parse(junit_path).getroot()
    cases = root.findall(".//testcase")
    failures = []
    skipped = 0
    for case in cases:
        if case.find("skipped") is not None:
            skipped += 1
        failure = case.find("failure")
        if failure is None:
            failure = case.find("error")
        if failure is not None:
            failures.append({
                "test": case.get("name", "unknown"),
                "class": case.get("classname", ""),
                "message": failure.get("message", "") or (failure.text or "").strip(),
            })

    total = len(cases)
    failed = len(failures)
    passed = total - failed - skipped
    return {
        "status": "failed" if failed else "passed",
        "counts": {"total": total, "passed": passed, "failed": failed, "skipped": skipped},
        "failures": failures,
        "metadata": {
            "job": os.getenv("JOB_NAME", "local"),
            "build_number": os.getenv("BUILD_NUMBER", "local"),
            "agent": os.getenv("NODE_NAME", "local"),
            "branch": os.getenv("GIT_BRANCH", ""),
            "commit": os.getenv("GIT_COMMIT", ""),
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
    }


def main() -> int:
    junit_path = Path(sys.argv[1] if len(sys.argv) > 1 else "junit.xml")
    output_path = Path(sys.argv[2] if len(sys.argv) > 2 else "report.json")
    report = make_report(junit_path)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
