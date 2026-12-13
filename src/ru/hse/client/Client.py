from typing import AbstractSet, Optional, Union

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient

# Коды ошибок, которые клиент пробрасывает исключением; остальные
# накопленные ошибки только выводятся.
_REGISTER_FATAL = frozenset(
    {
        OperationResponse.NULL_ARGUMENT,
        OperationResponse.ALREADY_INITIATED,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.CONNECTION_ERROR,
    }
)
_LOGIN_FATAL = frozenset(
    {
        OperationResponse.NULL_ARGUMENT,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.ALREADY_LOGGED,
        OperationResponse.NO_USER_INCORRECT_PASSWORD,
    }
)
_LOGOUT_FATAL = frozenset(
    {
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.NULL_ARGUMENT,
        OperationResponse.NOT_LOGGED,
        OperationResponse.INCORRECT_SESSION,
        OperationResponse.CONNECTION_ERROR,
    }
)


class Client:
    def __init__(
        self,
        auth_source: Union[str, IAuthorizationSource, None],
        data_source: Optional[IAccountDataSource],
    ):
        if isinstance(auth_source, str):
            # Передан адрес сервера: работаем через HTTP API.
            api_client = ApiClient(auth_source)
            auth_source = api_client
            if data_source is None:
                data_source = api_client
        self.account_manager = AccountManager(auth_source, data_source)

    def register(self, login: str, password: str) -> Optional[Account]:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.register(login, password)
        if account is None:
            self._raise_new_exceptions(size, _REGISTER_FATAL)
        return account

    def login(self, login: str, password: str) -> Optional[Account]:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.login(login, password)
        if account is None:
            self._raise_new_exceptions(size, _LOGIN_FATAL)
        return account

    def logout(self, account: Optional[Account]) -> bool:
        size = len(self.account_manager.get_exceptions())
        result = self.account_manager.logout(account)
        if not result:
            self._raise_new_exceptions(size, _LOGOUT_FATAL)
        return result

    @staticmethod
    def get_balance(account: Account) -> float:
        return Client._unwrap_value(account.get_balance())

    @staticmethod
    def withdraw(account: Account, amount: float) -> float:
        return Client._unwrap_value(account.withdraw(amount))

    @staticmethod
    def deposit(account: Account, amount: float) -> float:
        return Client._unwrap_value(account.deposit(amount))

    def _raise_new_exceptions(self, since: int, fatal_codes: AbstractSet[int]) -> None:
        """Пробрасывает первую новую фатальную ошибку, остальные печатает."""
        for oe in self.account_manager.get_exceptions()[since:]:
            if oe.response.code in fatal_codes:
                raise oe
            print(oe)

    @staticmethod
    def _unwrap_value(response: OperationResponse) -> float:
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code != OperationResponse.INCORRECT_RESPONSE:
            raise OperationException(response)
        print(response)
        return float("nan")
