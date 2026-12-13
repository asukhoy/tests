#!/usr/bin/env bash
# Локальный аналог workflow: те же проверки в том же порядке.
# Останавливается на первой упавшей проверке, затем собирает отчёт.
set -uo pipefail
cd "$(dirname "$0")/.."
export REPORT_DIR="${REPORT_DIR:-reports}"
rm -rf "$REPORT_DIR"

run() { bash ci/run_check.sh "$@"; }

status=0
run 1-black black --check --diff . &&
  run 2-flake8 flake8 src --extend-ignore=CCR001 &&
  run 3-cognitive-complexity flake8 src --select=CCR001 --max-cognitive-complexity=7 &&
  run 4-pyrefly pyrefly check &&
  run 5-vulture vulture src vulture_whitelist.py &&
  run 6-bandit bandit -r src &&
  run 7-pytest python -m pytest -v &&
  run 8-vulture-tests vulture src tests vulture_whitelist.py vulture_whitelist_tests.py &&
  run 9-bandit-tests bandit -r tests -c bandit_tests.yaml || status=$?

python ci/build_report.py "$REPORT_DIR" > "$REPORT_DIR/static-analysis-report.md"
echo "Отчёт: $REPORT_DIR/static-analysis-report.md"
exit "$status"
