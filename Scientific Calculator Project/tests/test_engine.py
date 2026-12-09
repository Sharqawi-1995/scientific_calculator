import unittest
import math
from calculator.engine import Calculator, CalculatorError


class TestBasicOperations(unittest.TestCase):

    def setUp(self):
        self.calc = Calculator()

    def test_add(self):
        self.assertEqual(self.calc.add(2, 3), 5)

    def test_divide_by_zero(self):
        with self.assertRaises(CalculatorError):
            self.calc.divide(5, 0)

    def test_subtract(self):
        self.assertEqual(self.calc.subtract(10, 4), 6)

    def test_add_decimals(self):
        self.assertAlmostEqual(self.calc.add(0.1, 0.2), 0.3)

    def test_modulus(self):
        self.assertEqual(self.calc.modulus(10, 3), 1)

    def test_modulus_by_zero(self):
        with self.assertRaises(CalculatorError):
            self.calc.modulus(5, 0)


class TestScientificOperations(unittest.TestCase):
    def setUp(self):
        self.calc = Calculator()

    def test_square(self):
        self.assertEqual(self.calc.square(5), 25)

    def test_cube(self):
        self.assertEqual(self.calc.cube(3), 27)

    def test_negate(self):
        self.assertEqual(self.calc.negate(5), -5)

    def test_percent(self):
        self.assertEqual(self.calc.percent(50), 0.5)

    def test_sqrt(self):
        self.assertEqual(self.calc.sqrt(16), 4)

    def test_sqrt_negative(self):
        with self.assertRaises(CalculatorError):
            self.calc.sqrt(-1)

    def test_reciprocal(self):
        self.assertEqual(self.calc.reciprocal(4), 0.25)

    def test_reciprocal_zero(self):
        with self.assertRaises(CalculatorError):
            self.calc.reciprocal(0)

    def test_power(self):
        self.assertEqual(self.calc.power(2, 3), 8)

    def test_power_zero_to_negative(self):
        with self.assertRaises(CalculatorError):
            self.calc.power(0, -1)

    def test_power_not_real(self):
        with self.assertRaises(CalculatorError):
            self.calc.power(-8, 0.5)


class TestTrigAndConstants(unittest.TestCase):
    def setUp(self):
        self.calc = Calculator()

    def test_default_mode_is_degrees(self):
        self.assertEqual(self.calc.get_angle_mode(), "degrees")

    def test_invalid_mode(self):
        with self.assertRaises(CalculatorError):
            self.calc.set_angle_mode("gradians")

    def test_sin_degrees(self):
        self.assertAlmostEqual(self.calc.sin(30), 0.5)

    def test_sin_180_is_exactly_zero(self):
        self.assertEqual(self.calc.sin(180), 0)

    def test_cos_degrees(self):
        self.assertEqual(self.calc.cos(90), 0)
        self.assertAlmostEqual(self.calc.cos(60), 0.5)

    def test_tan_degrees(self):
        self.assertAlmostEqual(self.calc.tan(45), 1)

    def test_tan_90_raises(self):
        with self.assertRaises(CalculatorError):
            self.calc.tan(90)

    def test_radians_mode(self):
        self.calc.set_angle_mode("radians")
        self.assertAlmostEqual(self.calc.sin(math.pi / 2), 1)
        with self.assertRaises(CalculatorError):
            self.calc.tan(math.pi / 2)

    def test_constants(self):
        self.assertAlmostEqual(self.calc.PI, 3.14159265, places=7)
        self.assertAlmostEqual(self.calc.E, 2.71828182, places=7)


class TestLogAndFactorial(unittest.TestCase):
    def setUp(self):
        self.calc = Calculator()

    def test_log10(self):
        self.assertEqual(self.calc.log10(1000), 3)

    def test_log10_of_one_is_zero(self):
        self.assertEqual(self.calc.log10(1), 0)

    def test_log10_invalid(self):
        with self.assertRaises(CalculatorError):
            self.calc.log10(0)
        with self.assertRaises(CalculatorError):
            self.calc.log10(-5)

    def test_ln(self):
        self.assertAlmostEqual(self.calc.ln(math.e), 1)

    def test_ln_invalid(self):
        with self.assertRaises(CalculatorError):
            self.calc.ln(0)

    def test_factorial(self):
        self.assertEqual(self.calc.factorial(5), 120)
        self.assertEqual(self.calc.factorial(0), 1)

    def test_factorial_invalid(self):
        with self.assertRaises(CalculatorError):
            self.calc.factorial(-1)
        with self.assertRaises(CalculatorError):
            self.calc.factorial(2.5)

    def test_factorial_too_large(self):
        with self.assertRaises(CalculatorError):
            self.calc.factorial(171)
