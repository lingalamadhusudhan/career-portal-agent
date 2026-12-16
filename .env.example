import json
import sys

from datetime import date, datetime

from config import (
    REPORT_FILE,
    REPORTS_DIR,
    PORTAL_URL,
    JOB_BOARD_URL,
    TIMEZONE
)


REQUIRED_FIELDS = {
    "date",
    "timestamp",
    "portal_url",
    "job_board_url",
    "total_tests",
    "passed",
    "failed",
    "status",
    "tests",
    "jobs",
    "jobs_available",
    "total_jobs"
}


def validate_report(report):

    if not isinstance(report, dict):
        raise ValueError("Report must be an object")

    missing = REQUIRED_FIELDS - report.keys()

    if missing:
        raise ValueError(
            f"Missing required fields: {missing}"
        )

    date.fromisoformat(report["date"])

    timestamp = datetime.fromisoformat(
        report["timestamp"]
    )

    if timestamp.tzinfo is None:
        raise ValueError(
            "Timestamp must include timezone"
        )

    if (
        timestamp.astimezone(TIMEZONE)
        .date().isoformat() != report["date"]
    ):
        raise ValueError("Report date mismatch")

    tests = report["tests"]

    if not isinstance(tests, list) or not tests:
        raise ValueError("Invalid test results")

    for test in tests:

        if test.get("status") not in ("PASS", "FAIL"):
            raise ValueError("Invalid test status")

        if not test.get("test_name"):
            raise ValueError("Missing test name")

    passed = sum(
        test["status"] == "PASS"
        for test in tests
    )

    failed = sum(
        test["status"] == "FAIL"
        for test in tests
    )

    if report["total_tests"] != len(tests):
        raise ValueError("Total test count mismatch")

    if report["passed"] != passed:
        raise ValueError("Passed test count mismatch")

    if report["failed"] != failed:
        raise ValueError("Failed test count mismatch")

    expected_status = (
        "FAIL" if failed else "PASS"
    )

    if report["status"] != expected_status:
        raise ValueError("Final status mismatch")

    if not isinstance(report["jobs"], list):
        raise ValueError("Invalid jobs list")

    if report["jobs_available"] is True:

        if report["total_jobs"] != len(report["jobs"]):
            raise ValueError("Job count mismatch")

        job_ids = [
            job["job_id"]
            for job in report["jobs"]
        ]

        if len(job_ids) != len(set(job_ids)):
            raise ValueError("Duplicate job IDs")

    elif report["jobs_available"] is False:

        if report["total_jobs"] is not None:
            raise ValueError(
                "Unavailable job count must be null"
            )

        if report["jobs"]:
            raise ValueError(
                "Unavailable jobs list must be empty"
            )

    else:
        raise ValueError("Invalid jobs_available value")

    print(
        f"[VALID] {report['date']} "
        f"- {report['status']}"
    )


def main():

    if not REPORT_FILE.exists():
        raise FileNotFoundError(
            "JSON report file does not exist"
        )

    history = json.loads(
        REPORT_FILE.read_text(encoding="utf-8")
    )

    if not isinstance(history, list) or not history:
        raise ValueError("Report history is empty")

    matching = [
        report for report in history
        if report.get("portal_url") == PORTAL_URL
        and report.get("job_board_url") == JOB_BOARD_URL
    ]

    if not matching:
        raise ValueError(
            "No report for configured portal"
        )

    seen_dates = set()

    for report in matching:

        validate_report(report)

        if report["date"] in seen_dates:
            raise ValueError("Duplicate report date")

        seen_dates.add(report["date"])

    latest = max(
        matching,
        key=lambda report: datetime.fromisoformat(
            report["timestamp"]
        )
    )

    today = datetime.now(TIMEZONE).date().isoformat()

    if latest["date"] != today:
        raise ValueError(
            "Today's report was not generated"
        )

    daily_file = (
        REPORTS_DIR / f"{today}.json"
    )

    daily_report = json.loads(
        daily_file.read_text(encoding="utf-8")
    )

    if daily_report != latest:
        raise ValueError(
            "Daily report and history do not match"
        )

    print("\nJSON validation successful")

    print(f"Total reports: {len(matching)}")

    print(f"Latest report: {latest['date']}")

    return 0


if __name__ == "__main__":

    try:

        sys.exit(main())

    except Exception as error:

        print(f"[VALIDATION FAILED] {error}")

        sys.exit(1)

