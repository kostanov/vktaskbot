"""
Точка входа: Long Poll (groups.getLongPollServer + BotPolling в vkbottle).

Перед запуском нужен файл .env с VK_GROUP_TOKEN — токен сообщества с правами
на сообщения (см. README).
"""

import os
import sys

from vkbottle import Bot

from config import DB_PATH  # поднимает .env через config
from app.db import init_db
from app.handlers import labeler


def main() -> None:
    # VK_GROUP_TOKEN задаётся в .env (загружается в config при импорте)
    token = os.getenv("VK_GROUP_TOKEN")
    if not token:
        print("Ошибка: задайте VK_GROUP_TOKEN в файле .env", file=sys.stderr)
        sys.exit(1)

    # Создаём таблицу tasks, если базы ещё нет
    init_db(DB_PATH)

    # Бот на Long Poll API (run_polling → BotPolling.listen)
    bot = Bot(token=token)
    bot.labeler.load(labeler)

    print("Бот запущен (Long Poll). Остановка: Ctrl+C")
    bot.run_forever()


if __name__ == "__main__":
    main()
