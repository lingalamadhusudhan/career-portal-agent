const REPORT_URL = "schedule_report.json";

const REFRESH_INTERVAL = 60000;

let reports = [];

let selectedReport = null;

let loading = false;

const $ = id => document.getElementById(id);


// Display missing values safely

function display(value) {

    return value === null || value === undefined
        ? "—"
        : String(value);

}


// Update text

function setText(id, value) {

    $(id).textContent = display(value);

}


// Format response time

function formatTime(value) {

    return Number.isFinite(value)
        ? value.toFixed(2) + " s"
        : "—";

}


// Display status

function setStatus(element, status) {

    element.textContent = display(status);

    element.classList.remove("pass", "fail");

    if (status === "PASS") {
        element.classList.add("pass");
    }

    if (status === "FAIL") {
        element.classList.add("fail");
    }

}


// Create safe table cells

function addCell(row, value, className = "") {

    const cell = row.insertCell();

    cell.textContent = display(value);

    if (className) {
        cell.className = className;
    }

    return cell;

}


// Display empty table message

function emptyTable(table, columns, message) {

    table.replaceChildren();

    const row = table.insertRow();

    const cell = row.insertCell();

    cell.colSpan = columns;

    cell.textContent = message;

}


// Load JSON reports

async function loadReports() {

    if (loading) {
        return;
    }

    loading = true;

    setText("liveStatus", "Loading reports...");

    try {

        const response = await fetch(

            REPORT_URL,

            { cache: "no-store" }

        );

        if (!response.ok) {

            throw new Error(
                "HTTP " + response.status
            );

        }

        const data = await response.json();

        if (!Array.isArray(data)) {

            throw new Error(
                "Expected a JSON array"
            );

        }

        reports = data.sort(

            (a, b) =>

                new Date(b.timestamp) -
                new Date(a.timestamp)

        );

        renderHistory();

        renderCharts();

        selectReport();

        setText(

            "liveStatus",

            reports.length
                ? "Reports loaded"
                : "No reports yet"

        );

    } catch (error) {

        setText(

            "liveStatus",

            "Report loading failed"

        );

        setText(

            "lastUpdated",

            "Unable to refresh: " + error.message

        );

        console.error(error);

    } finally {

        loading = false;

    }

}


// Select report by date

function selectReport() {

    const date = $("dateFilter").value;

    selectedReport = date

        ? reports.find(
            report => report.date === date
        )

        : reports[0];

    renderOverview();

    renderTests();

    renderJobs();

}


// Render overview cards

function renderOverview() {

    const report = selectedReport;

    $("downloadDaily").disabled = !report;

    setText("totalJobs", report?.total_jobs);

    setText("newJobs", report?.new_jobs_count);

    setText(
        "removedJobs",
        report?.removed_jobs_count
    );

    setText("totalTests", report?.total_tests);

    setText("passedTests", report?.passed);

    setText("failedTests", report?.failed);

    setText(

        "responseTime",

        formatTime(report?.response_time_seconds)

    );

    setStatus(

        $("portalStatus"),

        report?.status

    );

    if (!report) {

        setText(

            "lastUpdated",

            "No report available for this date"

        );

        setText("comparisonStatus", "");

        return;

    }

    setText(

        "lastUpdated",

        "Report generated: " +

        new Date(report.timestamp).toLocaleString(

            "en-IN",

            { timeZone: "Asia/Kolkata" }

        ) + " IST"

    );

    setText(

        "comparisonStatus",

        report.comparison_available

            ? "Job comparison baseline: " +
              report.baseline_date

            : "Job comparison unavailable. " +
              "A previous successful snapshot is required."

    );

}


// Render daily history

function renderHistory() {

    const table = $("historyTable");

    table.replaceChildren();

    if (!reports.length) {

        emptyTable(

            table,

            8,

            "No daily reports available"

        );

        return;

    }

    for (const report of reports) {

        const row = table.insertRow();

        const dateCell = row.insertCell();

        const button = document.createElement(
            "button"
        );

        button.textContent = report.date;

        button.addEventListener("click", () => {

            $("dateFilter").value = report.date;

            selectReport();

            $("overview").scrollIntoView();

        });

        dateCell.appendChild(button);

        addCell(row, report.total_jobs);

        addCell(
            row,
            report.new_jobs_count,
            "pass"
        );

        addCell(
            row,
            report.removed_jobs_count,
            "fail"
        );

        addCell(row, report.passed, "pass");

        addCell(row, report.failed, "fail");

        addCell(

            row,

            formatTime(report.response_time_seconds)

        );

        const status = row.insertCell();

        setStatus(status, report.status);

    }

}


// Render individual tests

function renderTests() {

    const table = $("testTable");

    table.replaceChildren();

    const tests = selectedReport?.tests || [];

    if (!tests.length) {

        emptyTable(
            table,
            4,
            "No test results available"
        );

        return;

    }

    tests.forEach((test, index) => {

        const row = table.insertRow();

        addCell(

            row,

            "TC" + String(index + 1).padStart(3, "0")

        );

        addCell(row, test.test_name);

        const status = row.insertCell();

        setStatus(status, test.status);

        addCell(row, test.details);

    });

}


// Validate job link

function safeJobUrl(value) {

    try {

        const url = new URL(value);

        return url.protocol === "https:"
            ? url.href
            : null;

    } catch {

        return null;

    }

}


// Render job listings

function renderJobs() {

    const table = $("jobsTable");

    table.replaceChildren();

    if (!selectedReport?.jobs_available) {

        emptyTable(

            table,

            5,

            "Job listing data unavailable"

        );

        setText("jobCount", "Jobs unavailable");

        return;

    }

    const filter = $("jobFilter").value;

    const search = $("jobSearch")
        .value
        .trim()
        .toLowerCase();

    let jobs = selectedReport.jobs || [];

    if (filter !== "all" &&
        !selectedReport.comparison_available) {

        emptyTable(

            table,

            5,

            "Job comparison is not available"

        );

        setText("jobCount", "No comparison baseline");

        return;

    }

    if (filter === "new") {

        jobs = selectedReport.new_jobs || [];

    }

    if (filter === "removed") {

        jobs = selectedReport.removed_jobs || [];

    }

    const filtered = jobs.filter(job => {

        const text =

            `${job.title || ""} ${job.location || ""}`

                .toLowerCase();

        return text.includes(search);

    });

    setText(

        "jobCount",

        `Showing ${filtered.length} of ${jobs.length} jobs`

    );

    if (!filtered.length) {

        emptyTable(

            table,

            5,

            "No matching jobs found"

        );

        return;

    }

    for (const job of filtered) {

        const row = table.insertRow();

        addCell(row, job.job_id);

        addCell(row, job.title);

        addCell(row, job.location);

        addCell(row, job.updated_at);

        const cell = row.insertCell();

        const url = safeJobUrl(job.url);

        if (url && filter !== "removed") {

            const link = document.createElement("a");

            link.href = url;

            link.target = "_blank";

            link.rel = "noopener noreferrer";

            link.textContent = "View Job";

            cell.appendChild(link);

        } else {

            cell.textContent =

                filter === "removed"

                    ? "Removed"

                    : "Unavailable";

        }

    }

}


// Draw line chart using Canvas

function drawChart(canvasId, data, color, unit) {

    const canvas = $(canvasId);

    const ctx = canvas.getContext("2d");

    const width = canvas.width;

    const height = canvas.height;

    const left = 75;

    const right = 30;

    const top = 30;

    const bottom = 55;

    const chartWidth = width - left - right;

    const chartHeight = height - top - bottom;

    ctx.clearRect(0, 0, width, height);

    const values = data

        .map(item => item.value)

        .filter(Number.isFinite);

    if (!values.length) {

        ctx.fillStyle = "#64748b";

        ctx.font = "20px Arial";

        ctx.fillText(

            "No chart data available",

            left,

            height / 2

        );

        return;

    }

    const maximum = Math.max(...values, 1) * 1.15;

    ctx.font = "14px Arial";

    ctx.lineWidth = 1;

    // Draw horizontal grid lines

    for (let i = 0; i <= 5; i++) {

        const y = top + chartHeight * i / 5;

        const value = maximum * (1 - i / 5);

        ctx.strokeStyle = "#e2e8f0";

        ctx.beginPath();

        ctx.moveTo(left, y);

        ctx.lineTo(width - right, y);

        ctx.stroke();

        ctx.fillStyle = "#64748b";

        ctx.fillText(

            value.toFixed(1) + unit,

            5,

            y + 5

        );

    }

    const xPosition = index =>

        data.length === 1

            ? left + chartWidth / 2

            : left + chartWidth *
              index / (data.length - 1);

    const yPosition = value =>

        top + chartHeight *

        (1 - value / maximum);

    ctx.strokeStyle = color;

    ctx.lineWidth = 3;

    ctx.beginPath();

    let connected = false;

    data.forEach((item, index) => {

        if (!Number.isFinite(item.value)) {

            connected = false;

            return;

        }

        const x = xPosition(index);

        const y = yPosition(item.value);

        if (connected) {

            ctx.lineTo(x, y);

        } else {

            ctx.moveTo(x, y);

            connected = true;

        }

    });

    ctx.stroke();

    // Draw points and date labels

    data.forEach((item, index) => {

        const x = xPosition(index);

        if (Number.isFinite(item.value)) {

            ctx.beginPath();

            ctx.arc(

                x,

                yPosition(item.value),

                5,

                0,

                Math.PI * 2

            );

            ctx.fillStyle = color;

            ctx.fill();

        }

        const interval = Math.max(

            1,

            Math.ceil(data.length / 8)

        );

        if (index % interval === 0) {

            ctx.fillStyle = "#64748b";

            ctx.textAlign = "center";

            ctx.fillText(

                item.date.slice(5),

                x,

                height - 15

            );

            ctx.textAlign = "left";

        }

    });

}


// Render charts

function renderCharts() {

    const chronological = reports

        .slice(0, 30)

        .reverse();

    drawChart(

        "responseChart",

        chronological.map(report => ({

            date: report.date,

            value: report.response_time_seconds

        })),

        "#f48120",

        "s"

    );

    drawChart(

        "jobsChart",

        chronological.map(report => ({

            date: report.date,

            value: report.jobs_available

                ? report.total_jobs

                : null

        })),

        "#15803d",

        ""

    );

}


// Download selected report

function downloadDailyReport() {

    if (!selectedReport) {
        return;
    }

    const json = JSON.stringify(

        selectedReport,

        null,

        4

    );

    const blob = new Blob(

        [json],

        { type: "application/json" }

    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;

    link.download =

        `career-report-${selectedReport.date}.json`;

    document.body.appendChild(link);

    link.click();

    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);

}


// Event listeners

$("dateFilter").addEventListener(

    "change",

    selectReport

);

$("latestButton").addEventListener(

    "click",

    () => {

        $("dateFilter").value = "";

        selectReport();

    }

);

$("refreshButton").addEventListener(

    "click",

    loadReports

);

$("jobSearch").addEventListener(

    "input",

    renderJobs

);

$("jobFilter").addEventListener(

    "change",

    renderJobs

);

$("downloadDaily").addEventListener(

    "click",

    downloadDailyReport

);


// Initial dashboard load

loadReports();


// Refresh dashboard every 60 seconds

setInterval(

    loadReports,

    REFRESH_INTERVAL

);

