import pytest
from src.lexer import tokenize
from src.parser import parse
from src.yaml_generator import generate_yaml

class TestIntegration:
    def _run(self, text):
        """Выполняет полный цикл трансляции."""
        return generate_yaml(parse(tokenize(text)))

    def test_simple_vars(self):
        """Тест простых переменных."""
        out = self._run("var x = 10.0;\nvar y = 20.0;")
        assert "x: 10.0" in out
        assert "y: 20.0" in out

    def test_expression_add(self):
        """Тест выражения со сложением."""
        out = self._run("var a = 5.0;\nvar c = #[a 3.0 +];")
        assert "a: 5.0" in out
        assert "c: 8.0" in out

    def test_pow(self):
        """Тест pow."""
        out = self._run("var r = #[2.0 3.0 pow];")
        assert "r: 8.0" in out

    def test_sqrt(self):
        """Тест sqrt."""
        out = self._run("var r = #[16.0 sqrt];")
        assert "r: 4.0" in out

    def test_array_numbers(self):
        """Тест массива чисел."""
        out = self._run("list( 1.0, 2.0, 3.0 )")
        assert "- 1.0" in out
        assert "- 2.0" in out
        assert "- 3.0" in out

    def test_array_with_vars(self):
        """Тест массива с переменными."""
        text = """
        var a = 10.0;
        var b = 20.0;
        list( a, b )
        """
        out = self._run(text)
        assert "- 10.0" in out
        assert "- 20.0" in out

    def test_nested_array(self):
        """Тест вложенного массива."""
        out = self._run("list( 1.0, list( 2.0, 3.0 ) )")
        assert "- 1.0" in out
        assert "- 2.0" in out
        assert "- 3.0" in out

    def test_single_line_comment(self):
        """Тест однострочного комментария."""
        text = "! комм\nvar x = 10.0;"
        out = self._run(text)
        assert "x: 10.0" in out

    def test_multi_line_comment(self):
        """Тест многострочного комментария."""
        text = "{{!--\nблок\n--}}\nvar x = 10.0;"
        out = self._run(text)
        assert "x: 10.0" in out

    def test_complex_program(self):
        """Тест сложной программы."""
        text = """
        var port = 8080.0;
        var timeout = 30.0;
        var maxconn = 100.0;
        var calctimeout = #[timeout timeout +];
        var safeconn = #[maxconn 20.0 +];
        list( port, calctimeout, safeconn )
        """
        out = self._run(text)
        assert "port: 8080.0" in out
        assert "calctimeout: 60.0" in out
        assert "safeconn: 120.0" in out
        assert "- 8080.0" in out
        assert "- 60.0" in out

    def test_geometry_example(self):
        """Тест примера с геометрией."""
        text = """
        var side = 4.0;
        var exponent = 2.0;
        var squarearea = #[side exponent pow];
        var root = #[squarearea sqrt];
        var total = #[side root +];
        list( side, squarearea, root, total )
        """
        out = self._run(text)
        assert "side: 4.0" in out
        assert "squarearea: 16.0" in out
        assert "root: 4.0" in out
        assert "total: 8.0" in out

    def test_math_example(self):
        """Тест примера с математикой."""
        text = """
        var base = 2.0;
        var exp = 3.0;
        var test = #[base exp pow];
        var root = #[test sqrt];
        var total = #[test root +];
        list( base, exp, test, root, total )
        """
        out = self._run(text)
        assert "base: 2.0" in out
        assert "test: 8.0" in out
        assert "- 2.0" in out
        assert "- 8.0" in out

    def test_undefined_var_in_array(self):
        """Тест неопределённой переменной в массиве."""
        with pytest.raises(ValueError, match="не объявлена"):
            self._run("list( undefined )")

    def test_undefined_var_in_expression(self):
        """Тест неопределённой переменной в выражении."""
        with pytest.raises(ValueError):
            self._run("var x = #[undefined 1.0 +];")

    def test_sqrt_negative(self):
        """Тест корня из отрицательного числа."""
        with pytest.raises(ValueError, match="отрицательного"):
            self._run("var x = #[-4.0 sqrt];")