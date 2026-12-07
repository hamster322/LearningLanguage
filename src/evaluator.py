import math

BINARY_OPERANDS_COUNT = 2
UNARY_OPERANDS_COUNT = 1
EXPECTED_STACK_SIZE = 1

def _apply_binary(stack, op, action):
    """Применяет бинарную операцию к стеку."""
    if len(stack) < BINARY_OPERANDS_COUNT:
        raise ValueError(f"Мало операндов для '{op}'")
    b = stack.pop()
    a = stack.pop()
    stack.append(action(a, b))


def _apply_unary(stack, op, action, validator=None):
    """Применяет унарную операцию к стеку."""
    if len(stack) < UNARY_OPERANDS_COUNT:
        raise ValueError(f"Мало операндов для '{op}'")
    a = stack.pop()
    if validator is not None:
        validator(a)
    stack.append(action(a))


def _validate_non_negative(value):
    """Проверяет, что значение неотрицательное."""
    if value < 0:
        raise ValueError("Корень из отрицательного числа")


def _is_number_node(token):
    """Проверяет, является ли токен узлом числа."""
    return isinstance(token, dict) and token.get("type") == "number"

_BINARY_OPS = {
    '+': lambda a, b: a + b,
    'pow': math.pow,
}

def _handle_binary(stack, token_str):
    """Обрабатывает бинарную операцию. Возвращает True, если обработано."""
    if token_str not in _BINARY_OPS:
        return False
    _apply_binary(stack, token_str, _BINARY_OPS[token_str])
    return True

def _handle_unary(stack, token_str):
    """Обрабатывает унарную операцию. Возвращает True, если обработано."""
    if token_str != 'sqrt':
        return False
    _apply_unary(
        stack, token_str, math.sqrt, _validate_non_negative
    )
    return True

def _resolve_token(token, context):
    """Преобразует токен в числовое значение."""
    if _is_number_node(token):
        return token["value"]
    token_str = str(token)
    if token_str in context:
        return context[token_str]
    try:
        return float(token_str)
    except ValueError:
        raise ValueError(f"Неизвестный токен: {token_str}")

def _eval_tokens(tokens, context):
    """Вычисляет постфиксное выражение."""
    stack = []
    for token in tokens:
        token_str = str(token)
        if _handle_binary(stack, token_str):
            continue
        if _handle_unary(stack, token_str):
            continue
        stack.append(_resolve_token(token, context))
    if len(stack) != EXPECTED_STACK_SIZE:
        raise ValueError("Выражение вычислено не полностью")
    return stack[0]

def evaluate(node, context):
    """Вычисляет узел AST, обновляя контекст."""
    kind = node["type"]
    if kind == "number":
        return node["value"]
    if kind == "array":
        return [evaluate(e, context) for e in node["elements"]]
    if kind == "var":
        value = evaluate(node["value"], context)
        context[node["name"]] = value
        return value
    if kind == "varref":
        name = node["name"]
        if name not in context:
            raise ValueError(f"Переменная '{name}' не объявлена")
        return context[name]
    if kind == "expr":
        return _eval_tokens(node["tokens"], context)
    raise ValueError(f"Неизвестный узел: {kind}")