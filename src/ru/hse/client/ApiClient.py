import socket
from typing import Any, Dict, Tuple
from urllib.parse import urlsplit

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

# Таймаут HTTP-запросов и проверки доступности хоста, секунды.
DEFAULT_TIMEOUT = 10.0

_DEFAULT_PORTS = {"http": 80, "https": 443}


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str, timeout: float = DEFAULT_TIMEOUT):
        self.connection_uri = url
        self.timeout = timeout

    def withdraw(self, login: str, session: int, amount: float) -> OperationResponse:
        body = {"login": login, "session": session, "amount": amount}
        return self._post("/account/withdraw", body)

    def deposit(self, login: str, session: int, amount: float) -> OperationResponse:
        body = {"login": login, "session": session, "amount": amount}
        return self._post("/account/deposit", body)

    def get_balance(self, login: str, session: int) -> OperationResponse:
        body = {"login": login, "session": session}
        return self._post("/account/balance", body)

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        body = {"login": login, "session": active_session}
        return self._post("/account/logout", body)

    def ping(self, host: str, retry_count: int) -> bool:
        """Проверяет доступность хоста TCP-подключением к порту API.

        Делается до ``retry_count`` попыток (минимум одна). Хост может быть
        задан как ``name`` или ``name:port``; без порта используется порт из
        адреса сервера. Внешние процессы и shell не запускаются.
        """
        try:
            address = self._resolve_address(host)
        except ValueError:
            return False
        for _ in range(max(1, retry_count)):
            try:
                with socket.create_connection(address, timeout=self.timeout):
                    return True
            except OSError:
                continue
        return False

    def _post(self, path: str, body: Dict[str, Any]) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}{path}",
                json=body,
                headers={"Content-Type": "application/json"},
                timeout=self.timeout,
            )
            response.raise_for_status()
            # Сервер отдаёт текст в UTF-8 без charset в Content-Type, а requests
            # в этом случае декодирует как ISO-8859-1 и портит кириллицу.
            text = response.content.decode("utf-8", errors="replace")
            return OperationResponse.from_string(text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except requests.RequestException as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def _resolve_address(self, host: str) -> Tuple[str, int]:
        server = urlsplit(self.connection_uri)
        default_port = server.port or _DEFAULT_PORTS.get(server.scheme, 80)
        target = urlsplit(f"//{host}")
        return target.hostname or host, target.port or default_port
