"""
Операции с задачами: добавление, выборка, подготовка CSV.

Используется стандартный sqlite3 (синхронный). Из асинхронных хендлеров
вызываем через asyncio.to_thread, чтобы не блокировать цикл событий.
"""

import asyncio
import csv
import io
import sqlite3
from datetime import datetime, timezone
from typing import Dict, List, Optional, Sequence, Tuple

from app.time_format import format_created_at_msk

# Одна строка из таблицы: id, text, user, created_at
Row = Tuple[int, str, str, str]


def add_task(db_path: str, text: str, user: str) -> int:
    """Добавляет задачу и возвращает её id."""
    created = datetime.now(timezone.utc).isoformat()
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
            (text.strip(), user, created),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def fetch_all_tasks(db_path: str) -> List[Row]:
    """Возвращает все задачи по возрастанию id."""
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(
            "SELECT id, text, user, created_at FROM tasks ORDER BY id ASC"
        )
        return list(cur.fetchall())
    finally:
        conn.close()


def tasks_to_csv_bytes(
    rows: Sequence[Row],
    user_display: Optional[Dict[str, str]] = None,
) -> bytes:
    """
    Формирует CSV в памяти (UTF-8 с BOM — удобно открывать в Excel).

    Колонки: id, text, user (имя), created_at (МСК).
    user_display: id из БД → имя; без ключа подставляется сам id.
    """
    labels = user_display or {}
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "text", "user", "created_at (МСК)"])
    for task_id, text, user, created_at in rows:
        who = labels.get(user, user)
        writer.writerow(
            [task_id, text, who, format_created_at_msk(created_at)]
        )
    # \ufeff — метка порядка байтов UTF-8 для Excel на Windows
    return ("\ufeff" + buffer.getvalue()).encode("utf-8")


async def add_task_async(db_path: str, text: str, user: str) -> int:
    """Асинхронная обёртка над add_task."""
    return await asyncio.to_thread(add_task, db_path, text, user)


async def fetch_all_tasks_async(db_path: str) -> List[Row]:
    """Асинхронная обёртка над fetch_all_tasks."""
    return await asyncio.to_thread(fetch_all_tasks, db_path)
