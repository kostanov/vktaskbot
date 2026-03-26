"""
Роуты бота: команды /start, /add, /list, /list_csv.

Подключается к основному Bot через bot.labeler.load(labeler).
"""

from vkbottle.framework.labeler import BotLabeler
from vkbottle.tools import DocMessagesUploader

from app.db.tasks import add_task_async, fetch_all_tasks_async, tasks_to_csv_bytes
from app.time_format import format_created_at_msk
from app.vk_display_names import fetch_vk_user_names
from config import DB_PATH

# Отдельный labeler — его загрузим в main.py в основной Bot
labeler = BotLabeler()


@labeler.message(command="start")
async def cmd_start(message):
    """Приветствие и краткая справка по командам."""
    await message.answer(
        "Привет! Я бот для командного списка задач.\n\n"
        "Доступные команды:\n"
        "• /add текст задачи — добавить задачу в общий список\n"
        "• /list — показать все задачи\n"
        "• /list_csv — получить файл tasks.csv с задачами\n\n"
        "Префиксы / и ! поддерживаются одинаково (например, !list)."
    )


@labeler.message(command="add")
async def cmd_add_empty(message):
    """
    Команда /add без текста: подсказка пользователю.

    Если после /add есть текст, сработает другой обработчик (regexp ниже).
    """
    await message.answer(
        "Напишите текст задачи после команды, например:\n/add Купить молоко"
    )


@labeler.message(regex=r"^[/!]add\s+(.+)$")
async def cmd_add_with_text(message, match):
    """
    Сохраняем задачу: всё, что после /add и пробела — это текст задачи.

    В context от RegexRule приходит match — кортеж групп из регулярного выражения.
    """
    task_text = match[0].strip()
    if not task_text:
        await message.answer("Текст задачи не может быть пустым.")
        return

    # user — id пользователя VK (уникально и коротко для таблицы)
    user_key = str(message.from_id)
    task_id = await add_task_async(DB_PATH, task_text, user_key)
    await message.answer(f"Задача #{task_id} добавлена.")


@labeler.message(command="list")
async def cmd_list(message):
    """Показывает все задачи текстом в чате."""
    rows = await fetch_all_tasks_async(DB_PATH)
    if not rows:
        await message.answer("Пока нет ни одной задачи. Добавьте через /add.")
        return

    names = await fetch_vk_user_names(message.ctx_api, [r[2] for r in rows])
    lines = []
    for task_id, text, user, created_at in rows:
        when = format_created_at_msk(created_at)
        who = names.get(user, user)
        lines.append(f"{task_id}. [{who}] {text}\n   (создано: {when} МСК)")

    text_out = "\n\n".join(lines)
    # Лимит сообщения VK — 4096 символов; при переполнении обрезаем
    if len(text_out) > 4000:
        text_out = text_out[:3997] + "..."
    await message.answer(text_out)


@labeler.message(command="list_csv")
async def cmd_list_csv(message):
    """Отправляет CSV-файл с колонками id, text, user, created_at."""
    rows = await fetch_all_tasks_async(DB_PATH)
    names = await fetch_vk_user_names(message.ctx_api, [r[2] for r in rows])
    data = tasks_to_csv_bytes(rows, user_display=names)

    # Загрузка документа в сообщения и отправка как вложение
    uploader = DocMessagesUploader(message.ctx_api)
    attachment = await uploader.upload(
        "tasks.csv",
        data,
        peer_id=message.peer_id,
    )
    await message.answer(
        "Список задач в формате CSV во вложении.",
        attachment=attachment,
    )
