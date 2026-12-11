# ERROR CLASS
# CalculatorError - the one error the UI will catch and display

# BINARY OPERATIONS
# add(a, b)
# subtract(a, b)
# multiply(a, b)
# divide(a, b) - error if b is 0
# modulus(a, b) - error if b is 0
# power(a, b) - error if result is too large or not a real number

# UNARY OPERATIONS
# square(a)
# cube(a)
# sqrt(a) - error if a is negative
# reciprocal(a) - error if a is 0
# negate(a)
# percent(a)
# factorial(a) - error if a is negative or not a whole number

# TRIG AND LOG
# sin(a)
# cos(a)
# tan(a) - error at 90, 270, ... degrees, or if the result is astronomically large
# log10(a) - error if a is 0 or negative
# ln(a) - error if a is 0 or negative
# STATE
# set_angle_mode(mode) - "degrees" or "radians"
# get_angle_mode()
# CONSTANTS
# pi and e - plain values, not methods

import math

pi = math.pi
e = math.e


class CalculatorError(Exception):
    """Raised when a calculation cannot be performed."""


class Calculator:
    def __init__(self):
        self._angle_mode = "degrees"

    # ---------- binary operations ----------

    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b

    def multiply(self, a, b):
        return a * b

    def divide(self, a, b):
        if b == 0:
            raise CalculatorError("Cannot divide by zero")
        return a / b

    def modulus(self, a, b):
        if b == 0:
            raise CalculatorError("Cannot divide by zero")
        return a % b

    def modulus(self, a, b):
        if b == 0:
            raise CalculatorError("Cannot divide by zero")
        return a % b

    def power(self, a, b):
        try:
            result = a ** b
        except ZeroDivisionError:
            raise CalculatorError("Cannot raise zero to a negative power")
        except OverflowError:
            raise CalculatorError("Result is too large")
        if isinstance(result, complex):
            raise CalculatorError("Result is not a real number")
        return result

    def sin(self, a):
        return self._clean(math.sin(self._to_radians(a)))

    def cos(self, a):
        return self._clean(math.cos(self._to_radians(a)))

    def tan(self, a):
        angle = self._to_radians(a)
        if abs(math.cos(angle)) < 1e-12:
            raise CalculatorError("Tangent is undefined at this angle")
        return self._clean(math.tan(angle))

    # ---------- unary operations ----------

    def square(self, a):
        return a ** 2

    def cube(self, a):
        return a ** 3

    def negate(self, a):
        return -a

    def percent(self, a):
        return a / 100

    def sqrt(self, a):
        if a < 0:
            raise CalculatorError(
                "Cannot take the square root of a negative number")
        return math.sqrt(a)

    def reciprocal(self, a):
        if a == 0:
            raise CalculatorError("Cannot divide by zero")
        return 1 / a

    def factorial(self, a):
        if a < 0 or a != int(a):
            raise CalculatorError(
                "Factorial needs a non-negative whole number")
        if a > 170:
            raise CalculatorError("Result is too large")
        return math.factorial(int(a))

    # ---------- angle mode ----------

    def set_angle_mode(self, mode):
        if mode not in ("degrees", "radians"):
            raise CalculatorError("Angle mode must be degrees or radians")
        self._angle_mode = mode

    def get_angle_mode(self):
        return self._angle_mode

    def _to_radians(self, a):
        return math.radians(a) if self._angle_mode == "degrees" else a

    # ---------- trig and log ----------

    def sin(self, a):
        return self._clean(math.sin(self._to_radians(a)))

    def cos(self, a):
        return self._clean(math.cos(self._to_radians(a)))

    def tan(self, a):
        angle = self._to_radians(a)
        if abs(math.cos(angle)) < 1e-12:
            raise CalculatorError("Tangent is undefined at this angle")
        return self._clean(math.tan(angle))

    def log10(self, a):
        if a <= 0:
            raise CalculatorError(
                "Logarithm is only defined for positive numbers")
        return self._clean(math.log10(a))

    def ln(self, a):
        if a <= 0:
            raise CalculatorError(
                "Logarithm is only defined for positive numbers")
        return self._clean(math.log(a))

    def factorial(self, a):
        if a < 0 or a != int(a):
            raise CalculatorError(
                "Factorial needs a non-negative whole number")
        if a > 170:
            raise CalculatorError("Result is too large")
        return math.factorial(int(a))


# ---------- constants ----------

    PI = math.pi
    E = math.e

    def __init__(self):
        self.angle_mode = "degrees"

    def set_angle_mode(self, mode):
        if mode not in ("degrees", "radians"):
            raise CalculatorError("Angle mode must be 'degrees' or 'radians'")
        self.angle_mode = mode

    def get_angle_mode(self):
        return self.angle_mode

    def _to_radians(self, a):
        if self.angle_mode == "degrees":
            return math.radians(a)
        return a

    def _clean(self, value):
        if abs(value) < 1e-12:
            return 0.0
        return value
