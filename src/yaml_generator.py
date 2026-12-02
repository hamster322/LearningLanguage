"""Генерация YAML из AST."""

import yaml

from src.evaluator import evaluate


def _append_result(result, value):
    """Добавляет значение в поле result."""
    if "result" not in result:
        result["result"] = value
        return
    current = result["result"]
    if isinstance(current, list):
        current.append(value)
    else:
        result["result"] = [current, value]


def _process_statement(statement, context, result):
    """Обрабатывает один оператор программы."""
    kind = statement["type"]
    if kind == "var":
        value = evaluate(statement, context)
        result[statement["name"]] = value
    elif kind == "expr":
        value = evaluate(statement, context)
        result["result"] = value
    elif kind in ("number", "array"):
        value = evaluate(statement, context)
        _append_result(result, value)


def generate_yaml(program):
    """Генерирует YAML-строку из AST программы.

    Args:
        program: корень AST.

    Returns:
        Строка YAML.
    """
    context = {}
    result = {}
    for statement in program["statements"]:
        _process_statement(statement, context, result)
    return yaml.dump(
        result,
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
    )