import math

def _apply_binary(stack, op, action):
    """Применяет бинарную операцию к стеку."""
    if len(stack) < 2:
        raise ValueError(f"Мало операндов для '{op}'")
    b = stack.pop()
    a = stack.pop()
    stack.append(action(a, b))


def _is_number_node(token):
    """Проверяет, является ли токен узлом числа."""
    return isinstance(token, dict) and token.get("type") == "number"

def _eval_tokens(tokens, context):
    """Вычисляет постфиксное выражение."""
    stack = []
    for token in tokens:
        token_str = str(token)
        if _is_number_node(token):
            stack.append(token["value"])
        elif token_str == '+':
            _apply_binary(stack, '+', lambda a, b: a + b)
        elif token_str == 'pow':
            _apply_binary(stack, 'pow', math.pow)
        elif token_str == 'sqrt':
            if not stack:
                raise ValueError("Мало операндов для 'sqrt'")
            a = stack.pop()
            if a < 0:
                raise ValueError("Корень из отрицательного числа")
            stack.append(math.sqrt(a))
        elif token_str in context:
            stack.append(context[token_str])
        else:
            try:
                stack.append(float(token_str))
            except ValueError:
                raise ValueError(f"Неизвестный токен: {token_str}")
    if len(stack) != 1:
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