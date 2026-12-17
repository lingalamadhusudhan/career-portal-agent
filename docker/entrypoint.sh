#!/bin/sh

set -eu

echo "========================================"
echo "Career Portal Testing Agent"
echo "Docker Container Environment"
echo "========================================"

echo "Python version:"
python --version

echo "Portal URL: ${PORTAL_URL:-Not configured}"

mkdir -p /app/docs/reports

if [ ! -s /app/docs/schedule_report.json ]; then
    printf '[]\n' > /app/docs/schedule_report.json
fi

if [ ! -w /app/docs ]; then
    echo "ERROR: Report directory is not writable"
    exit 1
fi

echo "Starting application..."

exec "$@"
