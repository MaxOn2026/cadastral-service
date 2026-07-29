"""
Юнит-тесты для валидаторов из app/utils/validators.py.

Проверяются функции:
  - is_valid_cadastral_number — валидация кадастрового номера
  - is_valid_coordinates    — валидация географических координат

Сценарии:
  - Позитивный (корректные данные)
  - Граничные значения (пустые строки, нули, границы диапазонов)
  - Некорректные входные данные (неправильный формат, None)
"""

import pytest
from app.utils.validators import is_valid_cadastral_number, is_valid_coordinates


# ═══════════════════════════════════════════════════════════════════════════════
#  is_valid_cadastral_number
# ═══════════════════════════════════════════════════════════════════════════════


class TestIsValidCadastralNumber:
    """Тесты для функции is_valid_cadastral_number."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @pytest.mark.parametrize("number", [
        "77:01:0001001:123",
        "50:20:1234567:89",
        "01:02:12345:12",
        "99:99:999999999:99",
        "00:00:00000:00",
    ])
    def test_valid_numbers(self, number):
        """
        Корректные кадастровые номера разных форматов.

        Паттерн: XX:XX:XXXXX..XXXXX:XX..XXX
        - Первый блок: 2 цифры
        - Второй блок: 2 цифры
        - Третий блок: 5-9 цифр
        - Четвёртый блок: 2-3 цифры
        """
        is_valid, msg = is_valid_cadastral_number(number)
        assert is_valid is True
        assert msg == "OK"

    # ─── Граничные значения ──────────────────────────────────────────────────

    @pytest.mark.parametrize("number, expected_msg", [
        ("", "Кадастровый номер не может быть пустым"),
        ("   ", "Неверный формат кадастрового номера. Ожидается: XX:XX:XXXXXX:XXX"),
    ])
    def test_empty_and_whitespace(self, number, expected_msg):
        """Пустая строка и строка из пробелов."""
        is_valid, msg = is_valid_cadastral_number(number)
        assert is_valid is False
        assert msg == expected_msg

    # ─── Некорректные входные данные ─────────────────────────────────────────

    @pytest.mark.parametrize("number", [
        "77:01:0001001:12345",       # слишком длинный последний блок
        "7701:0001001:1234",          # нет первого двоеточия
        "77:01:0001001",              # не хватает блока
        "abc:01:0001001:1234",        # буквы в первом блоке
        "77:01:0001001:12a4",         # буквы в последнем блоке
        "77:01:0001001:12 34",        # пробел внутри
        "777:01:0001001:1234",        # три цифры в первом блоке
        "7:01:0001001:1234",          # одна цифра в первом блоке
        "77:1:0001001:1234",          # одна цифра во втором блоке
        "77:01:0001001:",             # пустой последний блок
    ])
    def test_invalid_numbers(self, number):
        """Заведомо некорректные кадастровые номера."""
        is_valid, msg = is_valid_cadastral_number(number)
        assert is_valid is False
        assert msg == "Неверный формат кадастрового номера. Ожидается: XX:XX:XXXXXX:XXX"

    def test_none_number(self):
        """None — должен вернуть сообщение о пустом номере."""
        is_valid, msg = is_valid_cadastral_number(None)
        assert is_valid is False
        assert msg == "Кадастровый номер не может быть пустым"


# ═══════════════════════════════════════════════════════════════════════════════
#  is_valid_coordinates
# ═══════════════════════════════════════════════════════════════════════════════


class TestIsValidCoordinates:
    """Тесты для функции is_valid_coordinates."""

    # ─── Позитивный сценарий ─────────────────────────────────────────────────

    @pytest.mark.parametrize("lat, lon", [
        (55.7558, 37.6173),   # Москва
        (0.0, 0.0),           # нулевые координаты (экватор, нулевой меридиан)
        (90.0, 180.0),        # северный полюс + антимеридиан
        (-90.0, -180.0),      # южный полюс + антимеридиан
        (51.5074, -0.1278),   # Лондон
        (-33.8688, 151.2093), # Сидней
        (45.0, 90.0),         # средне-восточные координаты
    ])
    def test_valid_coordinates(self, lat, lon):
        """Корректные координаты в допустимых диапазонах."""
        is_valid, msg = is_valid_coordinates(lat, lon)
        assert is_valid is True
        assert msg == "OK"

    # ─── Граничные значения ──────────────────────────────────────────────────

    @pytest.mark.parametrize("lat, lon, expected_substring", [
        (90.0001, 0.0, "Широта"),
        (-90.0001, 0.0, "Широта"),
        (0.0, 180.0001, "Долгота"),
        (0.0, -180.0001, "Долгота"),
    ])
    def test_boundary_out_of_range(self, lat, lon, expected_substring):
        """Координаты, выходящие за пределы допустимых диапазонов."""
        is_valid, msg = is_valid_coordinates(lat, lon)
        assert is_valid is False
        assert expected_substring in msg

    # ─── Некорректные входные данные ─────────────────────────────────────────

    @pytest.mark.parametrize("lat, lon", [
        (100, 0),
        (-100, 0),
        (0, 200),
        (0, -200),
        (91, 181),
        (-91, -181),
    ])
    def test_invalid_coordinates(self, lat, lon):
        """Координаты, явно выходящие за пределы диапазонов."""
        is_valid, msg = is_valid_coordinates(lat, lon)
        assert is_valid is False

    # ─── Сценарий ошибки: неподходящие типы ─────────────────────────────────

    def test_none_coordinates(self):
        """Передача None в качестве координат (должно вызвать TypeError или аналогичную ошибку)."""
        with pytest.raises((TypeError, Exception)):
            is_valid_coordinates(None, 0.0)

    def test_string_coordinates(self):
        """Передача строк вместо чисел."""
        with pytest.raises((TypeError, Exception)):
            is_valid_coordinates("abc", 0.0)