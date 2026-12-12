"""Инструмент командной строки для учебного конфигурационного языка.

Вариант 27. Использует библиотеку lark для синтаксического разбора.
"""

import sys
import json
from lark import Lark, Transformer

CMD_DEFINE = "define"
CMD_ARRAY = "array"
CMD_EXPR = "expr"

OP_ADD = "+"
OP_SUB = "-"
OP_MUL = "*"
OP_POW = "pow"

MIN_ARGS = 2
START_STRIP = 1
END_STRIP = -1
SINGLE_CHILD = 1

with open("src/grammar.lark", "r", encoding="utf-8") as f:
    grammar = f.read()

parser = Lark(grammar, parser="lalr")


class ConfigTransformer(Transformer):
    """Преобразует дерево разбора lark в объекты Python (dict, list, int)."""

    def __init__(self):
        super().__init__()
        self.env = {}
        self.results = []

    def NUMBER(self, token):
        """Преобразует токен числа в int."""
        return int(token)

    def STRING(self, token):
        """Убирает кавычки из строки."""
        return str(token)[START_STRIP:END_STRIP]

    def NAME(self, token):
        """Возвращает имя переменной как строку."""
        return str(token)

    def _extract(self, node):
        """Извлекает значение из узла Tree, если это необходимо."""
        if isinstance(node, str) and node in self.env:
            return self.env[node]
        if hasattr(node, 'children') and len(node.children) == SINGLE_CHILD:
            return self._extract(node.children[0])
        return node

    def array(self, items):
        """Создает список из значений."""
        return [self._extract(item) for item in items]

    def define_stmt(self, items):
        """Обрабатывает объявление константы (define имя значение);"""
        name = str(items[0])
        val = self._extract(items[1])
        self.env[name] = val
        return None

    def array_stmt(self, items):
        """Обрабатывает массив, объявленный отдельно."""
        self.results.append(items[0])
        return None

    def expr_stmt(self, items):
        """Обрабатывает выражение, объявленное отдельно."""
        self.results.append(self._extract(items[0]))
        return None

    def add_op(self, items):
        """Сложение."""
        return self._extract(items[0]) + self._extract(items[1])

    def sub_op(self, items):
        """Вычитание."""
        return self._extract(items[0]) - self._extract(items[1])

    def mul_op(self, items):
        """Умножение."""
        return self._extract(items[0]) * self._extract(items[1])

    def pow_op(self, items):
        """Возведение в степень pow(a, b)."""
        return self._extract(items[0]) ** self._extract(items[1])

    def expr(self, items):
        """Возвращает результат вычисления выражения."""
        return items[0]


def main():
    """Точка входа CLI."""
    if len(sys.argv) < MIN_ARGS:
        msg = "Использование: py src/main.py <input_file>"
        print(msg, file=sys.stderr)
        sys.exit(1)

    input_path = sys.argv[1]

    try:
        with open(input_path, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        msg = f"Ошибка: файл {input_path} не найден"
        print(msg, file=sys.stderr)
        sys.exit(1)

    try:
        tree = parser.parse(text)
        transformer = ConfigTransformer()
        transformer.transform(tree)
    except Exception as e:
        msg = f"Синтаксическая ошибка: {e}"
        print(msg, file=sys.stderr)
        sys.exit(1)

    output = transformer.env
    if transformer.results:
        output["_standalone"] = transformer.results

    print(json.dumps(output, ensure_ascii=False, indent=4))


if __name__ == "__main__":
    main()