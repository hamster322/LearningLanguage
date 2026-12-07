import yaml
from src.evaluator import evaluate

def _process_statement(statement, context, result):
    """Обрабатывает один оператор программы."""
    kind = statement["type"]
    if kind == "var":
        evaluate(statement, context)
    elif kind == "array":
        value = evaluate(statement, context)
        result.extend(value)
    elif kind in ("number", "expr"):
        value = evaluate(statement, context)
        result.append(value)


def generate_yaml(program):
    """Генерирует YAML-строку из AST программы.

    Args:
        program: корень AST.

    Returns:
        Строка YAML.
    """
    context = {}
    result = []
    for statement in program["statements"]:
        _process_statement(statement, context, result)
    return yaml.dump(
        result,
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
    )