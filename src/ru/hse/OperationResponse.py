import base64
from io import BytesIO
from typing import Any, ClassVar, Dict

from javaobj import load


class OperationResponse:
    # Константы кодов
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    # Режимы кодирования тела ответа в строке протокола "code|mode|body"
    BODY_MODE_STRING = 1
    BODY_MODE_SERIALIZED = 2
    BODY_MODE_NESTED = 3

    _ERROR_MESSAGES: ClassVar[Dict[int, str]] = {
        SUCCEED: "SUCCEED",
        ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
        NOT_LOGGED: "NOT LOGGED",
        NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
        INCORRECT_RESPONSE: "INCORRECT RESPONCE",
        UNDEFINED_ERROR: "UNDEFINED ERROR",
        INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
        NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
        ENCODING_ERROR: "ENCODING CANNOT BE MADE",
        ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
        NULL_ARGUMENT: "Null argument is prohibited",
        CONNECTION_ERROR: "No connection to server",
    }

    # Предопределенные экземпляры (публичный контракт, как в Java-версии).
    # Значения присваиваются после определения класса.
    ACCOUNT_MANAGER_RESPONSE: ClassVar["OperationResponse"]
    NO_USER_INCORRECT_PASSWORD_RESPONSE: ClassVar["OperationResponse"]
    UNDEFINED_ERROR_RESPONSE: ClassVar["OperationResponse"]
    NOT_LOGGED_RESPONSE: ClassVar["OperationResponse"]
    INCORRECT_SESSION_RESPONSE: ClassVar["OperationResponse"]
    SUCCEED_RESPONSE: ClassVar["OperationResponse"]
    NO_MONEY_RESPONSE: ClassVar["OperationResponse"]
    ENCODING_ERROR_RESPONSE: ClassVar["OperationResponse"]
    ALREADY_INITIATED_RESPONSE: ClassVar["OperationResponse"]
    NULL_ARGUMENT_EXCEPTION: ClassVar["OperationResponse"]
    CONNECTION_ERROR_RESPONSE: ClassVar["OperationResponse"]

    def __init__(self, code: int, body: Any = None):
        self.code = code
        self.body = body

    @classmethod
    def from_string(cls, string: str) -> "OperationResponse":
        """Разбирает строку протокола вида "code" или "code|mode|body".

        Любая некорректная строка превращается в UNDEFINED_ERROR,
        телом которого является исходная строка.
        """
        try:
            return cls._parse(string)
        except (ValueError, RuntimeError):
            return OperationResponse(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _parse(cls, string: str) -> "OperationResponse":
        code_part, separator, rest = string.partition("|")
        code = int(code_part)
        if not separator:
            if code < 0:
                raise ValueError(f"Negative response code: {code}")
            return OperationResponse(code, None)

        mode_part, _, payload = rest.partition("|")
        return OperationResponse(code, cls._decode_body(int(mode_part), payload))

    @classmethod
    def _decode_body(cls, mode: int, payload: str) -> Any:
        if mode == cls.BODY_MODE_STRING:
            return payload
        if mode == cls.BODY_MODE_SERIALIZED:
            return cls._response_from_string(payload)
        if mode == cls.BODY_MODE_NESTED:
            return cls.from_string(payload)
        raise ValueError(f"Unknown body mode: {mode}")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        return cls._ERROR_MESSAGES.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{message}[{self.body}]"
        return message

    @staticmethod
    def _response_from_string(string: str) -> Any:
        """Декодирует base64-строку с объектом Java-сериализации."""
        try:
            data = base64.b64decode(string)
            java_obj = load(BytesIO(data))
            return java_obj.value
        except Exception as e:
            # javaobj может бросить исключение произвольного типа на битых
            # данных; приводим всё к RuntimeError, который ожидает
            # from_string.
            raise RuntimeError(f"Deserialization error: {e}") from e


# Инициализация статических экземпляров после определения класса
OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(OperationResponse.SUCCEED)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(OperationResponse.NO_MONEY)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
