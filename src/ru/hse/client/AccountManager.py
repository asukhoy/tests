from collections import deque
from threading import Lock
from typing import Collection, Deque, Dict, List, Optional

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse

# Коды ответа сервера, которые call_* возвращают вызывающему как есть.
_CALL_REGISTER_PASSTHROUGH = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.ALREADY_INITIATED,
    }
)
_CALL_LOGIN_PASSTHROUGH = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.NO_USER_INCORRECT_PASSWORD,
        OperationResponse.ALREADY_LOGGED,
    }
)
_CALL_LOGOUT_PASSTHROUGH = frozenset(
    {
        OperationResponse.SUCCEED,
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.NOT_LOGGED,
        OperationResponse.INCORRECT_SESSION,
    }
)

# Коды ошибок, которые register/login/logout сохраняют без обёртки;
# любые другие коды оборачиваются в INCORRECT_RESPONSE.
_REGISTER_ERRORS = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.INCORRECT_RESPONSE,
        OperationResponse.ALREADY_LOGGED,
    }
)
_LOGIN_ERRORS = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.NO_USER_INCORRECT_PASSWORD,
        OperationResponse.INCORRECT_RESPONSE,
        OperationResponse.ALREADY_LOGGED,
    }
)
_LOGOUT_ERRORS = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.NOT_LOGGED,
        OperationResponse.INCORRECT_SESSION,
        OperationResponse.INCORRECT_RESPONSE,
    }
)


class AccountManager:
    def __init__(
        self,
        serv: Optional[IAuthorizationSource],
        server_accounts_data: Optional[IAccountDataSource],
    ):
        if serv is None or server_accounts_data is None:
            raise OperationException(OperationResponse.NULL_ARGUMENT_EXCEPTION)
        self.server_auth_data: IAuthorizationSource = serv
        self.server_accounts_data: IAccountDataSource = server_accounts_data
        self.exceptions_list: Deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: Dict[str, Account] = {}

    @staticmethod
    def get_encoded_password(password: str) -> Optional[str]:
        return f"encoded_{password}" if password else None

    def register(self, login: str, password: str) -> Optional[Account]:
        hashed = self.get_encoded_password(password)
        if not login or hashed is None:
            self._fail(OperationResponse.NULL_ARGUMENT_EXCEPTION)
            return None

        with self.accounts_lock:
            if login in self.active_accounts:
                self._fail(OperationResponse.ALREADY_INITIATED_RESPONSE)
                return None
            response = self.call_register(login, hashed)
            return self._accept_account(login, response, _REGISTER_ERRORS)

    def login(self, login: str, password: str) -> Optional[Account]:
        hashed = self.get_encoded_password(password)
        if not login or hashed is None:
            self._fail(OperationResponse.NULL_ARGUMENT_EXCEPTION)
            return None

        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account is not None:
                self._fail(
                    OperationResponse(
                        OperationResponse.ALREADY_LOGGED,
                        active_account.active_session,
                    )
                )
                return None
            response = self.call_login(login, hashed)
            return self._accept_account(login, response, _LOGIN_ERRORS)

    def call_register(self, login: str, password: str) -> OperationResponse:
        response = self.server_auth_data.register(login, password)
        return self._open_session(login, response, _CALL_REGISTER_PASSTHROUGH)

    def call_login(self, login: str, password: str) -> OperationResponse:
        response = self.server_auth_data.login(login, password)
        return self._open_session(login, response, _CALL_LOGIN_PASSTHROUGH)

    def call_logout(self, account: Account) -> OperationResponse:
        session = account.get_active_session()
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.server_auth_data.logout(account.get_login(), session)
        if response.code in _CALL_LOGOUT_PASSTHROUGH:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def logout(self, account: Optional[Account]) -> bool:
        if account is None or not account.get_login():
            self._fail(OperationResponse.NULL_ARGUMENT_EXCEPTION)
            return False

        with self.accounts_lock:
            active_account = self.active_accounts.get(account.get_login())
            if active_account is None:
                self._fail(OperationResponse.NOT_LOGGED_RESPONSE)
                return False
            response = self.call_logout(active_account)
            if response.code == OperationResponse.SUCCEED:
                del self.active_accounts[account.get_login()]
                return True

        self._fail_with(response, _LOGOUT_ERRORS)
        return False

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> List[OperationException]:
        with self.exceptions_lock:
            # Возвращаем копию, чтобы вызывающий код не менял очередь.
            return list(self.exceptions_list)

    def _open_session(
        self,
        login: str,
        response: OperationResponse,
        passthrough: Collection[int],
    ) -> OperationResponse:
        """Превращает ответ сервера с номером сессии в ответ с Account."""
        if response.code == OperationResponse.SUCCEED:
            session = response.body
            if isinstance(session, int):
                account = Account(login)
                account.active_session = session
                account.init_data_storage(self.server_accounts_data)
                return OperationResponse(OperationResponse.SUCCEED, account)
        elif response.code in passthrough:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def _accept_account(
        self,
        login: str,
        response: OperationResponse,
        known_errors: Collection[int],
    ) -> Optional[Account]:
        account = response.body
        if response.code == OperationResponse.SUCCEED and isinstance(account, Account):
            self.active_accounts[login] = account
            return account
        self._fail_with(response, known_errors)
        return None

    def _fail(self, response: OperationResponse) -> None:
        self.register_exception(OperationException(response))

    def _fail_with(
        self, response: OperationResponse, known_errors: Collection[int]
    ) -> None:
        if response.code in known_errors:
            self._fail(response)
        else:
            self._fail(
                OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
            )
