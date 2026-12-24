import json
import os
import shutil
import sys
import time

from datetime import datetime
from urllib.parse import urlparse

import requests

from playwright.sync_api import sync_playwright

from config import (
    PROJECT_NAME,
    COMPANY_NAME,
    PORTAL_URL,
    JOB_BOARD_URL,
    TIMEZONE,
    REQUEST_TIMEOUT,
    BROWSER_TIMEOUT,
    MAX_RESPONSE_TIME,
    REPORTS_DIR,
    REPORT_FILE
)


class CareerPortalAgent:

    def __init__(self):

        self.results = []
        self.jobs = []
        self.jobs_available = False
        self.response_time = None

        self.now = datetime.now(TIMEZONE)

        self.date = self.now.strftime("%Y-%m-%d")

        self.timestamp = self.now.isoformat()

        REPORTS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

    # ------------------------------------
    # Record test result
    # ------------------------------------

    def add_result(self, name, passed, details):

        result = {
            "test_name": name,
            "status": "PASS" if passed else "FAIL",
            "details": details
        }

        self.results.append(result)

        print(
            f"[{result['status']}] "
            f"{name}: {details}"
        )

    # ------------------------------------
    # Test 1: Website availability
    # ------------------------------------

    def test_website(self):

        try:

            start = time.perf_counter()

            response = requests.get(
                PORTAL_URL,
                timeout=REQUEST_TIMEOUT
            )

            self.response_time = round(
                time.perf_counter() - start,
                2
            )

            self.add_result(
                "Website Availability",
                response.status_code == 200,
                f"HTTP {response.status_code}"
            )

            # Test 2: HTTPS

            self.add_result(
                "HTTPS Security",
                urlparse(response.url).scheme == "https",
                response.url
            )

            # Test 3: Response time

            self.add_result(
                "Response Time",
                self.response_time <= MAX_RESPONSE_TIME,
                f"{self.response_time} seconds"
            )

        except requests.RequestException as error:

            self.add_result(
                "Website Availability",
                False,
                str(error)
            )

    # ------------------------------------
    # Browser testing
    # ------------------------------------

    def test_browser(self):

        try:

            with sync_playwright() as playwright:

                browser = playwright.chromium.launch(
                    headless=True
                )

                try:

                    page = browser.new_page()

                    response = page.goto(
                        PORTAL_URL,
                        wait_until="domcontentloaded",
                        timeout=BROWSER_TIMEOUT
                    )

                    # Test 4: Browser page loading

                    self.add_result(
                        "Browser Page Load",
                        response is not None
                        and response.status == 200,
                        page.url
                    )

                    # Test 5: Page title

                    title = page.title()

                    self.add_result(
                        "Page Title",
                        bool(title.strip()),
                        title
                    )

                    # Test 6: Career content

                    content = page.locator(
                        "body"
                    ).inner_text(
                        timeout=15000
                    ).lower()

                    keywords = [
                        "career",
                        "jobs",
                        "open positions",
                        "opportunities"
                    ]

                    self.add_result(
                        "Career Content",
                        any(
                            word in content
                            for word in keywords
                        ),
                        "Career keywords checked"
                    )

                    # Test 7: Visible links

                    links = page.locator(
                        "a[href]:visible"
                    ).count()

                    self.add_result(
                        "Visible Links",
                        links > 0,
                        f"{links} visible links found"
                    )

                finally:

                    browser.close()

        except Exception as error:

            self.add_result(
                "Browser Testing",
                False,
                str(error)
            )

    # ------------------------------------
    # Test 8: Public job listing API
    # ------------------------------------

    def fetch_jobs(self):

        try:

            response = requests.get(
                JOB_BOARD_URL,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):
                raise ValueError(
                    "Expected JSON object"
                )

            raw_jobs = data.get("jobs")

            if not isinstance(raw_jobs, list):
                raise ValueError(
                    "Invalid job listing response"
                )

            metadata = data.get("meta", {})

            if isinstance(metadata, dict):

                expected = metadata.get("total")

                if (
                    isinstance(expected, int)
                    and expected != len(raw_jobs)
                ):
                    raise ValueError(
                        "Incomplete job listing response"
                    )

            collected_jobs = {}

            for job in raw_jobs:

                job_id = job.get("id")

                title = job.get("title")

                url = job.get("absolute_url")

                if (
                    job_id is None
                    or not title
                    or not url
                ):
                    raise ValueError(
                        "Job has missing required fields"
                    )

                location = job.get("location") or {}

                collected_jobs[str(job_id)] = {

                    "job_id": str(job_id),

                    "title": title,

                    "location": location.get(
                        "name",
                        "Not specified"
                    ),

                    "url": url,

                    "updated_at": job.get(
                        "updated_at"
                    )
                }

            self.jobs = list(
                collected_jobs.values()
            )

            self.jobs_available = True

            self.add_result(
                "Job Listing API",
                True,
                "Job data received successfully"
            )

            # Test 9: Job listing validation

            self.add_result(
                "Job Listing Validation",
                True,
                f"{len(self.jobs)} valid jobs found"
            )

        except Exception as error:

            self.jobs_available = False

            self.jobs = []

            self.add_result(
                "Job Listing API",
                False,
                str(error)
            )

    # ------------------------------------
    # Load report history
    # ------------------------------------

    def load_history(self):

        if not REPORT_FILE.exists():
            return []

        if REPORT_FILE.stat().st_size == 0:
            return []

        history = json.loads(
            REPORT_FILE.read_text(
                encoding="utf-8"
            )
        )

        if not isinstance(history, list):
            raise ValueError(
                "Report must be a JSON array"
            )

        return history

    # ------------------------------------
    # Compare job listings by date
    # ------------------------------------

    def compare_jobs(self, history):

        unavailable = {
            "comparison_available": False,
            "baseline_date": None,
            "new_jobs": [],
            "removed_jobs": [],
            "new_jobs_count": None,
            "removed_jobs_count": None,
            "existing_jobs_count": None
        }

        if not self.jobs_available:

            return unavailable

        previous_reports = [

            report for report in history

            if report.get("date", "") < self.date

            and report.get("portal_url") == PORTAL_URL

            and report.get("job_board_url") == JOB_BOARD_URL

            and report.get("jobs_available") is True
        ]

        if not previous_reports:

            return unavailable

        previous_reports.sort(

            key=lambda report: report["date"],

            reverse=True
        )

        previous_report = previous_reports[0]

        old_jobs = {

            job["job_id"]: job

            for job in previous_report.get("jobs", [])
        }

        current_jobs = {

            job["job_id"]: job

            for job in self.jobs
        }

        old_ids = set(old_jobs)

        current_ids = set(current_jobs)

        new_jobs = [

            current_jobs[job_id]

            for job_id in sorted(
                current_ids - old_ids
            )
        ]

        removed_jobs = [

            old_jobs[job_id]

            for job_id in sorted(
                old_ids - current_ids
            )
        ]

        return {

            "comparison_available": True,

            "baseline_date": previous_report["date"],

            "new_jobs": new_jobs,

            "removed_jobs": removed_jobs,

            "new_jobs_count": len(new_jobs),

            "removed_jobs_count": len(removed_jobs),

            "existing_jobs_count": len(
                old_ids & current_ids
            )
        }

    # ------------------------------------
    # Save JSON safely
    # ------------------------------------

    @staticmethod
    def write_json(path, data):

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        payload = json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        )

        temporary_file = path.with_name(
            f"{path.name}.{os.getpid()}.tmp"
        )

        temporary_file.write_text(
            payload,
            encoding="utf-8"
        )

        try:
            temporary_file.replace(path)
        except OSError:
            try:
                shutil.copyfile(temporary_file, path)
            finally:
                if temporary_file.exists():
                    temporary_file.unlink()

    # ------------------------------------
    # Generate date-wise JSON report
    # ------------------------------------

    def generate_report(self):

        history = self.load_history()

        changes = self.compare_jobs(history)

        passed = sum(

            result["status"] == "PASS"

            for result in self.results
        )

        failed = sum(

            result["status"] == "FAIL"

            for result in self.results
        )

        report = {

            "project": PROJECT_NAME,

            "company": COMPANY_NAME,

            "date": self.date,

            "timestamp": self.timestamp,

            "portal_url": PORTAL_URL,

            "job_board_url": JOB_BOARD_URL,

            "total_tests": len(self.results),

            "passed": passed,

            "failed": failed,

            "status": (
                "PASS" if failed == 0 else "FAIL"
            ),

            "response_time_seconds": self.response_time,

            "jobs_available": self.jobs_available,

            "total_jobs": (
                len(self.jobs)
                if self.jobs_available
                else None
            ),

            "comparison_available":
                changes["comparison_available"],

            "baseline_date":
                changes["baseline_date"],

            "new_jobs_count":
                changes["new_jobs_count"],

            "removed_jobs_count":
                changes["removed_jobs_count"],

            "existing_jobs_count":
                changes["existing_jobs_count"],

            "new_jobs":
                changes["new_jobs"],

            "removed_jobs":
                changes["removed_jobs"],

            "jobs": self.jobs,

            "tests": self.results
        }

        # Remove existing record for same date
        # and same configured portal.

        history = [

            item for item in history

            if not (

                item.get("date") == self.date

                and item.get("portal_url") == PORTAL_URL

                and item.get("job_board_url") == JOB_BOARD_URL
            )
        ]

        history.append(report)

        history.sort(

            key=lambda item: item["timestamp"],

            reverse=True
        )

        # Save complete history.

        self.write_json(
            REPORT_FILE,
            history
        )

        # Save individual daily report.

        daily_report = (
            REPORTS_DIR / f"{self.date}.json"
        )

        self.write_json(
            daily_report,
            report
        )

        print("\n" + "=" * 45)

        print("CAREER PORTAL TEST SUMMARY")

        print("=" * 45)

        print(f"Date          : {self.date}")

        print(f"Total Tests   : {len(self.results)}")

        print(f"Passed        : {passed}")

        print(f"Failed        : {failed}")

        print(f"Total Jobs    : {report['total_jobs']}")

        print(f"New Jobs      : {report['new_jobs_count']}")

        print(f"Removed Jobs  : {report['removed_jobs_count']}")

        print(f"Final Status  : {report['status']}")

        print(f"Daily Report  : {daily_report}")

        print(f"History       : {REPORT_FILE}")

        print("=" * 45)

        return failed

    # ------------------------------------
    # Execute complete testing agent
    # ------------------------------------

    def run(self):

        print("=" * 45)

        print(PROJECT_NAME)

        print(f"Company: {COMPANY_NAME}")

        print(f"Portal: {PORTAL_URL}")

        print(f"Date: {self.date}")

        print("=" * 45)

        self.test_website()

        self.test_browser()

        self.fetch_jobs()

        failed = self.generate_report()

        return 1 if failed else 0


if __name__ == "__main__":

    agent = CareerPortalAgent()

    sys.exit(agent.run())