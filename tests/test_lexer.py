import pytest

from src.lexer import tokenize

ONE = 1.0

class TestLexer:
    def test_number(self):
        """Тест разбора числа."""
        tree = tokenize(f"var x = 42.0;")
        assert tree is not None

    def test_negative_number(self):
        """Тест разбора отрицательного числа."""
        tree = tokenize("var x = -3.14;")
        assert tree is not None

    def test_positive_number(self):
        """Тест разбора числа с явным плюсом."""
        tree = tokenize("var x = +5.5;")
        assert tree is not None

    def test_array(self):
        """Тест разбора массива."""
        tree = tokenize(f"list( {ONE}, 2.0, 3.0 )")
        assert tree is not None

    def test_empty_array(self):
        """Тест разбора пустого массива."""
        tree = tokenize("list( )")
        assert tree is not None

    def test_single_line_comment(self):
        """Тест однострочного комментария."""
        tree = tokenize(f"! комментарий\nvar x = {ONE};")
        assert tree is not None

    def test_multi_line_comment(self):
        """Тест многострочного комментария."""
        text = f"{{{{-- многострочный\nкомментарий --}}}}\nvar x = {ONE};"
        tree = tokenize(text)
        assert tree is not None

    def test_expression_add(self):
        """Тест выражения со сложением."""
        tree = tokenize(f"var x = #[{ONE} 2.0 +];")
        assert tree is not None

    def test_expression_pow(self):
        """Тест выражения с pow."""
        tree = tokenize("var x = #[2.0 3.0 pow];")
        assert tree is not None

    def test_expression_sqrt(self):
        """Тест выражения с sqrt."""
        tree = tokenize("var x = #[16.0 sqrt];")
        assert tree is not None

    def test_array_with_vars(self):
        """Тест массива с переменными."""
        text = f"var a = {ONE};\nlist( a )"
        tree = tokenize(text)
        assert tree is not None

    def test_complex_program(self):
        """Тест сложной программы."""
        text = """
        ! cfg
        var port = 8080.0;
        var timeout = 30.0;
        var calc = #[timeout timeout +];
        list( port, calc )
        """
        tree = tokenize(text)
        assert tree is not None

    def test_syntax_error(self):
        """Тест синтаксической ошибки."""
        with pytest.raises(Exception):
            tokenize("var x = ;")

    def test_missing_semicolon(self):
        """Тест отсутствия точки с запятой."""
        with pytest.raises(Exception):
            tokenize("var x = 1.0")

    def test_invalid_name(self):
        """Тест некорректного имени с цифрой."""
        with pytest.raises(Exception):
            tokenize("var x1 = 1.0;")