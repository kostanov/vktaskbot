"""
Схема базы данных: одна таблица tasks.

Поля: id, text, user, created_at — как в задании.
"""

import sqlite3

# SQL для создания таблицы (если её ещё нет)
CREATE_TASKS_TABLE = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    user TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def init_db(db_path: str) -> None:
    """
    Создаёт файл базы и таблицу tasks.

    Вызывается один раз при старте бота из main.py.
    """
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(CREATE_TASKS_TABLE)
        conn.commit()
    finally:
        conn.close()
