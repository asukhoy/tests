"""Собирает markdown-отчёт (фактическую часть) из логов ci/run_check.sh.

Использование: python ci/build_report.py <каталог с логами> > report.md
"""

import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List, NamedTuple, Optional


class Check(NamedTuple):
    check_id: str
    title: str
    purpose: str


CHECKS: List[Check] = [
    Check("1-black", "black", "форматирование (--check --diff)"),
    Check("2-flake8", "flake8", "стиль и базовые ошибки (без CCR001)"),
    Check(
        "3-cognitive-complexity",
        "flake8-cognitive-complexity",
        "когнитивная сложность (CCR001, порог 7)",
    ),
    Check("4-pyrefly", "pyrefly", "статическая типизация (pyrefly.toml)"),
    Check("5-vulture", "vulture", "мёртвый код в src (+ белый список)"),
    Check("6-bandit", "bandit", "уязвимости в src (без фильтра уровня)"),
    Check("7-pytest", "pytest", "unit- и системные тесты"),
    Check("8-vulture-tests", "vulture (tests)", "доп. анализ tests/"),
    Check("9-bandit-tests", "bandit (tests)", "доп. анализ tests/"),
]

FENCE = "````"


def read_status(report_dir: Path, check_id: str) -> Optional[int]:
    rc_file = report_dir / f"{check_id}.rc"
    if not rc_file.exists():
        return None
    return int(rc_file.read_text(encoding="utf-8").strip())


def status_label(code: Optional[int]) -> str:
    if code is None:
        return "⏭ не запускалась"
    if code == 0:
        return "✅ успех (код 0)"
    return f"❌ ошибка (код {code})"


def header_lines() -> List[str]:
    env = os.environ
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        "# Отчёт статического анализа — фактическая часть",
        "",
        f"- Время формирования: {now}",
        f"- Python: {platform.python_version()}",
    ]
    if "GITHUB_SHA" in env:
        server = env.get("GITHUB_SERVER_URL", "https://github.com")
        repo = env.get("GITHUB_REPOSITORY", "")
        run_id = env.get("GITHUB_RUN_ID", "")
        lines += [
            f"- Репозиторий: {repo}, ветка/ref: {env.get('GITHUB_REF_NAME', '')}",
            f"- Коммит: `{env['GITHUB_SHA']}`, событие: {env.get('GITHUB_EVENT_NAME')}",
            f"- Запуск: {server}/{repo}/actions/runs/{run_id}",
        ]
    return lines + [""]


def summary_lines(report_dir: Path) -> List[str]:
    lines = [
        "## Сводка",
        "",
        "| № | Проверка | Назначение | Результат |",
        "|---|----------|------------|-----------|",
    ]
    for number, check in enumerate(CHECKS, start=1):
        code = read_status(report_dir, check.check_id)
        lines.append(
            f"| {number} | {check.title} | {check.purpose} | {status_label(code)} |"
        )
    return lines + [""]


def details_lines(report_dir: Path) -> List[str]:
    lines = ["## Консольный вывод проверок", ""]
    for number, check in enumerate(CHECKS, start=1):
        code = read_status(report_dir, check.check_id)
        lines += [f"### {number}. {check.title}", "", status_label(code), ""]
        log_file = report_dir / f"{check.check_id}.log"
        if log_file.exists():
            output = log_file.read_text(encoding="utf-8", errors="replace").rstrip()
            if len(output.splitlines()) <= 1:
                output += "\n(вывод пуст: замечаний нет)"
            lines += [f"{FENCE}text", output, FENCE, ""]
        else:
            lines += ["Проверка не запускалась: предыдущий шаг завершился ошибкой.", ""]
    return lines


def main() -> int:
    report_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "reports")
    lines = header_lines() + summary_lines(report_dir) + details_lines(report_dir)
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
