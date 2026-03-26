"""
Настройки приложения (путь к базе данных).

Переменные из .env подхватываются при импорте этого модуля.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Путь к файлу SQLite: по умолчанию рядом с проектом, можно задать DB_PATH в .env
DB_PATH = os.environ.get("DB_PATH", str(Path(__file__).resolve().parent / "tasks.sqlite"))
