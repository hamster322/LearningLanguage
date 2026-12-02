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

class _Builder(Transformer):
    """Внутренний трансформатор lark в словари AST."""

    def start(self, items):
        return _program(items)

    def statement(self, items):
        return items[0]

    def var_decl(self, items):
        return _var(str(items[0]), items[1])

    def expression(self, items):
        return _expr(items[0])

    def expression_tokens(self, items):
        return [_normalize_token(item) for item in items]

    def value(self, items):
        return items[0]

    def varref(self, items):
        return _varref(str(items[0]))

    def NUMBER(self, token):
        return _number(token)

    def array(self, items):
        return _array(items[0])

    def value_list(self, items):
        return items

    def NAME(self, token):
        return str(token)

    def OPERATOR(self, token):
        return str(token)

    def FUNCTION(self, token):
        return str(token)


def parse(tree):
    """Преобразует дерево lark в AST."""
    return _Builder().transform(tree)