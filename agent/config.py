import os

from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT_NAME = "Career Portal Testing Agent"

COMPANY_NAME = "Cloudflare"

PORTAL_URL = os.getenv(
    "PORTAL_URL",
    "https://www.cloudflare.com/careers/"
)

JOB_BOARD_URL = os.getenv(
    "JOB_BOARD_URL",
    "https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs"
)

TIMEZONE = ZoneInfo("Asia/Kolkata")

REQUEST_TIMEOUT = 30

BROWSER_TIMEOUT = 60000

MAX_RESPONSE_TIME = 10

BASE_DIR = Path(__file__).resolve().parent.parent

DOCS_DIR = BASE_DIR / "docs"

REPORTS_DIR = DOCS_DIR / "reports"

REPORT_FILE = DOCS_DIR / "schedule_report.json"
