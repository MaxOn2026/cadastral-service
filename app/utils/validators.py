import re
from typing import Tuple


def is_valid_cadastral_number(number: str) -> Tuple[bool, str]:
    """
    Валидация кадастрового номера

    Формат: XX:XX:XXXXXX:XXX
    Пример: 77:01:0001001:1234
    """
    pattern = r'^\d{2}:\d{2}:\d{5,9}:\d{2,3}$'

    if not number:
        return False, "Кадастровый номер не может быть пустым"

    if not re.match(pattern, number):
        return False, "Неверный формат кадастрового номера. Ожидается: XX:XX:XXXXXX:XXX"

    return True, "OK"


def is_valid_coordinates(lat: float, lon: float) -> Tuple[bool, str]:
    """
    Валидация координат
    """
    if not -90 <= lat <= 90:
        return False, "Широта должна быть от -90 до 90"

    if not -180 <= lon <= 180:
        return False, "Долгота должна быть от -180 до 180"

    return True, "OK"