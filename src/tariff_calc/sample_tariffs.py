"""
Примеры тарифов для демонстрации и тестов.

Цифры и названия заданы вручную в учебных целях: это не выгрузка с сайтов
операторов и не «открытые API» — для реальных сравнений нужны актуальные
условия с официальных источников.
"""

from tariff_calc.models import Tariff
from tariff_calc.tariff_io import find_tariff_by_name as _find_tariff_in_list

# Условные названия; перерасход подобран умеренным (типичный порядок величин)
SBER_MOBILE_START = Tariff(
    name="СберМобайл Старт",
    base_price_rub=390.0,
    included_minutes=300,
    included_gb=20.0,
    included_sms=50,
    price_per_minute_over_rub=2.5,
    price_per_gb_over_rub=95.0,
    price_per_sms_over_rub=3.0,
    roaming_monthly_rub=490.0,
    music_monthly_rub=169.0,
    cinema_monthly_rub=299.0,
    antivirus_monthly_rub=99.0,
)

SBER_MOBILE_MAX = Tariff(
    name="СберМобайл Макс",
    base_price_rub=790.0,
    included_minutes=1200,
    included_gb=50.0,
    included_sms=300,
    price_per_minute_over_rub=1.9,
    price_per_gb_over_rub=110.0,
    price_per_sms_over_rub=2.0,
    roaming_monthly_rub=390.0,
    music_monthly_rub=169.0,
    cinema_monthly_rub=299.0,
    antivirus_monthly_rub=99.0,
)

YOTA_SIMPLE = Tariff(
    name="Yota Простой",
    base_price_rub=550.0,
    included_minutes=400,
    included_gb=30.0,
    included_sms=100,
    price_per_minute_over_rub=2.0,
    price_per_gb_over_rub=115.0,
    price_per_sms_over_rub=2.5,
    roaming_monthly_rub=550.0,
    music_monthly_rub=149.0,
    cinema_monthly_rub=349.0,
    antivirus_monthly_rub=129.0,
)

MEGAFON_LIGHT = Tariff(
    name="МегаФон Лайт",
    base_price_rub=450.0,
    included_minutes=200,
    included_gb=20.0,
    included_sms=0,
    price_per_minute_over_rub=3.0,
    price_per_gb_over_rub=125.0,
    price_per_sms_over_rub=3.5,
    roaming_monthly_rub=600.0,
    music_monthly_rub=179.0,
    cinema_monthly_rub=279.0,
    antivirus_monthly_rub=89.0,
)

DEFAULT_TARIFF_LIST: list[Tariff] = [
    SBER_MOBILE_START,
    SBER_MOBILE_MAX,
    YOTA_SIMPLE,
    MEGAFON_LIGHT,
]


def find_tariff_by_name(name: str) -> Tariff | None:
    return _find_tariff_in_list(DEFAULT_TARIFF_LIST, name)
