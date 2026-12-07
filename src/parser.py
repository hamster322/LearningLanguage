from lark import Transformer

def _number(token):
    """Создаёт узел числа."""
    return {"type": "number", "value": float(token)}

def _array(elements):
    """Создаёт узел массива."""
    return {"type": "array", "elements": elements}

def _var(name, value):
    """Создаёт узел объявления переменной."""
    return {"type": "var", "name": name, "value": value}

def _expr(tokens):
    """Создаёт узел выражения."""
    return {"type": "expr", "tokens": tokens}

def _varref(name):
    """Создаёт узел ссылки на переменную."""
    return {"type": "varref", "name": name}

def _program(statements):
    """Создаёт корневой узел программы."""
    return {"type": "program", "statements": statements}

def _normalize_token(item):
    """Преобразует токен в строку или оставляет словарь как есть."""
    if isinstance(item, dict):
        return item
    return str(item)

class AstBuilder(Transformer):
    """Внутренний трансформатор lark в словари AST."""

    def start(self, items):
        """Корневой узел программы."""
        return _program(items)

    def statement(self, items):
        """Один оператор."""
        return items[0]

    def var_decl(self, items):
        """Объявление переменной."""
        return _var(str(items[0]), items[1])

    def expression(self, items):
        """Выражение."""
        return _expr(items[0])

    def expression_tokens(self, items):
        """Токены выражения."""
        return [_normalize_token(item) for item in items]

    def value(self, items):
        """Значение."""
        return items[0]

    def varref(self, items):
        """Ссылка на переменную."""
        return _varref(str(items[0]))

    def array(self, items):
        """Массив."""
        return _array(items[0])

    def value_list(self, items):
        """Список значений."""
        return items

    def __default_token__(self, token):
        """Обработка всех терминалов по умолчанию."""
        if token.type == "NUMBER":
            return _number(token)
        return str(token)

def parse(tree):
    """Преобразует дерево lark в AST."""
    return AstBuilder().transform(tree)