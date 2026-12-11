import unittest

from calculator.engine import Calculator, CalculatorError
from calculator.parser import evaluate, evaluate_number


class TestEvaluate(unittest.TestCase):
    def test_precedence(self):
        self.assertEqual(evaluate("2+3*4"), "14")

    def test_parentheses(self):
        self.assertEqual(evaluate("(2+3)*4"), "20")

    def test_power(self):
        self.assertEqual(evaluate("2^3"), "8")
        self.assertEqual(evaluate("2^-1"), "0.5")

    def test_decimals(self):
        self.assertEqual(evaluate("0.1+0.2"), "0.3")

    def test_percent_and_modulus(self):
        self.assertEqual(evaluate("50%"), "0.5")
        self.assertEqual(evaluate("10 mod 3"), "1")

    def test_functions(self):
        self.assertEqual(evaluate("sqrt(16)"), "4")
        self.assertEqual(evaluate("log(1000)"), "3")
        self.assertEqual(evaluate("ln(e)"), "1")
        self.assertEqual(evaluate("sin(30)"), "0.5")

    def test_constants(self):
        self.assertEqual(evaluate("pi"), "3.1415926536")
        self.assertEqual(evaluate("e"), "2.7182818285")

    def test_factorial(self):
        self.assertEqual(evaluate("5!"), "120")

    def test_implicit_multiplication(self):
        self.assertEqual(evaluate("3(4+1)"), "15")
        self.assertEqual(evaluate("2pi"), "6.2831853072")
        self.assertEqual(evaluate("2sin(30)"), "1")

    def test_negative_numbers(self):
        self.assertEqual(evaluate("-5+2"), "-3")
        self.assertEqual(evaluate("2*-3"), "-6")

    def test_degrees_by_default(self):
        self.assertEqual(evaluate("sin(30)"), "0.5")

    def test_radians_mode(self):
        calc = Calculator()
        calc.set_angle_mode("radians")
        self.assertEqual(evaluate("sin(pi/2)", calc), "1")

    def test_glued_words(self):
        self.assertEqual(evaluate("pimod21"), "3.1415926536")
        self.assertEqual(evaluate("2pimod7"), "6.2831853072")


class TestVariableX(unittest.TestCase):
    def test_x_value(self):
        self.assertEqual(evaluate_number("2x+1", x=3), 7)

    def test_x_squared(self):
        self.assertEqual(evaluate_number("x^2", x=-3), 9)

    def test_x_without_value(self):
        with self.assertRaises(CalculatorError):
            evaluate("x")

    def test_x_glued_to_mod(self):
        self.assertEqual(evaluate_number("xmod3", x=7), 1)


class TestInvalidInput(unittest.TestCase):
    def test_invalid_expressions(self):
        for text in ["5/0", "sqrt(-1)", "2+", "", "foo(2)", "2+*3", "3+4)",
                     "2$3", "sin", "(-8)^0.5", "0^-1"]:
            with self.subTest(text=text):
                with self.assertRaises(CalculatorError):
                    evaluate(text)

    def test_rejects_code(self):
        for text in ["__import__('os')", "open('file')", "().__class__",
                     "exec('1')", "__builtins__"]:
            with self.subTest(text=text):
                with self.assertRaises(CalculatorError):
                    evaluate(text)
