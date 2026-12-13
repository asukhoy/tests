"""Белый список vulture для tests/: ложные срабатывания на моках и фикстурах.

Используется только при дополнительном анализе tests/:
    vulture src tests vulture_whitelist.py vulture_whitelist_tests.py
Модули тестов не являются пакетом, поэтому применяется штатный объект
vulture.whitelist_utils.Whitelist: обращение к его атрибуту помечает имя
как используемое.
"""

from vulture.whitelist_utils import Whitelist

_ = Whitelist()

# unittest.mock настраивается присваиванием атрибутов: значение читает сам
# мок при вызове, поэтому vulture считает атрибуты «неиспользуемыми».
_.return_value
_.side_effect

# autouse-фикстура TestServerClientSystem.server_for_tests: pytest вызывает
# её сам, явных обращений в коде нет.
_.server_for_tests
