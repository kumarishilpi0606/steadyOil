#!/usr/bin/env python3
"""
One-Shot Test Runner for Coddle Voice Automation Suite
Executes all test suites in one go and compiles an HTML execution report.
"""
import sys
import shutil
from datetime import datetime
from pathlib import Path
import pytest

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = REPORTS_DIR / f"test_report_{timestamp}.html"
    latest_file = REPORTS_DIR / "latest_report.html"

    print("=" * 65)
    print("🚀 EXECUTING ALL AUTOMATION TEST CASES IN ONE SHOT")
    print("=" * 65)

    pytest_args = [
        str(BASE_DIR / "tests"),
        "-v",
        f"--html={report_file}",
        "--self-contained-html",
    ] + sys.argv[1:]

    exit_code = pytest.main(pytest_args)

    if report_file.exists():
        shutil.copy(report_file, latest_file)
        print("\n" + "=" * 65)
        print("✅ TEST RUN COMPLETE")
        print(f"📄 Timestamped Report: {report_file}")
        print(f"🌐 Latest Report Link: {latest_file}")
        print("=" * 65)

    sys.exit(exit_code)

if __name__ == "__main__":
    main()
