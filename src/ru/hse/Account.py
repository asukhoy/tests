from typing import Collection, Dict, Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse

# Коды ошибок хранилища, которые аккаунт превращает в предопределённые
# ответы без тела.
_KNOWN_ERRORS: Dict[int, OperationResponse] = {
    OperationResponse.CONNECTION_ERROR: OperationResponse.CONNECTION_ERROR_RESPONSE,
    OperationResponse.NOT_LOGGED: OperationResponse.NOT_LOGGED_RESPONSE,
    OperationResponse.INCORRECT_SESSION: OperationResponse.INCORRECT_SESSION_RESPONSE,
}

# Для каждой операции: какие коды ошибок из _KNOWN_ERRORS она пробрасывает
# и какие коды должны нести в теле значение баланса (float).
_WITHDRAW_ERRORS = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.INCORRECT_SESSION,
    OperationResponse.NOT_LOGGED,
)
_WITHDRAW_VALUES = (OperationResponse.SUCCEED, OperationResponse.NO_MONEY)

_DEPOSIT_ERRORS = (OperationResponse.CONNECTION_ERROR, OperationResponse.NOT_LOGGED)
_DEPOSIT_VALUES = (OperationResponse.SUCCEED,)

_BALANCE_ERRORS = (
    OperationResponse.CONNECTION_ERROR,
    OperationResponse.NOT_LOGGED,
    OperationResponse.INCORRECT_SESSION,
)
_BALANCE_VALUES = (OperationResponse.SUCCEED,)


class Account:
    def __init__(self, login: str):
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)
        return self._map_response(response, _WITHDRAW_ERRORS, _WITHDRAW_VALUES)

    def deposit(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._map_response(response, _DEPOSIT_ERRORS, _DEPOSIT_VALUES)

    def get_balance(self) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        return self._map_response(response, _BALANCE_ERRORS, _BALANCE_VALUES)

    def init_data_storage(self, accounts_data: Optional[IAccountDataSource]) -> None:
        self.storage = accounts_data

    @staticmethod
    def _map_response(
        response: OperationResponse,
        error_codes: Collection[int],
        value_codes: Collection[int],
    ) -> OperationResponse:
        """Нормализует ответ хранилища.

        * известная ошибка -> предопределённый ответ без тела;
        * UNDEFINED_ERROR -> ответ как есть;
        * код со значением и телом float -> новый ответ с этим значением;
        * всё остальное -> INCORRECT_RESPONSE с исходным ответом в теле.
        """
        code = response.code
        if code in error_codes:
            return _KNOWN_ERRORS[code]
        if code == OperationResponse.UNDEFINED_ERROR:
            return response
        if code in value_codes and isinstance(response.body, float):
            return OperationResponse(code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
