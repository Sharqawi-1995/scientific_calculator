import unittest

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
# cont
