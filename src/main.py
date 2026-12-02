"""Точка входа CLI."""

import argparse
import sys

from src.lexer import tokenize
from src.parser import parse
from src.yaml_generator import generate_yaml


def parse_args():
    """Разбирает аргументы командной строки.

    Returns:
        Объект с разобранными аргументами.
    """
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфига в YAML."
    )
    parser.add_argument(
        "--path",
        required=True,
        help="Путь к входному файлу конфига",
    )
    return parser.parse_args()


def main():
    """Запускает трансляцию файла в YAML."""
    args = parse_args()
    input_file = args.path
    try:
        with open(input_file, "r", encoding="utf-8") as f:
            text = f.read()
        tree = tokenize(text)
        ast = parse(tree)
        print(generate_yaml(ast), end="")
    except FileNotFoundError:
        print(f"Файл не найден: {input_file}")
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()