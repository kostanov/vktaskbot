#!/usr/bin/env python3
"""
Обход сломанного импорта vkbottle на Python 3.14: в ast удалены Num, Str, NameConstant.

В vkbottle 4.3.x в vkscript_converter остаются декораторы @converter(ast.Num) и т.д.,
из‑за чего модуль падает при загрузке. Литералы уже обрабатываются через ast.Constant.

Запуск из корня проекта (после pip install -r requirements.txt):

    python scripts/patch_vkbottle_py314.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def main() -> int:
    if sys.version_info < (3, 14):
        print("Патч нужен только на Python 3.14+; у вас:", sys.version)
        return 0

    spec = importlib.util.find_spec("vkbottle")
    if spec is None or not spec.origin:
        print("vkbottle не найден в окружении", file=sys.stderr)
        return 1

    pkg = Path(spec.origin).resolve().parent
    path = pkg / "tools" / "dev" / "vkscript_converter" / "definitions.py"
    if not path.is_file():
        print("Не найден файл:", path, file=sys.stderr)
        return 1

    text = path.read_text(encoding="utf-8")
    if "@converter(ast.Num)" not in text:
        print("Патч не нужен (уже применён или другая версия vkbottle):", path)
        return 0

    # Удаляем блоки с устаревшими типами AST (есть ast.Constant).
    old_block = """@converter(ast.Num)
def num_type(d: ast.Num):
    return str(d.n)


@converter(ast.Str)
def str_type(d: ast.Str):
    return repr(d.s)


"""

    old_name = """@converter(ast.NameConstant)
def name_constant_type(d: ast.NameConstant):
    consts = {True: "true", False: "false", None: "null"}
    return consts[d.value]


"""

    if old_block not in text or old_name not in text:
        print("Не удалось найти фрагменты для замены — версия vkbottle другая.", file=sys.stderr)
        return 1

    text = text.replace(
        old_block,
        "# patch_vkbottle_py314 applied: ast.Num/Str removed in 3.14; use ast.Constant\n\n",
        1,
    )
    text = text.replace(
        old_name,
        "# patch_vkbottle_py314: ast.NameConstant removed in 3.14\n\n",
        1,
    )
    path.write_text(text, encoding="utf-8")
    print("Патч применён:", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
