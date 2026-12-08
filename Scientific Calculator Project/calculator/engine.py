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


class CalculatorError(Exception):
    """Raised when a calculation cannot be performed."""


class Calculator:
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


pi = math.pi
e = math.e
