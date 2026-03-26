"""
Имена пользователей VK по id (метод users.get).

Нужны права токена сообщества на вызов users.get (обычно входит в стандартный набор).
"""

from typing import TYPE_CHECKING, Dict, List, Sequence

if TYPE_CHECKING:
    from vkbottle.api import ABCAPI


def _parse_user_ids(user_id_strings: Sequence[str]) -> List[int]:
    """Из строк в БД собираем уникальные целочисленные id (порядок сохраняем)."""
    seen: Dict[int, None] = {}
    out: List[int] = []
    for s in user_id_strings:
        s = (s or "").strip()
        if not s:
            continue
        try:
            uid = int(s)
        except ValueError:
            continue
        if uid not in seen:
            seen[uid] = None
            out.append(uid)
    return out


def _format_name(entry: dict) -> str:
    fn = (entry.get("first_name") or "").strip()
    ln = (entry.get("last_name") or "").strip()
    name = f"{fn} {ln}".strip()
    if not name:
        return str(entry.get("id", ""))
    return name


async def fetch_vk_user_names(api: "ABCAPI", user_id_strings: Sequence[str]) -> Dict[str, str]:
    """
    Для каждого id из БД возвращает отображаемое имя «Имя Фамилия».

    При ошибке API или отсутствии пользователя в ответе в словаре не будет ключа —
    тогда в интерфейсе можно показать сырой id.
    """
    ids = _parse_user_ids(user_id_strings)
    if not ids:
        return {}

    result: Dict[str, str] = {}
    # В одном запросе VK допускает до 1000 id
    chunk_size = 1000
    for i in range(0, len(ids), chunk_size):
        chunk = ids[i : i + chunk_size]
        try:
            raw = await api.request(
                "users.get",
                {"user_ids": ",".join(map(str, chunk))},
            )
        except Exception:
            continue
        for entry in raw.get("response") or []:
            if not isinstance(entry, dict) or "id" not in entry:
                continue
            uid = str(entry["id"])
            result[uid] = _format_name(entry)
    return result
