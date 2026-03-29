# Калькулятор тарифа мобильной связи

Учебный проект на Python: расчёт стоимости по тарифам, сравнение, модульные тесты (pytest), ручные мутанты и опционально mutmut.

## Требования

- Python 3.10+ (рекомендуется 3.11+)
- Windows: tkinter обычно уже входит в установку Python

## Установка и запуск

```bash
cd CalculatorOfMobileCommunications
pip install -r requirements.txt
python main.py
```

Тесты:

```bash
python -m pytest
```

Мутационное тестирование (если установлен mutmut):

```bash
mutmut run
```

## Структура

- `src/tariff_calc/` — логика, модели, мутанты, загрузка JSON
- `gui/` — интерфейс (tkinter)
- `tests/` — pytest
- `tariffs.json` — пример списка тарифов (можно редактировать)

## Клонирование с GitHub

На другом компьютере:

```bash
git clone https://github.com/ВАШ_ЛОГИН/ИМЯ_РЕПОЗИТОРИЯ.git
cd ИМЯ_РЕПОЗИТОРИЯ
pip install -r requirements.txt
python main.py
```

Замените URL на свой репозиторий после создания на GitHub.
