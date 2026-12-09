import pytest
from src.lexer import tokenize
from src.parser import parse
from src.yaml_generator import generate_yaml

TEN = 10.0
TWENTY = 20.0
FIVE = 5.0
THREE = 3.0
FOUR = 4.0
TWO = 2.0
SIXTEEN = 16.0
EIGHT = 8.0
ONE = 1.0


class TestIntegration:
    def _run(self, text):
        """Выполняет полный цикл трансляции."""
        return generate_yaml(parse(tokenize(text)))

    def test_vars_only_empty_output(self):
        """Тест простых переменных."""
        out = self._run(f"var x = {TEN};\nvar y = {TWENTY};")
        assert "x:" not in out
        assert "y:" not in out
        assert "[]" in out

    def test_expression_as_value(self):
        """Тест: выражение как отдельное значение."""
        out = self._run(f"var a = {FIVE};\n#[a {THREE} +]")
        assert "a:" not in out
        assert f"- {EIGHT}" in out

    def test_pow(self):
        """Тест pow как отдельного значения."""
        out = self._run(f"#[{TWO} {THREE} pow]")
        assert f"- {EIGHT}" in out

    def test_sqrt(self):
        """Тест sqrt как отдельного значения."""
        out = self._run(f"#[{SIXTEEN} sqrt]")
        assert f"- {FOUR}" in out

    def test_array_numbers(self):
        """Тест массива чисел."""
        out = self._run(f"list( {ONE}, {TWO}, {THREE} )")
        assert f"- {ONE}" in out
        assert f"- {TWO}" in out
        assert f"- {THREE}" in out

    def test_array_with_vars(self):
        """Тест массива с переменными."""
        text = f"""
        var a = {TEN};
        var b = {TWENTY};
        list( a, b )
        """
        out = self._run(text)
        assert "a:" not in out
        assert "b:" not in out
        assert f"- {TEN}" in out
        assert f"- {TWENTY}" in out

    def test_nested_array(self):
        """Тест вложенного массива."""
        out = self._run(f"list( {ONE}, list( {TWO}, {THREE} ) )")
        assert f"- {ONE}" in out
        assert f"- {TWO}" in out
        assert f"- {THREE}" in out

    def test_single_line_comment(self):
        """Тест однострочного комментария."""
        text = f"! комм\n{TEN}"
        out = self._run(text)
        assert f"- {TEN}" in out

    def test_multi_line_comment(self):
        """Тест многострочного комментария."""
        text = f"{{{{--\nблок\n--}}}}\n{TEN}"
        out = self._run(text)
        assert f"- {TEN}" in out

    def test_complex_program(self):
        """Тест сложной программы."""
        text = f"""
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
        text = f"""
        var side = {FOUR};
        var exponent = {TWO};
        var squarearea = #[side exponent pow];
        var root = #[squarearea sqrt];
        var total = #[side root +];
        list( side, squarearea, root, total )
        """
        out = self._run(text)
        assert "side:" not in out
        assert f"- {FOUR}" in out
        assert f"- {SIXTEEN}" in out
        assert f"- {EIGHT}" in out

    def test_math_example(self):
        """Тест примера с математикой."""
        text = f"""
        var base = {TWO};
        var exp = {THREE};
        var test = #[base exp pow];
        var root = #[test sqrt];
        var total = #[test root +];
        list( base, exp, test, root, total )
        """
        out = self._run(text)
        assert "base:" not in out
        assert f"- {TWO}" in out
        assert f"- {EIGHT}" in out

    def test_mixed_list_and_values(self):
        """Тест: list и отдельные значения в одном выводе."""
        text = f"""
        var port = 8080.0;
        var timeout = 30.0;
        var maxconn = 100.0;
        var calctimeout = #[timeout timeout +];
        var safeconn = #[maxconn 20.0 +];
        list( #[port {ONE} +], calctimeout, safeconn )
        {ONE}
        """
        out = self._run(text)
        assert "port:" not in out
        assert "- 8081.0" in out
        assert "- 60.0" in out
        assert "- 120.0" in out
        assert f"- {ONE}" in out

    def test_undefined_var_in_array(self):
        """Тест неопределённой переменной в массиве."""
        with pytest.raises(ValueError, match="не объявлена"):
            self._run("list( undefined )")

    def test_undefined_var_in_expression(self):
        """Тест неопределённой переменной в выражении."""
        with pytest.raises(ValueError):
            self._run(f"#[undefined {ONE} +]")

    def test_sqrt_negative(self):
        """Тест корня из отрицательного числа."""
        with pytest.raises(ValueError, match="отрицательного"):
            self._run("#[-4.0 sqrt]")