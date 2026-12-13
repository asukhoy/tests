# Домашнее задание 6 — Статический анализ и CI

**Отчёт, аналитическая часть.** Фактическая часть (консольный вывод всех проверок) собирается автоматически
в GitHub Actions: она публикуется в Summary запуска и загружается как artifact `static-analysis-report`.
Её локальная копия, полученная теми же командами, лежит в `docs/after/static-analysis-report.md`.

Студент: Артём Сухомлин (Artem Sukhomlin), НИУ ВШЭ, ФКН, ПИ, группа БПИ244.

---

## Содержание

1. [Исходное состояние](#1-исходное-состояние)
2. [Цепочка проверок и версии инструментов](#2-цепочка-проверок-и-версии-инструментов)
3. [black](#3-black)
4. [flake8](#4-flake8)
5. [flake8-cognitive-complexity](#5-flake8-cognitive-complexity)
6. [pyrefly](#6-pyrefly)
7. [vulture](#7-vulture)
8. [bandit](#8-bandit)
9. [pytest и ошибки, найденные при прогоне](#9-pytest-и-ошибки-найденные-при-прогоне)
10. [Анализ tests/ (vulture и bandit)](#10-анализ-tests-vulture-и-bandit)
11. [Реестр исключений и изменений конфигурации](#11-реестр-исключений-и-изменений-конфигурации)
12. [Изменения поведения и совместимость](#12-изменения-поведения-и-совместимость)
13. [GitHub Actions](#13-github-actions)
14. [Итог](#14-итог)

Сырые выводы анализаторов лежат в `docs/`. В `docs/before/` вывод на исходном архиве. В `docs/after-syntax-fix/`
вывод после исправления одного лишь отступа (подробности в п. 1). В `docs/after/` итоговый вывод. Полные диффы
кода: `docs/changes-src.diff` и `docs/changes-tests.diff` (второй построен относительно тестов, заранее
отформатированных black, поэтому в нём только смысловые правки).

---

## 1. Исходное состояние

Проект — Python-порт Java-клиента банковского сервиса (`ru.hse.client`). Оригинальный Java-клиент лежит
в `server/HomeTask04Java.jar`, и я использовал его как **эталон поведения**: дизассемблировал классы через
`javap -c` и сверял с ним каждое спорное место.

Результаты на исходном архиве, без изменений (`docs/before/`):

| Проверка | Код возврата | Что нашла |
|---|---|---|
| black `--check --diff` | 123 | 12 файлов надо переформатировать, 1 не парсится |
| flake8 (без CCR001) | 1 | 56 замечаний, в т.ч. **E999 IndentationError** |
| CCR001 (порог 7) | 1 | 4 метода сложнее порога |
| pyrefly | 1 | 39 ошибок + 1 предупреждение |
| vulture src | 3 | 38 находок + синтаксическая ошибка |
| bandit src | 1 | 12 проблем (High 3, Medium 6, Low 3), **AccountManager.py пропущен** |
| pytest | 2 | 4 ошибки сбора: ни один тест не запустился |

**Главная проблема — синтаксическая ошибка** в `AccountManager.py`: метод `call_register` стоял на нулевом
отступе (строка 99), а его тело и все следующие методы — на уровне класса. Из-за этого:

* flake8 выдал по файлу только E999 и не проверил его дальше;
* bandit пропустил файл целиком (`Files skipped: ... syntax error while parsing AST`);
* pyrefly считал, что у `AccountManager` нет `register_exception`, `call_login`, `logout`, `get_exceptions`;
* ни один модуль, импортирующий `Client` или `AccountManager`, не импортировался, поэтому pytest упал на сборке.

Поэтому первым шагом я исправил только отступ и заново прогнал анализаторы (`docs/after-syntax-fix/`). Так
стали видны замечания, которые синтаксическая ошибка прятала. Число находок **выросло**: flake8 — с 56 до 84,
bandit — с 12 до 16 (добавились B107 и три B101). У pyrefly ошибок стало меньше (39 → 18), но лишь потому, что
исчезли каскадные `missing-attribute`/`parse-error`; появились новые содержательные ошибки (`bad-index`,
`bad-argument-type`).

Кроме того, все `.py` были в кодировке CRLF. Я перевёл их в LF и добавил `.gitattributes`
(`* text=auto eol=lf`): иначе на Linux-раннере и в Windows-клоне файлы различались бы концами строк, и diff
показывал бы изменения в каждой строке.

## 2. Цепочка проверок и версии инструментов

Версии зафиксированы в `requirements-dev.txt`. Те же версии использовались для всех выводов «до» и «после».

| № | Команда | Версия |
|---|---|---|
| 1 | `black --check --diff .` | black 26.12.0 |
| 2 | `flake8 src --extend-ignore=CCR001` | flake8 7.5.0 |
| 3 | `flake8 src --select=CCR001 --max-cognitive-complexity=7` | flake8-cognitive-complexity 0.1.0 |
| 4 | `pyrefly check` (конфиг `pyrefly.toml` из архива, не изменён) | pyrefly 1.5.3 |
| 5 | `vulture src vulture_whitelist.py` | vulture 2.16 |
| 6 | `bandit -r src` (без `-l`/`-i`, все уровни) | bandit 1.9.4 |
| 7 | `python -m pytest -v` | pytest 8.1.1 |
| 8 | `vulture src tests vulture_whitelist.py vulture_whitelist_tests.py` | доп. анализ tests/ |
| 9 | `bandit -r tests -c bandit_tests.yaml` | доп. анализ tests/ |

Python 3.13, Java 17 (на ней собран `HomeTask04Java.jar`, class file version 61).

## 3. black

**До:** `would reformat` для 12 файлов и `cannot format AccountManager.py` (не парсится). Диф — 2770 строк
(`docs/before/black.txt`): одинарные кавычки, длинные строки, лишние пустые строки, `ApiClient (…)` с пробелом,
отсутствие перевода строки в конце файла.

**Исправление:** после исправления синтаксиса — `black .` (форматирование по стандарту, логика не меняется).
В `pyproject.toml` задан `[tool.black]`: `line-length = 88` (значение по умолчанию, указано явно, чтобы
согласовать с flake8), `target-version = py312` и исключение каталогов `server/` и `.idea/`.

**Почему `black .`, а не только `src`:** форматирование проверяется по всему репозиторию — в src, tests, ci/
и белых списках vulture. Иначе тесты и CI-скрипты остались бы неотформатированными.

**После:** `All done! 19 files would be left unchanged`, код 0.

## 4. flake8

**До:** 56 замечаний (после исправления синтаксиса — 84):

| Код | Кол-во | Место / причина | Исправление |
|---|---|---|---|
| E999 | 1 | `AccountManager.py:117` — неверный отступ `call_register` | метод возвращён в класс |
| F821 | 2 | `Account.py:15` — нет `import random`; `ApiClient.py:31` — неопределённое `timeout` | см. ниже (оба — реальные баги) |
| F401 | 7 (+4) | `string`, `Optional`, `Union`, `javaobj`, `JavaInt`, `closing`, `urlencode`; в AccountManager — `atexit`, `threading`, `collections`, `Dict` | импорты удалены |
| F811 | (+1) | `AccountManager.py:14` — `Lock` импортирован дважды | дубли импортов удалены |
| E501 | 35 (58) | длинные строки | black + `max-line-length = 88` (см. ниже) |
| W292, W293, E303, E305, E203, E225 | 12 | пробелы, пустые строки, `[ind + 1 :]`, `ERROR| \` | black |

Подробнее о двух F821, обе — реальные дефекты, а не стиль:

* `Account.__init__` вызывал `random.Random(...)`, но вместо `random` был импортирован `string`.
  **Любое** создание `Account` падало с `NameError`. Поле `_private_key`, которое там заполнялось, нигде не
  читается, а в Java-эталоне `Account` его нет вовсе. Поэтому поле удалено целиком (подробнее в разделах
  bandit и pyrefly).
* `ApiClient.withdraw` после запроса выполнял `if timeout == -999: time.sleep("5")`. Имени `timeout` не
  существует, `NameError` перехватывался общим `except Exception`, и **каждый** `withdraw` возвращал
  `UNDEFINED_ERROR` — хотя запрос уже прошёл и деньги на сервере списались. Это проверено на живом сервере:
  до исправления `withdraw -> UNDEFINED ERROR[name 'timeout' is not defined]`, после — `SUCCEED[70.0]`
  (баланс 100 − 30). Мёртвая ветка удалена.

**Конфигурация `.flake8`:**

```ini
[flake8]
max-line-length = 88
exclude = .git,__pycache__,.venv,venv,server
```

Обоснование: black форматирует под 88 символов, а flake8 по умолчанию требует 79. Без согласования
инструменты противоречат друг другу: если запустить flake8 с длиной 79 (`--isolated`) на коде, уже
отформатированном black, получим 22 E501, которые black сам же и создаёт. Правила **не отключаются**,
меняется только порог длины. Второй вариант — `black -l 79` — тоже корректен, но 88 — общепринятая пара
black/flake8, и при ней код читается лучше. `exclude` убирает из обхода каталоги, где нет исходников проекта.

**После:** пустой вывод, код 0.

## 5. flake8-cognitive-complexity

**До** (порог 7):

```
src/ru/hse/Account.py:25:5: CCR001 Cognitive complexity is too high (11 > 7)   # withdraw
src/ru/hse/Account.py:49:5: CCR001 Cognitive complexity is too high (8 > 7)    # deposit
src/ru/hse/Account.py:69:5: CCR001 Cognitive complexity is too high (9 > 7)    # get_balance
src/ru/hse/OperationResponse.py:56:5: CCR001 Cognitive complexity is too high (8 > 7)  # from_string
```

`Client.register/login/logout` были ровно на пороге (7) и дублировали друг друга.

**Рефакторинг:**

* **`Account.withdraw/deposit/get_balance`** (11/8/9 → 2/2/2). Все три метода — одна и та же цепочка
  `if/elif` по коду ответа, различаются только наборами кодов. Логика вынесена в
  `Account._map_response(response, error_codes, value_codes)` (сложность 4), а наборы кодов для каждой
  операции стали модульными константами. Наборы **точно повторяют** исходные ветки и Java-эталон
  (`tableswitch`/`lookupswitch` в `Account.class`). В частности, `deposit` по-прежнему не пробрасывает
  `INCORRECT_SESSION` — так и в Java.
* **`OperationResponse.from_string`** (8 → 1 + 3 + 3). Разбор разделён на `_parse` (разбиение
  `code|mode|body` через `str.partition`) и `_decode_body` (выбор декодера по режиму). Числа 1/2/3 заменены
  именованными константами `BODY_MODE_*`. Исчезли `elif False: return 42` (мёртвая ветка) и
  `except (ValueError, Exception): pass`.
* **`AccountManager.register/login/call_register/call_login/logout`.** Четыре одинаковых `match` с ручным
  перечислением кодов заменены наборами `frozenset` и двумя хелперами: `_open_session` (ответ с номером
  сессии → `Account`) и `_accept_account`/`_fail_with` (сохранение аккаунта или регистрация ошибки).
* **`Client.register/login/logout`** (7 → 1, хелпер `_raise_new_exceptions` — 3) и
  **`get_balance/withdraw/deposit`** (дублирование → `_unwrap_value`, 2).

**После:** пустой вывод, код 0. Максимальная сложность в проекте — 4 (`docs/after/`; проверено также с
`--max-cognitive-complexity=1`).

## 6. pyrefly

Используется `pyrefly.toml` из архива **без изменений**. В коде нет ни одного `# type: ignore`.

**До:** 39 ошибок. После исправления синтаксиса — 18 (каскадные `missing-attribute` и `parse-error` исчезли).
Разбор всех уникальных ошибок:

| Ошибка | Место | Причина | Исправление |
|---|---|---|---|
| `unknown-name random` | Account.py:15 | нет импорта | генератор удалён вместе с неиспользуемым `_private_key` |
| `unsupported-operation` set item in `list[None]` | Account.py:17 | список, объявленный как `[None]*256`, заполнялся строками | то же |
| `not-callable` got `str` | OperationResponse.py:103 | `return sb()` в `__str__` | `return f"{message}[{self.body}]"`. **Реальный баг:** `str()` любого ответа с телом падал с `TypeError`, поэтому pytest показывал `<exception str() failed>` |
| `bad-function-definition` | OperationResponse.py:114 | `helper_function()` без `self`, нигде не вызывается | удалена (мёртвый код) |
| `bad-argument-count` (×2) | AccountManager.py:65, 94 | `OperationException(OperationResponse.INCORRECT_RESPONSE, response)` | `OperationException(OperationResponse(INCORRECT_RESPONSE, response))`. **Реальный баг:** ветка `case _` падала с `TypeError`. Воспроизведено: сервер отвечает на register кодом `ALREADY_INITIATED` → до: `TypeError: __init__() takes 2 positional arguments but 3 were given`, после: исключение `INCORRECT RESPONCE[ACCOUNT WAS ALREADY INITIATED]` в очереди ошибок, как в Java |
| `missing-argument` / `unexpected-keyword code, body` | AccountManager.py:174 | `OperationException(code=..., body=...)` | то же |
| `bad-argument-type` `str \| None` → `password: str` (×2) | AccountManager.py:52, 80 | `get_encoded_password` возвращает `Optional[str]`, результат шёл в `call_*` без проверки | проверка «пустой пароль» и есть проверка `hashed is None`: `if not login or hashed is None` — тип сужается, поведение то же |
| `bad-argument-type` `Unknown \| None` → `active_session: int` | AccountManager.py:142 | сессия бралась вызовом метода, и сужение по `if not ...` не работает | сессия сохраняется в локальную переменную и проверяется `is None` |
| `bad-index` на `Collection[...]` (×3) | Client.py:23, 40, 58 | `get_exceptions()` объявлен как `Collection`, а результат режут срезом `[size:]` | возвращаемый тип — `List[OperationException]` (метод и так возвращает `list`) |
| `unknown-name timeout`, `bad-argument-type` `time.sleep("5")` | ApiClient.py:31, 33 | мёртвая ветка-«пасхалка» | удалена (см. F821) |
| `bad-override-param-name` | ApiClient.py:41 | интерфейс: `deposit(login, session, balance)`, реализация: `(…, amount)` | параметр интерфейса переименован в `amount` у `withdraw` и `deposit`: это сумма операции, а не баланс. Тесты передают аргументы позиционно |
| `bad-return` (×4) | AccountManager | следствие parse-error | исчезли после исправления синтаксиса |
| WARN `untyped-import requests` | ApiClient.py:5 | нет стабов | в `requirements-dev.txt` добавлен `types-requests`: pyrefly теперь проверяет и вызовы `requests.post` |

Дополнительно (не ошибки pyrefly, но нужно для строгой типизации): аннотированы все публичные сигнатуры,
`Account.active_session: Optional[int]`, `storage: Optional[IAccountDataSource]`. Предопределённые ответы
(`NOT_LOGGED_RESPONSE` и др.) объявлены как `ClassVar["OperationResponse"]`, а не `= None`: раньше их тип
выводился как `None`, и каждый `return OperationResponse.NOT_LOGGED_RESPONSE` типизировался неверно.
Источники в `AccountManager` больше не `Optional`: они проверяются в конструкторе, поэтому три
`assert self.server_auth_data is not None` (B101) не нужны.

**После:** `INFO 0 errors`, код 0, без предупреждений.

## 7. vulture

### 7.1. src

**До:** 38 находок + `AccountManager.py:117: unindent does not match`. Классификация:

| Находка (уверенность) | Вердикт | Действие |
|---|---|---|
| `Account.py:60` unreachable code after `return` (100%) — `return 42` | реальный мёртвый код | удалено |
| `OperationResponse.py:70` unsatisfiable `if` (100%) — `elif False` | реальный | удалено |
| `OperationResponse.py:114/117` `helper_function` + unreachable `print` | реальный | удалено |
| unused import ×7 (90%): `Optional`, `Union`, `javaobj`, `JavaInt`, `closing`, `urlencode`, `Optional` в Account | реальные (`Optional` в Account использовался только внутри строковой аннотации, которую vulture не видит) | удалены, аннотации стали обычными |
| `ApiClient.py:93` `ping_server` (60%) | реальный: нигде не вызывается, флаг `ping -1` не существует, `shell=True` (B602) | удалён |
| `retry_count` в `ping` (100%) | реальный дефект: параметр контракта игнорировался | `ping` переписан и использует `retry_count` как число попыток (раздел 8) |
| `Client.py:16` `get_account_manager` (60%) с комментарием «для тестов» | реальный: тесты его не используют | удалён |
| `Account`, `get_login`, `get_active_session`, `init_data_storage`, `Client` (60%) | ложные: используются в AccountManager и тестах, но AccountManager не парсился | исчезли после исправления синтаксиса |
| `ALREADY_INITIATED_RESPONSE`, `NULL_ARGUMENT_EXCEPTION` (60%) | константы есть, а код вместо них создавал одинаковые объекты заново | теперь используются в AccountManager, как в Java-эталоне |
| `ACCOUNT_MANAGER_RESPONSE`, `NO_USER_INCORRECT_PASSWORD_RESPONSE`, `UNDEFINED_ERROR_RESPONSE`, `SUCCEED_RESPONSE`, `NO_MONEY_RESPONSE`, `ENCODING_ERROR_RESPONSE` (по 2 находки, 60%) | ложные: публичные константы протокола (`public static final` в Java-классе `OperationResponse`) | в белый список |
| `IAuthorizationSource.ping`, `ApiClient.ping` (60%) | ложные: метод контракта, внутри src его никто не вызывает | в белый список |

**Белый список `vulture_whitelist.py`** — это валидный импортируемый Python-модуль из реальных обращений к
объектам (`OperationResponse.SUCCEED_RESPONSE` и т.д.); у каждой группы указана причина. Если константу
переименовать или удалить, белый список сломается при импорте, а не будет тихо маскировать что-то лишнее.
Пороги уверенности (`--min-confidence`) не трогал: это было бы массовым подавлением.

**После:** пустой вывод, код 0.

### 7.2. tests — см. [раздел 10](#10-анализ-tests-vulture-и-bandit).

## 8. bandit

**До** (`bandit -r src`, без фильтра уровня): 12 проблем. AccountManager.py был пропущен из-за синтаксической
ошибки; после её исправления нашлись ещё 4.

| ID | Уровень (sev/conf) | Место | Суть | Исправление |
|---|---|---|---|---|
| B602 ×2 | **High/High** | ApiClient.py:94, 97 | `subprocess.Popen(f"ping -c 1 {host}", shell=True)` — **инъекция команд**: `host = "x; rm -rf ~"` выполнит вторую команду | `ping_server` удалён (мёртвый). `ping` реализован без внешних процессов: TCP-подключение `socket.create_connection` к хосту (порт по умолчанию берётся из адреса сервера) с `retry_count` попытками и таймаутом. Это проверка доступности именно API, а не ICMP: ICMP из Python требует либо внешний процесс, либо raw-сокеты с root-правами. Проверено: `ping("localhost", 2) -> True`, закрытый порт → `False`, некорректный `"bad:port"` → `False` |
| B404 | Low/High | ApiClient.py:4 | импорт `subprocess` | импорт больше не нужен |
| B501 | **High/High** | ApiClient.py:53 | `verify=False` в `deposit` — отключена проверка TLS-сертификата (MITM) | параметр убран (по умолчанию `verify=True`) |
| B113 ×6 | Medium/Low | ApiClient.py:25, 49, 69, 81, 105, 125 | `requests.post` без `timeout`: зависший сервер навсегда блокирует клиента | шесть почти одинаковых методов сведены к `_post()`, где `timeout=self.timeout` (по умолчанию 10 с, настраивается в конструкторе) |
| B311 | Low/High | Account.py:15 | `random.Random` для «приватного ключа» | поле `_private_key` удалено: не читается, в Java-эталоне отсутствует, а ключ из некриптографического ГПСЧ с затравкой `hash(login)` был бы небезопасен |
| B403 | Low/High | OperationResponse.py:2 | `pickle` | см. ниже |
| B107 | Low/Medium | AccountManager.py:29 (скрыто) | `get_encoded_password(password: str = "")` — пустой пароль по умолчанию | значение по умолчанию убрано: все вызовы передают пароль явно |
| B101 ×3 | Low/High | AccountManager.py:98, 118, 139 (скрыто) | `assert` для проверки состояния (удаляется при `python -O`) | источники проверяются в конструкторе и типизированы как не-`Optional`, поэтому assert не нужен |

**Про `pickle` (B403).** Его использовал `to_result_string()` (режим тела 2). Это ошибка переноса с Java:
`from_string()` декодирует режим 2 как **Java-сериализацию** (`javaobj.load`), а `to_result_string()` кодировал
**pickle**. Протокол был несимметричен: `OperationResponse.from_string(OperationResponse(0, 5).to_result_string())`
возвращал `UNDEFINED_ERROR`, а сервер такие данные прочитать не может. Сериализация ответов — функция
сервера: клиент ответы только разбирает. `to_result_string` нигде в src и тестах не вызывался (vulture его не
пометил, потому что `OperationException.to_result_string` ссылался на него по имени). Средствами `javaobj`
корректную замену не сделать: `javaobj.dumps` не поддерживает `int`/`float`. Поэтому неработающий сериализатор
удалён вместе с `pickle`, а разбор (`from_string`) сохранён.

**После:** `No issues identified`, `Total lines skipped (#nosec): 0`, код 0. В src нет ни одного `# nosec`.

## 9. pytest и ошибки, найденные при прогоне

**До:** `4 errors during collection` (IndentationError) — 0 тестов выполнено. После исправления только отступа
— 60 падений из 71 (`NameError: random`).

**После:** `71 passed`, включая 2 системных теста против реального Java-сервера.

Ещё четыре дефекта проявились только при прогоне тестов и ручной проверке. Анализаторы их не видят, но они
мешали стабильному зелёному CI:

1. **Сессия с номером 0 отвергалась.** `call_register` проверял `if answer and isinstance(answer, int)`.
   На пустой базе сервер выдаёт первую сессию с номером `0`, это число ложно, и регистрация возвращала
   `INCORRECT_RESPONSE`. В Java-эталоне проверка `answer != null && answer instanceof Long`. Исправлено на
   `isinstance(...)`; `call_logout` теперь проверяет `session is None` вместо `not session`. В CI база всегда
   пустая, так что **исходный код гарантированно падал бы в GitHub Actions**. По той же причине в системном
   тесте `assert account.active_session` заменён на `is not None`.
2. **Гонка при старте сервера.** Порт 7000 открывается раньше, чем Javalin регистрирует маршруты, и первый
   запрос иногда получал `404 Not Found for url: /register` (поймано при локальном прогоне цепочки). Фикстура
   теперь, кроме порта, ждёт готовности API: опрашивает `/login`, пока ответ не перестанет быть 404. После
   исправления 12 прогонов подряд на чистой базе — все зелёные.
3. **Кодировка ответов.** Сервер отдаёт текст в UTF-8 без `charset`, `requests` декодировал его как
   ISO-8859-1, и русские сообщения сервера превращались в `Ð¸ Ð¾Ð±`. `_post` декодирует `content` как UTF-8.
4. **Риск взаимоблокировки в фикстуре.** Сервер запускался с `stdout=PIPE, stderr=PIPE`, но вывод никто не
   читал: при заполнении буфера процесс сервера блокировался бы. Теперь используется `DEVNULL`.

Кроме того, БД HSQLDB сервер хранит в `server/accounts.*` между запусками. Эти файлы добавлены в `.gitignore`,
а логины в системных тестах генерируются через `uuid` вместо `randint(0, 2000)` — подробнее в разделе 10.

## 10. Анализ tests/ (vulture и bandit)

Проверки tests/ включены в CI как шаги 8 и 9 и тоже обязаны завершаться с кодом 0.

### 10.1. vulture: `vulture src tests …`

**До:** 117 находок в tests/:

| Находка | Кол-во | Вердикт | Действие |
|---|---|---|---|
| unused attribute `return_value` | 78 | **ложные**: `unittest.mock` настраивается присваиванием атрибута, значение читает сам мок | белый список `vulture_whitelist_tests.py` |
| unused attribute `side_effect` | 5 | **ложные**: то же | белый список |
| unused method `server_for_tests` | 1 | **ложная**: `autouse`-фикстура, pytest вызывает её сам | белый список |
| unused variable `encoded_password` | 28 | **реальный** мёртвый код: остаток Java-теста, где закодированный пароль шёл в `verify(...)`; в Python-версии моки так не проверяются | удалены |
| unused variable `encodedIncorrect` | 3 | **реальный** | удалены |
| unused variable `manager` | 1 | **реальный** | удалена |
| unused attribute `activeSession` | 1 | **реальная ошибка теста**: `a.activeSession = session_id` — опечатка (Java-имя); тест «white box» думал, что выставляет сессию, а создавал новый атрибут | исправлено на `a.active_session` |

Тот же разбор AST показал ещё несколько неиспользуемых локальных переменных: `init_balance`,
`start_balance`, `delta_correct_deposit`, `data_source`, `correct_password`. vulture их **не видит**, потому
что сопоставляет имена глобально, а в других тестах переменные с такими именами читаются. Эти переменные тоже
удалены. Вместе с ними ушли ставшие неиспользуемыми импорты (`AccountManager`, `Account`) и f-строка без
подстановок.

**Белый список tests** (`vulture_whitelist_tests.py`) записан в штатном формате
`vulture.whitelist_utils.Whitelist`: каталог tests не является пакетом, и сослаться на объекты импортом нельзя.

**После:** пустой вывод, код 0.

### 10.2. bandit: `bandit -r tests`

**До:** 182 проблемы (все Low).

| ID | Кол-во | Вердикт | Действие |
|---|---|---|---|
| B101 assert_used | 142 | **ложные**: `assert` — штатный механизм pytest, тесты не запускаются с `-O` | пропуск в `bandit_tests.yaml` (только для tests/) |
| B105 hardcoded_password_string | 32 | **ложные**: `'somePassword'`/`'wrongPassword'` — тестовые данные для моков и локального сервера, не секреты | пропуск в `bandit_tests.yaml` |
| B311 random | 2 | **реальный недочёт**, хоть и не про криптографию: `randint(0, 2000)` для «уникального» логина при постоянной БД давал коллизии между запусками → флаки | `uuid.uuid4().hex[:12]` |
| B110 try/except/pass | 2 | **реальный недочёт**: в teardown фикстуры исключения проглатывались | остановка сервера переписана: `process.communicate("stop\n", timeout=5)`, при `TimeoutExpired` → `kill()`; запуск и остановка обёрнуты в `try/finally`, поэтому сервер гасится, даже если упал старт |
| B607 partial path | 1 | **реальный**: `java` искалась через PATH | путь ищется через `shutil.which("java")`, при отсутствии — понятная ошибка |
| B404 import subprocess | 1 | **ложная**: subprocess нужен, чтобы поднять тестовый сервер | точечный `# nosec B404` с комментарием |
| B603 subprocess without shell | 1 | **ложная**: аргументы фиксированы (абсолютный путь к java, jar из репозитория), без shell и внешнего ввода | точечный `# nosec B603` с комментарием |

Кроме того, три конструкции `try: … except OperationException as _: pass` в тестах данных заменены на
`with contextlib.suppress(OperationException):` — то же поведение, но явнее.

**После:** `No issues identified`, код 0 (`skipped due to #nosec: 2`).

## 11. Реестр исключений и изменений конфигурации

Ниже **полный** список мест, где замечание закрыто настройкой, а не правкой кода. Ничего другого нет:
в src нет `# noqa`, `# type: ignore` и `# nosec`.

| Где | Что | Область | Обоснование |
|---|---|---|---|
| `.flake8` | `max-line-length = 88` | src | согласование с black (п. 4); правила не отключены |
| `.flake8` | `exclude = …,server` | обход файлов | в `server/` только jar-файлы |
| `pyproject.toml` | `[tool.black]` line-length 88, py312, exclude `server/`, `.idea/` | форматирование | п. 3 |
| `vulture_whitelist.py` | `ping` (2), 6 предопределённых ответов | src | публичный контракт (п. 7.1) |
| `vulture_whitelist_tests.py` | `return_value`, `side_effect`, `server_for_tests` | только tests | механика mock и pytest (п. 10.1) |
| `bandit_tests.yaml` | `skips: B101, B105` | только tests | assert pytest и тестовые пароли (п. 10.2) |
| `tests/.../TestServerClientSystem.py` | `# nosec B404`, `# nosec B603` | 2 строки | запуск тестового сервера фиксированной командой (п. 10.2) |
| `requirements-dev.txt` | `types-requests` | pyrefly | стабы вместо подавления `untyped-import` |
| `pyrefly.toml` | **не изменён** | — | используется конфигурация из архива |

## 12. Изменения поведения и совместимость

Функциональность, которую проверяют тесты, сохранена: все 71 тест проходят. Ниже — все места, где
поведение или публичный интерфейс изменились намеренно:

| Изменение | Причина |
|---|---|
| `Account._private_key` удалён | не используется, нет в Java, B311 и F821 (п. 4, 8) |
| `AccountManager.init()` удалён, проверка аргументов — в конструкторе | в Java метод `private`; после конструктора повторный вызов всё равно всегда бросал `ALREADY_INITIATED`; так источники типизируются как не-`Optional` без `assert` |
| `AccountManager`: сессия `0` принимается; `logout` под `accounts_lock`, как `register`/`login` | баг переноса (п. 9); единообразная потокобезопасность |
| `AccountManager.get_encoded_password` без значения по умолчанию | B107 |
| `OperationResponse.to_result_string`, `OperationException.to_result_string` удалены | несимметричный pickle-сериализатор, функция сервера (п. 8) |
| `OperationResponse.from_string`: строгий формат `code` / `code\|mode\|body` | раньше `"0\|12"` случайно разбиралось как режим 1 (через срез `[:-1]`), теперь это `UNDEFINED_ERROR`, как и любая другая некорректная строка |
| `OperationException` вызывает `super().__init__` | корректные `args` у исключения |
| `ApiClient.ping_server` удалён; `ping` — TCP-проверка с `retry_count` попытками | B602, мёртвый код (п. 8) |
| `ApiClient`: таймаут (параметр конструктора), `verify` по умолчанию, перехват `requests.RequestException` вместо `Exception`, декодирование UTF-8 | B113, B501, п. 9 |
| `Client.get_account_manager` удалён | мёртвый код (п. 7.1) |
| `Client(url, data_source)` с непустым `data_source` использует `ApiClient(url)` для авторизации | раньше в `AccountManager` попадала строка вместо источника; это падало при первом вызове и не проходило типизацию |
| Интерфейсы: параметр `balance` → `amount` | `bad-override-param-name` (п. 6) |

## 13. GitHub Actions

Файл `.github/workflows/static-analysis.yml`:

* запускается на `push` и `pull_request`, права — только `contents: read`;
* ставит Python 3.13 и Java 17 (для системных тестов), зависимости проекта (`requirements.txt`) и анализаторы
  (`requirements-dev.txt`, версии зафиксированы);
* выполняет 6 проверок, pytest и 2 дополнительные проверки tests/ — **каждая отдельным шагом в заданном
  порядке**. Шаг запускается только после успеха предыдущего;
* каждая проверка запускается через `ci/run_check.sh <id> <команда>`. Скрипт дублирует вывод в консоль и в
  `reports/<id>.log`, пишет код возврата в `reports/<id>.rc` и **завершается с кодом самой проверки**
  (`set -o pipefail` + `PIPESTATUS`). Поэтому упавший анализатор делает упавшим шаг и весь запуск;
* `ci/build_report.py` собирает из логов markdown-отчёт: сводная таблица с кодами возврата и консольный вывод
  каждой проверки. Отчёт пишется в `$GITHUB_STEP_SUMMARY` (виден на странице запуска) и загружается как
  artifact `static-analysis-report`.

**Нет «зелёных заглушек»:** в workflow нет ни `|| true`, ни `continue-on-error`. Единственное `if: always()`
стоит на сборке и загрузке отчёта. Оно не меняет статус job (упавший шаг уже сделал запуск красным) и нужно,
чтобы при падении в artifact попал вывод упавшего анализатора. Шаги, которые не запускались, помечаются в
отчёте как «⏭ не запускалась».

`ci/run_all.sh` — локальный аналог workflow с теми же командами в том же порядке. Им получены выводы в
`docs/after/`. Требование «повторный запуск ранних проверок после правок поздних шагов не ломается» проверено
так: после всех правок цепочка из 9 шагов прогнана заново с нуля, на чистой базе сервера, и все шаги вернули 0.
Также проверено, что черновой прогон с упавшим pytest корректно помечает шаги 8–9 как незапускавшиеся.

## 14. Итог

| Проверка | До | После |
|---|---|---|
| black | 123 (13 файлов) | **0** |
| flake8 | 1 (56 / 84 замечания) | **0** |
| CCR001 ≤ 7 | 1 (4 метода, макс. 11) | **0** (макс. 4) |
| pyrefly | 1 (39 ошибок) | **0** (0 ошибок, 0 предупреждений) |
| vulture src | 3 (38 находок) | **0** |
| bandit src | 1 (12 + 4 скрытых; 3 High) | **0** |
| pytest | 2 (0 тестов запущено) | **0** (71 passed) |
| vulture tests | 117 находок | **0** |
| bandit tests | 182 находки | **0** |

Помимо стиля, анализаторы нашли реальные дефекты, из-за которых клиент не работал:

* `IndentationError`: модуль не импортировался;
* `NameError` при создании любого `Account`;
* `withdraw` всегда сообщал об ошибке, хотя деньги списывались;
* `TypeError` в ветках обработки ошибок `register`/`login`/`logout`;
* `TypeError` в `str()` ответа;
* инъекция команд через `shell=True`;
* отключённая проверка TLS;
* бесконечное ожидание без таймаутов;
* несимметричный сериализатор на `pickle`.

Прогон тестов и сверка с Java-эталоном дополнительно выявили потерю сессии `0`, гонку при старте сервера и
порчу кириллицы в ответах.
