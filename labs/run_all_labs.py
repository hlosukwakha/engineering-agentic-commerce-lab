#!/usr/bin/env python3
"""Master Runner for All 24 Executable Reader Laboratories (LAB-01..LAB-24)."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LABS_DIR = REPO_ROOT / "labs"


def run_all(out_path: Path | None = None) -> dict:
    t_start = time.perf_counter()
    results = []
    passed = 0
    for i in range(1, 25):
        lid = f"LAB-{i:02d}"
        script = LABS_DIR / lid / "run_lab.py"
        res = subprocess.run([sys.executable, str(script)], cwd=REPO_ROOT, capture_output=True, text=True)
        if res.returncode != 0:
            results.append({"lab_id": lid, "status": "FAILED", "returncode": res.returncode, "stderr": res.stderr.strip()})
            continue
        payload = json.loads(res.stdout)
        results.append(payload)
        if payload.get("status") == "PASSED":
            passed += 1

    summary = {
        "total_labs": 24,
        "passed_labs": passed,
        "failed_labs": 24 - passed,
        "all_passed": passed == 24,
        "total_elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "labs": results,
    }
    if out_path:
        out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute all 24 EAC Reader Laboratories offline")
    parser.add_argument("--out", default=str(LABS_DIR / "lab_execution_results.json"))
    args = parser.parse_args()
    summary = run_all(Path(args.out))
    print(f"Executed {summary['total_labs']} labs in {summary['total_elapsed_seconds']:.2f}s: {summary['passed_labs']}/24 PASSED, {summary['failed_labs']} FAILED")
    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
