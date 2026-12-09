import pytest
from src.evaluator import evaluate

SAMPLE_NUMBER = 42.5
NEGATIVE_NUMBER = -3.14
TEN = 10.0
TWENTY = 20.0
FIVE = 5.0
THREE = 3.0
FOUR = 4.0
TWO = 2.0
SIXTEEN = 16.0
ZERO = 0.0
NEG_FOUR = -4.0
EIGHT = 8.0
TWENTY_FIVE = 25.0
ONE = 1.0


class TestEvaluator:
    def test_number(self):
        """Тест вычисления числа."""
        node = {"type": "number", "value": SAMPLE_NUMBER}
        assert evaluate(node, {}) == SAMPLE_NUMBER

    def test_negative_number(self):
        """Тест вычисления отрицательного числа."""
        node = {"type": "number", "value": NEGATIVE_NUMBER}
        assert evaluate(node, {}) == NEGATIVE_NUMBER

    def test_array(self):
        """Тест вычисления массива."""
        node = {
            "type": "array",
            "elements": [
                {"type": "number", "value": ONE},
                {"type": "number", "value": TWO},
            ],
        }
        assert evaluate(node, {}) == [ONE, TWO]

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
            "value": {"type": "number", "value": TEN},
        }
        assert evaluate(node, ctx) == TEN
        assert ctx["x"] == TEN

    def test_varref(self):
        """Тест ссылки на переменную."""
        ctx = {"x": TEN}
        node = {"type": "varref", "name": "x"}
        assert evaluate(node, ctx) == TEN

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
                {"type": "number", "value": FIVE},
                {"type": "number", "value": THREE},
                "+",
            ],
        }
        assert evaluate(node, {}) == EIGHT

    def test_pow(self):
        """Тест возведения в степень."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": TWO},
                {"type": "number", "value": THREE},
                "pow",
            ],
        }
        assert evaluate(node, {}) == EIGHT

    def test_sqrt(self):
        """Тест квадратного корня."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": SIXTEEN},
                "sqrt",
            ],
        }
        assert evaluate(node, {}) == FOUR

    def test_complex_expression(self):
        """Тест сложного выражения: (2+3) pow 2 = 25."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": TWO},
                {"type": "number", "value": THREE},
                "+",
                {"type": "number", "value": TWO},
                "pow",
            ],
        }
        assert evaluate(node, {}) == TWENTY_FIVE

    def test_expression_with_var(self):
        """Тест выражения с переменной."""
        ctx = {}
        evaluate(
            {
                "type": "var",
                "name": "x",
                "value": {"type": "number", "value": FIVE},
            },
            ctx,
        )
        node = {
            "type": "expr",
            "tokens": ["x", {"type": "number", "value": THREE}, "+"],
        }
        assert evaluate(node, ctx) == EIGHT

    def test_sqrt_negative(self):
        """Тест корня из отрицательного числа."""
        node = {
            "type": "expr",
            "tokens": [
                {"type": "number", "value": NEG_FOUR},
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