from src.lexer import tokenize
from src.parser import parse

SAMPLE_NUMBER = 42.5
NEGATIVE_NUMBER = -3.14
TEN = 10.0
TWENTY = 20.0
VAR_NAME = "x"
VAR_NAME_A = "a"
ARRAY_SIZE = 3
EMPTY_SIZE = 0
NESTED_ARRAY_SIZE = 2
STATEMENTS_COUNT = 2
ONE = 1.0
TWO = 2.0
THREE = 3.0
SIXTEEN = 16.0

class TestParser:
    def test_number(self):
        """Тест разбора числа."""
        ast = parse(tokenize(f"var {VAR_NAME} = {SAMPLE_NUMBER};"))
        assert ast["type"] == "program"
        stmt = ast["statements"][0]
        assert stmt["type"] == "var"
        assert stmt["name"] == VAR_NAME
        assert stmt["value"]["type"] == "number"
        assert stmt["value"]["value"] == SAMPLE_NUMBER

    def test_negative_number(self):
        """Тест разбора отрицательного числа."""
        ast = parse(tokenize(f"var {VAR_NAME} = {NEGATIVE_NUMBER};"))
        stmt = ast["statements"][0]
        assert stmt["value"]["value"] == NEGATIVE_NUMBER

    def test_array(self):
        """Тест разбора массива."""
        ast = parse(tokenize("list( 1.0, 2.0, 3.0 )"))
        stmt = ast["statements"][0]
        assert stmt["type"] == "array"
        assert len(stmt["elements"]) == ARRAY_SIZE
        assert all(e["type"] == "number" for e in stmt["elements"])

    def test_empty_array(self):
        """Тест разбора пустого массива."""
        ast = parse(tokenize("list( )"))
        stmt = ast["statements"][0]
        assert stmt["type"] == "array"
        assert len(stmt["elements"]) == EMPTY_SIZE

    def test_array_with_vars(self):
        """Тест массива с переменными."""
        text = f"var {VAR_NAME_A} = {TEN};\nlist( {VAR_NAME_A} )"
        ast = parse(tokenize(text))
        stmt = ast["statements"][1]
        assert stmt["type"] == "array"
        assert stmt["elements"][0]["type"] == "varref"
        assert stmt["elements"][0]["name"] == VAR_NAME_A

    def test_expression_add(self):
        """Тест выражения со сложением."""
        ast = parse(tokenize(f"var {VAR_NAME} = #[{ONE} {TWO} +];"))
        stmt = ast["statements"][0]
        assert stmt["value"]["type"] == "expr"
        tokens = stmt["value"]["tokens"]
        assert tokens[0]["type"] == "number"
        assert tokens[0]["value"] == ONE
        assert tokens[1]["type"] == "number"
        assert tokens[1]["value"] == TWO
        assert tokens[2] == "+"

    def test_expression_pow(self):
        """Тест выражения с pow."""
        ast = parse(tokenize(f"var {VAR_NAME} = #[{TWO} {THREE} pow];"))
        stmt = ast["statements"][0]
        tokens = stmt["value"]["tokens"]
        assert tokens[2] == "pow"

    def test_expression_sqrt(self):
        """Тест выражения с sqrt."""
        ast = parse(tokenize(f"var {VAR_NAME} = #[{SIXTEEN} sqrt];"))
        stmt = ast["statements"][0]
        tokens = stmt["value"]["tokens"]
        assert tokens[1] == "sqrt"

    def test_expression_with_var(self):
        """Тест выражения с переменной."""
        ast = parse(tokenize(f"var {VAR_NAME} = #[{VAR_NAME_A} {ONE} +];"))
        stmt = ast["statements"][0]
        tokens = stmt["value"]["tokens"]
        assert tokens[0] == VAR_NAME_A
        assert tokens[1]["type"] == "number"
        assert tokens[2] == "+"

    def test_multiple_statements(self):
        """Тест нескольких операторов."""
        text = f"var a = {TEN};\nvar b = {TWENTY};"
        ast = parse(tokenize(text))
        assert len(ast["statements"]) == STATEMENTS_COUNT
        assert all(s["type"] == "var" for s in ast["statements"])

    def test_nested_array(self):
        """Тест вложенного массива."""
        ast = parse(tokenize("list( 1.0, list( 2.0, 3.0 ) )"))
        stmt = ast["statements"][0]
        assert stmt["type"] == "array"
        assert stmt["elements"][1]["type"] == "array"
        assert len(stmt["elements"][1]["elements"]) == NESTED_ARRAY_SIZE

    def test_varref(self):
        """Тест ссылки на переменную."""
        text = f"var {VAR_NAME_A} = {ONE};\nlist( {VAR_NAME_A} )"
        ast = parse(tokenize(text))
        stmt = ast["statements"][1]
        elem = stmt["elements"][0]
        assert elem["type"] == "varref"
        assert elem["name"] == VAR_NAME_A