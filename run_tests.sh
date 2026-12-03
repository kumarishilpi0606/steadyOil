#!/usr/bin/env bash
# ==============================================================================
# One-Shot Test Runner for Coddle Voice Automation Suite
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Activate virtualenv if present
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
fi

TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
REPORT_PATH="reports/test_report_${TIMESTAMP}.html"
LATEST_REPORT="reports/latest_report.html"

mkdir -p reports

echo "=================================================="
echo "🚀 Running All Automation Test Cases in One Shot"
echo "=================================================="

# Run pytest for all tests
pytest tests/ \
    -v \
    --html="$REPORT_PATH" \
    --self-contained-html \
    "$@"

EXIT_CODE=$?

# Copy report to latest_report.html
if [ -f "$REPORT_PATH" ]; then
    cp "$REPORT_PATH" "$LATEST_REPORT"
fi

echo ""
echo "=================================================="
echo " Execution Finished! (Exit Code: $EXIT_CODE)"
echo "📄 Report: $REPORT_PATH"
echo "🌐 Latest: $LATEST_REPORT"
echo "=================================================="

exit $EXIT_CODE
