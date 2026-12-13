#!/usr/bin/env bash
# Запускает одну проверку и сохраняет её консольный вывод для отчёта.
#
#   ci/run_check.sh <id> <команда> [аргументы...]
#
# Вывод дублируется в консоль и в $REPORT_DIR/<id>.log, код возврата
# пишется в $REPORT_DIR/<id>.rc. Скрипт завершается с кодом возврата
# самой проверки, поэтому упавшая проверка роняет шаг workflow.
set -uo pipefail

id="$1"
shift
report_dir="${REPORT_DIR:-reports}"
mkdir -p "$report_dir"
log="$report_dir/$id.log"

printf '$ %s\n' "$*" > "$log"
"$@" 2>&1 | tee -a "$log"
rc=${PIPESTATUS[0]}
echo "$rc" > "$report_dir/$id.rc"
exit "$rc"
