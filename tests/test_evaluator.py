import pytest
from src.evaluator import evaluate

class TestEvaluator:
    def test_number(self):
        """Тест вычисления числа."""
        node = {"type": "number", "value": 42.5}
        assert evaluate(node, {}) == 42.5

    def test_negative_number(self):
        """Тест вычисления отрицательного числа."""
        node = {"type": "number", "value": -3.14}
        assert evaluate(node, {}) == -3.14

    def test_array(self):
        """Тест вычисления массива."""
        node = {
            "type": "array",
            "elements": [
                {"type": "number", "value": 1.0},
                {"type": "number", "value": 2.0},
            ],
        }
        assert evaluate(node, {}) == [1.0, 2.0]

    def test_empty_array(self):
        """Тест вычисления пустого массива."""
        node = {"type": "array", "elements": []}
        assert evaluate(node, {}) == []

    def test_var(self):
        """Тест объявления переменной."""
        ctx = {}
        node = {
            "type": "var",
            "name": "x",
            "value": {"type": "number", "value": 10.0},
        }
        assert evaluate(node, ctx) == 10.0
        assert ctx["x"] == 10.0

    def test_varref(self):
        """Тест ссылки на переменную."""
        ctx = {"x": 10.0}
        node = {"type": "varref", "name": "x"}
        assert evaluate(node, ctx) == 10.0

    def test_varref_undefined(self):
        """Тест ссылки на неопределённую переменную."""
        node = {"type": "varref", "name": "x"}
        with pytest.raises(ValueError, match="не объявлена"):
            evaluate(node, {})

    def test_addition(self):
        """Тест сложения."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": 5.0},
                {"type": "number", "value": 3.0},
                "+",
            ],
        }
        assert evaluate(node, {}) == 8.0

    def test_pow(self):
        """Тест возведения в степень."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": 2.0},
                {"type": "number", "value": 3.0},
                "pow",
            ],
        }
        assert evaluate(node, {}) == 8.0

    def test_sqrt(self):
        """Тест квадратного корня."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": 16.0},
                "sqrt",
            ],
        }
        assert evaluate(node, {}) == 4.0

    def test_complex_expression(self):
        """Тест сложного выражения: (2+3) pow 2 = 25."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": 2.0},
                {"type": "number", "value": 3.0},
                "+",
                {"type": "number", "value": 2.0},
                "pow",
            ],
        }
        assert evaluate(node, {}) == 25.0

    def test_expression_with_var(self):
        """Тест выражения с переменной."""
        ctx = {}
        evaluate(
            {
                "type": "var",
                "name": "x",
                "value": {"type": "number", "value": 5.0},
            },
            ctx,
        )
        node = {
            "type": "expr",
            "tokens": ["x", {"type": "number", "value": 3.0}, "+"],
        }
        assert evaluate(node, ctx) == 8.0

    def test_sqrt_negative(self):
        """Тест корня из отрицательного числа."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": -4.0},
                "sqrt",
            ],
        }
        with pytest.raises(ValueError, match="отрицательного"):
            evaluate(node, {})

    def test_missing_operand_binary(self):
        """Тест нехватки операндов для бинарной операции."""
        node = {"type": "expr", "tokens": ["+"]}
        with pytest.raises(ValueError, match="Мало операндов"):
            evaluate(node, {})

    def test_missing_operand_sqrt(self):
        """Тест нехватки операнда для sqrt."""
        node = {"type": "expr", "tokens": ["sqrt"]}
        with pytest.raises(ValueError, match="Мало операндов"):
            evaluate(node, {})

    def test_unknown_token(self):
        """Тест неизвестного токена."""
        node = {"type": "expr", "tokens": ["unknown"]}
        with pytest.raises(ValueError, match="Неизвестный токен"):
            evaluate(node, {})

    def test_unknown_node_type(self):
        """Тест неизвестного типа узла."""
        node = {"type": "unknown"}
        with pytest.raises(ValueError, match="Неизвестный узел"):
            evaluate(node, {})