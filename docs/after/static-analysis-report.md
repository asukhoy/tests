# Отчёт статического анализа — фактическая часть

- Время формирования: 2026-12-13 14:41:27 UTC
- Python: 3.13.18

## Сводка

| № | Проверка | Назначение | Результат |
|---|----------|------------|-----------|
| 1 | black | форматирование (--check --diff) | ✅ успех (код 0) |
| 2 | flake8 | стиль и базовые ошибки (без CCR001) | ✅ успех (код 0) |
| 3 | flake8-cognitive-complexity | когнитивная сложность (CCR001, порог 7) | ✅ успех (код 0) |
| 4 | pyrefly | статическая типизация (pyrefly.toml) | ✅ успех (код 0) |
| 5 | vulture | мёртвый код в src (+ белый список) | ✅ успех (код 0) |
| 6 | bandit | уязвимости в src (без фильтра уровня) | ✅ успех (код 0) |
| 7 | pytest | unit- и системные тесты | ✅ успех (код 0) |
| 8 | vulture (tests) | доп. анализ tests/ | ✅ успех (код 0) |
| 9 | bandit (tests) | доп. анализ tests/ | ✅ успех (код 0) |

## Консольный вывод проверок

### 1. black

✅ успех (код 0)

````text
$ black --check --diff .
All done! ✨ 🍰 ✨
19 files would be left unchanged.
````

### 2. flake8

✅ успех (код 0)

````text
$ flake8 src --extend-ignore=CCR001
(вывод пуст: замечаний нет)
````

### 3. flake8-cognitive-complexity

✅ успех (код 0)

````text
$ flake8 src --select=CCR001 --max-cognitive-complexity=7
(вывод пуст: замечаний нет)
````

### 4. pyrefly

✅ успех (код 0)

````text
$ pyrefly check
 INFO Checking project configured at `pyrefly.toml`
 INFO 0 errors
````

### 5. vulture

✅ успех (код 0)

````text
$ vulture src vulture_whitelist.py
(вывод пуст: замечаний нет)
````

### 6. bandit

✅ успех (код 0)

````text
$ bandit -r src
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.13.18
Run started:2026-12-13 14:41:20.625642+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 560
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
````

### 7. pytest

✅ успех (код 0)

````text
$ python -m pytest -v
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-8.1.1, pluggy-1.7.0 -- .venv/bin/python
cachedir: .pytest_cache
rootdir: .
configfile: pytest.ini
testpaths: tests
plugins: platformdirs-4.14.10
collecting ... collected 71 items

tests/ru/hse/client/TestServerClientSystem.py::TestServerClientSystem::test_client_register_success PASSED [  1%]
tests/ru/hse/client/TestServerClientSystem.py::TestServerClientSystem::test_client_login_success PASSED [  2%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_login_success PASSED [  4%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_call_login_invalid_credentials PASSED [  5%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_call_login_already_logged_remote PASSED [  7%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_call_login_already_logged_local PASSED [  8%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_success PASSED [  9%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_not_logged_remote PASSED [ 11%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_not_logged_local PASSED [ 12%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_account_manager_init_null_argument_first PASSED [ 14%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_account_manager_init_null_argument_second PASSED [ 15%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_account_manager_init_null_argument_both PASSED [ 16%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_login_null_argument_first PASSED [ 18%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_login_null_argument_second PASSED [ 19%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_null_account PASSED [ 21%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_incorrect_session PASSED [ 22%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_no_source PASSED [ 23%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_success PASSED [ 25%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_exceptions[2] PASSED [ 26%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_exceptions[11] PASSED [ 28%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_exceptions[5] PASSED [ 29%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_no_source PASSED [ 30%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_no_money PASSED [ 32%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_success PASSED [ 33%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_exceptions[2] PASSED [ 35%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_exceptions[11] PASSED [ 36%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_exceptions[5] PASSED [ 38%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_no_source PASSED [ 39%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_success PASSED [ 40%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_exceptions[2] PASSED [ 42%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_exceptions[11] PASSED [ 43%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_exceptions[5] PASSED [ 45%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_account_get_login PASSED [ 46%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_correct_success PASSED [ 47%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_exceptions[11] PASSED [ 49%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_exceptions[3] PASSED [ 50%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_exceptions[1] PASSED [ 52%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_login_correct_success PASSED [ 53%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_login_already_logged PASSED [ 54%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_not_logged_remote PASSED [ 56%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_not_logged_local PASSED [ 57%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_logged_success PASSED [ 59%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_exceptions[11] PASSED [ 60%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_exceptions[5] PASSED [ 61%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_double_logout_logged_success PASSED [ 63%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_correct_success PASSED [ 64%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_local_not_logged_exceptions PASSED [ 66%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_exceptions[2] PASSED [ 67%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_exceptions[11] PASSED [ 69%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_exceptions[5] PASSED [ 70%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_correct_success PASSED [ 71%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_correct_get_balance_test_success PASSED [ 73%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_local_not_logged_exception PASSED [ 74%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_not_logged_exception_get_balance PASSED [ 76%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions[2] PASSED [ 77%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions[11] PASSED [ 78%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions[5] PASSED [ 80%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions_get_balance[2] PASSED [ 81%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions_get_balance[11] PASSED [ 83%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions_get_balance[5] PASSED [ 84%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_no_money PASSED [ 85%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_successful PASSED [ 87%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_correct_balance_success PASSED [ 88%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_not_logged_exception PASSED [ 90%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_not_logged_get_balance PASSED [ 91%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions[2] PASSED [ 92%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions[11] PASSED [ 94%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions[5] PASSED [ 95%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions_get_balance[2] PASSED [ 97%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions_get_balance[11] PASSED [ 98%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions_get_balance[5] PASSED [100%]

============================== 71 passed in 6.34s ==============================
````

### 8. vulture (tests)

✅ успех (код 0)

````text
$ vulture src tests vulture_whitelist.py vulture_whitelist_tests.py
(вывод пуст: замечаний нет)
````

### 9. bandit (tests)

✅ успех (код 0)

````text
$ bandit -r tests -c bandit_tests.yaml
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: B105,B101
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	using config: bandit_tests.yaml
[main]	INFO	running on Python 3.13.18
Run started:2026-12-13 14:41:27.539462+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1308
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
````

