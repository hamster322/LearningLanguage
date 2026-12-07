import pytest
from src.lexer import tokenize
from src.parser import parse
from src.yaml_generator import generate_yaml

class TestIntegration:
    def _run(self, text):
        """Выполняет полный цикл трансляции."""
        return generate_yaml(parse(tokenize(text)))

    def test_vars_only_empty_output(self):
        """Тест простых переменных."""
        out = self._run("var x = 10.0;\nvar y = 20.0;")
        assert "x:" not in out
        assert "y:" not in out
        assert "[]" in out

    def test_expression_as_value(self):
        """Тест: выражение как отдельное значение."""
        out = self._run("var a = 5.0;\n#[a 3.0 +]")
        assert "a:" not in out
        assert "- 8.0" in out

    def test_pow(self):
        """Тест pow как отдельного значения."""
        out = self._run("#[2.0 3.0 pow]")
        assert "- 8.0" in out

    def test_sqrt(self):
        """Тест sqrt как отдельного значения."""
        out = self._run("#[16.0 sqrt]")
        assert "- 4.0" in out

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
        assert "a:" not in out
        assert "b:" not in out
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
        text = "! комм\n10.0"
        out = self._run(text)
        assert "- 10.0" in out

    def test_multi_line_comment(self):
        """Тест многострочного комментария."""
        text = "{{!--\nблок\n--}}\n10.0"
        out = self._run(text)
        assert "- 10.0" in out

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
        assert "port:" not in out
        assert "calctimeout:" not in out
        assert "- 8080.0" in out
        assert "- 60.0" in out
        assert "- 120.0" in out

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
        assert "side:" not in out
        assert "- 4.0" in out
        assert "- 16.0" in out
        assert "- 8.0" in out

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
        assert "base:" not in out
        assert "- 2.0" in out
        assert "- 8.0" in out

    def test_mixed_list_and_values(self):
        """Тест: list и отдельные значения в одном выводе."""
        text = """
        var port = 8080.0;
        var timeout = 30.0;
        var maxconn = 100.0;
        var calctimeout = #[timeout timeout +];
        var safeconn = #[maxconn 20.0 +];
        list( #[port 1.0 +], calctimeout, safeconn )
        1.0
        """
        out = self._run(text)
        assert "port:" not in out
        assert "- 8081.0" in out
        assert "- 60.0" in out
        assert "- 120.0" in out
        assert "- 1.0" in out

    def test_undefined_var_in_array(self):
        """Тест неопределённой переменной в массиве."""
        with pytest.raises(ValueError, match="не объявлена"):
            self._run("list( undefined )")

    def test_undefined_var_in_expression(self):
        """Тест неопределённой переменной в выражении."""
        with pytest.raises(ValueError):
            self._run("#[undefined 1.0 +]")

    def test_sqrt_negative(self):
        """Тест корня из отрицательного числа."""
        with pytest.raises(ValueError, match="отрицательного"):
            self._run("#[-4.0 sqrt]")