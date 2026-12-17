# Career Portal Testing Agent

An independent automated QA monitoring project for the
Cloudflare Career Portal.

## Project Objective

Automatically test the career portal, monitor job listings,
generate date-wise JSON reports and display testing results
on a web dashboard.

## Features

- Career portal availability testing
- HTTPS validation
- Website response-time monitoring
- Playwright browser automation
- Page title validation
- Career content validation
- Public job listing API validation
- New job detection
- Removed job detection
- Date-wise JSON reporting
- Historical testing dashboard
- Job title and location search
- JSON report download

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python 3.12 | Testing agent |
| Requests | HTTP and API testing |
| Playwright | Browser automation |
| JSON | Report storage |
| HTML | Dashboard |
| CSS | Dashboard design |
| JavaScript | Data visualization |
| Xcode | Source code editing |
| Git | Version control |
| GitHub | Source code management |
| GitHub Actions | Planned daily automation |
| GitHub Pages | Planned dashboard hosting |
| Docker | Planned containerization |
| Jenkins | Planned CI/CD |
| Cloudflare Pages | Optional hosting |

## Project Structure

    career-portal-agent/
    ├── agent/
    │   ├── config.py
    │   ├── requirements.txt
    │   └── test_agent.py
    ├── docs/
    │   ├── css/
    │   ├── js/
    │   ├── reports/
    │   ├── index.html
    │   └── schedule_report.json
    ├── .github/workflows/
    │   └── daily-test.yml
    ├── Dockerfile
    ├── Jenkinsfile
    └── README.md

## Installation on macOS

Create a Python virtual environment:

    python3.12 -m venv .venv

Activate the environment:

    source .venv/bin/activate

Install dependencies:

    python -m pip install -r agent/requirements.txt

Install Chromium:

    python -m playwright install chromium

## Execute Testing Agent

    python agent/test_agent.py

## Start Local Dashboard

    python -m http.server 8000 --bind 127.0.0.1 --directory docs

Open:

http://127.0.0.1:8000

## JSON Reports

Complete report history:

    docs/schedule_report.json

Individual daily reports:

    docs/reports/YYYY-MM-DD.json

## Planned Automation Schedule

Daily at 09:00 AM IST.

UTC cron expression:

    30 3 * * *

## CI/CD Roadmap

1. Checkout source code
2. Install Python dependencies
3. Install Chromium
4. Execute career portal tests
5. Generate JSON reports
6. Validate JSON reports
7. Build Docker image
8. Archive testing artifacts
9. Publish dashboard

## Security

This project performs read-only monitoring of authorized
career portal resources.

No job applications are submitted.

No authentication or website security controls are bypassed.

Do not commit passwords, access tokens, applicant information
or confidential company data.

## Author

Lingala Madhusudhan Reddy

## Project Status

Under development.

## Disclaimer

This is an independent QA automation project and does not
claim official affiliation with Cloudflare.
## GitHub Pages Deployment

The career portal dashboard is hosted using GitHub Pages.

### Deployment Workflow

    .github/workflows/deploy-pages.yml

### Deployment Stages

1. Checkout latest source code and reports
2. Validate HTML, CSS and JavaScript files
3. Validate JSON reports
4. Configure GitHub Pages
5. Upload dashboard artifact
6. Deploy live website
7. Verify website availability

### Automatic Deployment

The deployment workflow runs after:

- Changes to dashboard files on main
- Completion of daily career portal testing
- Manual workflow execution

### Manual Deployment

    gh workflow run deploy-pages.yml --ref main

### Live Dashboard URL

    https://YOUR-USERNAME.github.io/career-portal-agent/

### Complete JSON Report

    https://YOUR-USERNAME.github.io/career-portal-agent/schedule_report.json

### Individual Daily Reports

    https://YOUR-USERNAME.github.io/career-portal-agent/reports/YYYY-MM-DD.json

### Daily Schedule

Career portal testing runs at 09:00 AM IST.

GitHub Pages publishes the latest committed JSON reports.

The dashboard refreshes report data every 60 seconds.

### Security

Publish only approved public information.

Private repository visibility does not automatically
provide private website access.

No confidential information or credentials should be
included in the published docs directory.
