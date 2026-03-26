"""
Точка входа: Long Poll (groups.getLongPollServer + BotPolling в vkbottle).

Перед запуском нужен файл .env с VK_GROUP_TOKEN — токен сообщества с правами
на сообщения (см. README).

Запуск через asyncio.run(await run_polling), а не bot.run_forever(): в сочетании
с Python 3.14 LoopWrapper может не поставить корутину в цикл (RuntimeWarning:
coroutine was never awaited).
"""

import asyncio
import os
import sys

from vkbottle import Bot

from config import DB_PATH  # поднимает .env через config
from app.db import init_db
from app.handlers import labeler


async def async_main() -> None:
    # VK_GROUP_TOKEN задаётся в .env (загружается в config при импорте)
    token = os.getenv("VK_GROUP_TOKEN")
    if not token:
        print("Ошибка: задайте VK_GROUP_TOKEN в файле .env", file=sys.stderr)
        sys.exit(1)

    init_db(DB_PATH)

    bot = Bot(token=token)
    bot.labeler.load(labeler)
    # Один цикл с asyncio.run: router.create_task использует тот же loop
    bot.loop = asyncio.get_running_loop()

    print("Бот запущен (Long Poll). Остановка: Ctrl+C")
    await bot.run_polling()


def main() -> None:
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
