import numpy as np

from calculator.engine import Calculator, CalculatorError
from calculator.parser import evaluate_number

# Errors that just mean "this point has no value"
POINT_ERRORS = (CalculatorError, OverflowError, ValueError, ZeroDivisionError)


class FunctionPlotter:
    """Turns a function string like 'sin(x)' into x and y arrays."""

    POINTS = 1000

    def __init__(self, calc=None):
        self.calc = calc or Calculator()

    def validate(self, text):
        """Raise CalculatorError if the function can never produce a value."""
        if not text.strip():
            raise CalculatorError("Enter a function of x")
        first_error = None
        samples = np.concatenate([np.linspace(-20, 20, 801),
                                  np.linspace(-1000, 1000, 401)])
        for value in samples:
            try:
                evaluate_number(text, self.calc, float(value))
                return                         # one good point is enough
            except POINT_ERRORS as error:
                if first_error is None:
                    first_error = error
        raise CalculatorError(str(first_error) or "Invalid function")

    def compute(self, text, xmin, xmax):
        """Return (x, y) arrays; points with no value are nan."""
        x = np.linspace(xmin, xmax, self.POINTS)
        y = np.full(x.shape, np.nan)
        for i, value in enumerate(x):
            try:
                y[i] = evaluate_number(text, self.calc, float(value))
            except POINT_ERRORS:
                pass                           # leave nan: a gap in the line
        return x, self.break_jumps(y)

    @staticmethod
    def break_jumps(y):
        """Put a gap where the curve jumps across an asymptote (tan, 1/x)."""
        y = y.copy()
        jump = np.abs(np.diff(y))
        if not np.isfinite(jump).any():
            return y
        typical = np.nanmedian(jump)
        sign_flip = np.signbit(y[:-1]) != np.signbit(y[1:])
        breaks = np.where(sign_flip & (jump > 20 * typical + 1e-9))[0]
        y[breaks] = np.nan
        return y
