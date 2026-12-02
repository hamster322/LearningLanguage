from src.lexer import tokenize
from src.parser import parse

class TestParser:
    def test_number(self):
        """Тест разбора числа."""
        ast = parse(tokenize("var x = 42.5;"))
        assert ast["type"] == "program"
        stmt = ast["statements"][0]
        assert stmt["type"] == "var"
        assert stmt["name"] == "x"
        assert stmt["value"]["type"] == "number"
        assert stmt["value"]["value"] == 42.5

    def test_negative_number(self):
        """Тест разбора отрицательного числа."""
        ast = parse(tokenize("var x = -3.14;"))
        stmt = ast["statements"][0]
        assert stmt["value"]["value"] == -3.14

    def test_array(self):
        """Тест разбора массива."""
        ast = parse(tokenize("list( 1.0, 2.0, 3.0 )"))
        stmt = ast["statements"][0]
        assert stmt["type"] == "array"
        assert len(stmt["elements"]) == 3
        assert all(e["type"] == "number" for e in stmt["elements"])

    def test_empty_array(self):
        """Тест разбора пустого массива."""
        ast = parse(tokenize("list( )"))
        stmt = ast["statements"][0]
        assert stmt["type"] == "array"
        assert len(stmt["elements"]) == 0

    def test_array_with_vars(self):
        """Тест массива с переменными."""
        text = "var a = 10.0;\nlist( a )"
        ast = parse(tokenize(text))
        stmt = ast["statements"][1]
        assert stmt["type"] == "array"
        assert stmt["elements"][0]["type"] == "varref"
        assert stmt["elements"][0]["name"] == "a"

    def test_expression_add(self):
        """Тест выражения со сложением."""
        ast = parse(tokenize("var x = #[1.0 2.0 +];"))
        stmt = ast["statements"][0]
        assert stmt["value"]["type"] == "expr"
        tokens = stmt["value"]["tokens"]
        assert tokens[0]["type"] == "number"
        assert tokens[0]["value"] == 1.0
        assert tokens[1]["type"] == "number"
        assert tokens[1]["value"] == 2.0
        assert tokens[2] == "+"

    def test_expression_pow(self):
        """Тест выражения с pow."""
        ast = parse(tokenize("var x = #[2.0 3.0 pow];"))
        stmt = ast["statements"][0]
        tokens = stmt["value"]["tokens"]
        assert tokens[2] == "pow"

    def test_expression_sqrt(self):
        """Тест выражения с sqrt."""
        ast = parse(tokenize("var x = #[16.0 sqrt];"))
        stmt = ast["statements"][0]
        tokens = stmt["value"]["tokens"]
        assert tokens[1] == "sqrt"

    def test_expression_with_var(self):
        """Тест выражения с переменной."""
        ast = parse(tokenize("var x = #[a 1.0 +];"))
        stmt = ast["statements"][0]
        tokens = stmt["value"]["tokens"]
        assert tokens[0] == "a"
        assert tokens[1]["type"] == "number"
        assert tokens[2] == "+"

    def test_multiple_statements(self):
        """Тест нескольких операторов."""
        text = "var a = 10.0;\nvar b = 20.0;"
        ast = parse(tokenize(text))
        assert len(ast["statements"]) == 2
        assert all(s["type"] == "var" for s in ast["statements"])

    def test_nested_array(self):
        """Тест вложенного массива."""
        ast = parse(tokenize("list( 1.0, list( 2.0, 3.0 ) )"))
        stmt = ast["statements"][0]
        assert stmt["type"] == "array"
        assert stmt["elements"][1]["type"] == "array"
        assert len(stmt["elements"][1]["elements"]) == 2

    def test_varref(self):
        """Тест ссылки на переменную."""
        text = "var a = 1.0;\nlist( a )"
        ast = parse(tokenize(text))
        stmt = ast["statements"][1]
        elem = stmt["elements"][0]
        assert elem["type"] == "varref"
        assert elem["name"] == "a"