# VK Task Bot

Командный бот для ВКонтакте на **vkbottle**: общий список задач в SQLite, команды в личных сообщениях или беседе с ботом.

## Возможности

- `/start` — приветствие и справка
- `/add текст` — добавить задачу (префиксы `/` и `!` взаимозаменяемы)
- `/list` — вывести все задачи
- `/list_csv` — получить файл `tasks.csv` (колонки: id, text, user, created_at)

Данные хранятся в SQLite (файл по умолчанию `tasks.sqlite` рядом с проектом).

## Требования

- Python 3.10+ (рекомендуется 3.10–3.13; см. ниже про 3.14)
- Зависимости из `requirements.txt` (в т.ч. vkbottle, python-dotenv)

### Python 3.14 и ошибка `AttributeError: module 'ast' has no attribute 'Num'`

В CPython 3.14 из модуля `ast` убраны устаревшие классы `Num`, `Str`, `NameConstant`. Старые версии **vkbottle** (например 4.3.x) при импорте всё ещё ссылаются на них в `vkscript_converter` и падают.

После `pip install -r requirements.txt` выполните из корня проекта:

```bash
python scripts/patch_vkbottle_py314.py
```

Скрипт правит установленный пакет в `.venv` (после `pip install --force-reinstall vkbottle` его нужно запустить снова). Альтернатива — использовать интерпретатор **Python 3.12 или 3.13** для виртуального окружения.

## Настройка

1. Создайте сообщество ВК и включите для него **Long Poll API** (раздел «Работа с API» → ключ доступа, права: сообщения сообщества и т.д.).

2. Скопируйте токен группы в файл `.env` в корне проекта:

   ```env
   VK_GROUP_TOKEN=ваш_токен_сообщества
   ```

   При необходимости укажите путь к базе:

   ```env
   DB_PATH=/полный/путь/к/tasks.sqlite
   ```

3. Активируйте виртуальное окружение и установите зависимости (если ещё не установлены):

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Linux / macOS
   pip install -r requirements.txt
   ```

## Запуск

```bash
source .venv/bin/activate
python main.py
```

Остановка: `Ctrl+C` в терминале.

## Структура проекта

- `main.py` — запуск бота (Long Poll)
- `config.py` — `DB_PATH` и загрузка `.env`
- `app/db/` — создание таблицы и работа с задачами
- `app/handlers/` — обработчики команд (labeler)
- `app/keyboards/` — заготовка под клавиатуры VK

## Примечание

Токен и файл `.env` не коммитьте в публичный репозиторий.
