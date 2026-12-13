"""Белый список vulture для src/: публичный API, который не вызывается внутри src.

Каждая запись — реальное обращение к объекту (файл можно импортировать),
причина указана в комментарии. Подробнее — REPORT.md, раздел «vulture».
"""

from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.ApiClient import ApiClient

# Метод контракта IAuthorizationSource; реализуется в ApiClient и вызывается
# внешним кодом (в src клиент сам себя не пингует).
IAuthorizationSource.ping
ApiClient.ping

# Предопределённые ответы — публичные константы протокола (как
# public static final в Java-версии OperationResponse). Часть из них
# используется в src, остальные оставлены для внешних потребителей.
OperationResponse.ACCOUNT_MANAGER_RESPONSE
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
OperationResponse.UNDEFINED_ERROR_RESPONSE
OperationResponse.SUCCEED_RESPONSE
OperationResponse.NO_MONEY_RESPONSE
OperationResponse.ENCODING_ERROR_RESPONSE
