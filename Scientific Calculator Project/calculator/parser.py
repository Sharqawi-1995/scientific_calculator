import re

from calculator.engine import Calculator, CalculatorError, pi, e

TOKEN_RE = re.compile(r"\s*(?:(\d+\.?\d*|\.\d+)|([A-Za-z]+)|(.))")

FUNCTIONS = {
    "sin": "sin",
    "cos": "cos",
    "tan": "tan",
    "log": "log10",
    "ln": "ln",
    "sqrt": "sqrt",
}
CONSTANTS = {"pi": pi, "e": e}
KNOWN_WORDS = sorted(list(FUNCTIONS) + list(CONSTANTS) + ["mod", "x"],
                     key=len, reverse=True)


def split_word(word):
    """Split glued letters into known words: 'pimod' -> ['pi', 'mod']."""
    if not word:
        return []
    for name in KNOWN_WORDS:
        if word.startswith(name):
            rest = split_word(word[len(name):])
            if rest is not None:
                return [name] + rest
    return None


def tokenize(text):
    tokens = []
    pos = 0
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN_RE.match(text, pos)
        if not m:
            raise CalculatorError("Unexpected character")
        number, word, symbol = m.groups()
        if number is not None:
            tokens.append(("num", float(number)))
        elif word is not None:
            parts = split_word(word.lower())
            if parts is None:
                raise CalculatorError(f"Unknown word: {word}")
            for part in parts:
                if part in FUNCTIONS:
                    tokens.append(("func", part))
                elif part in CONSTANTS:
                    tokens.append(("const", part))
                elif part == "mod":
                    tokens.append(("op", "mod"))
                else:
                    tokens.append(("var", "x"))
        else:
            if symbol not in "+-*/^%()!":
                raise CalculatorError(f"Unexpected character: {symbol}")
            tokens.append(("op", symbol))
        pos = m.end()
    return tokens


class Parser:
    def __init__(self, calc, x=None):
        self.calc = calc
        self.x = x
        self.tokens = []
        self.pos = 0

    # ---------- helpers ----------

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def next(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def accept(self, *ops):
        tok = self.peek()
        if tok and tok[0] == "op" and tok[1] in ops:
            self.pos += 1
            return tok[1]
        return None

    def starts_primary(self):
        tok = self.peek()
        return tok is not None and (tok[0] in ("const", "func", "var")
                                    or tok == ("op", "("))

    # ---------- grammar ----------
    # expression : term (("+" | "-") term)*
    # term       : unary (("*" | "/" | "mod") unary)*   (also implicit "*")
    # unary      : ("-" | "+") unary | power
    # power      : postfix ("^" unary)?
    # postfix    : primary ("%" | "!")*
    # primary    : number | constant | x | func "(" expression ")" | "(" expression ")"

    def parse(self, text):
        self.tokens = tokenize(text)
        self.pos = 0
        if not self.tokens:
            raise CalculatorError("Empty expression")
        value = self.expression()
        if self.peek() is not None:
            raise CalculatorError("Invalid expression")
        return value

    def expression(self):
        value = self.term()
        while True:
            op = self.accept("+", "-")
            if not op:
                return value
            right = self.term()
            value = (self.calc.add(value, right) if op == "+"
                     else self.calc.subtract(value, right))

    def term(self):
        value = self.unary()
        while True:
            op = self.accept("*", "/", "mod")
            if not op:
                if self.starts_primary():
                    # implicit multiplication: 2x, 3(4+1), 2pi
                    op = "*"
                else:
                    return value
            right = self.unary()
            if op == "*":
                value = self.calc.multiply(value, right)
            elif op == "/":
                value = self.calc.divide(value, right)
            else:
                value = self.calc.modulus(value, right)

    def unary(self):
        if self.accept("-"):
            return self.calc.negate(self.unary())
        if self.accept("+"):
            return self.unary()
        return self.power()

    def power(self):
        base = self.postfix()
        if self.accept("^"):
            exponent = self.unary()          # right-associative, allows 2^-3
            return self.calc.power(base, exponent)
        return base

    def postfix(self):
        value = self.primary()
        while True:
            op = self.accept("%", "!")
            if op == "%":
                value = self.calc.percent(value)
            elif op == "!":
                value = self.calc.factorial(value)
            else:
                return value

    def primary(self):
        tok = self.next()
        if tok is None:
            raise CalculatorError("Incomplete expression")
        kind, value = tok

        if kind == "num":
            return value
        if kind == "const":
            return CONSTANTS[value]
        if kind == "var":
            if self.x is None:
                raise CalculatorError("x can only be used in the Plot tab")
            return self.x
        if kind == "func":
            if not self.accept("("):
                raise CalculatorError(f"{value} needs parentheses")
            inner = self.expression()
            self.accept(")")                 # auto-close a missing ")"
            return getattr(self.calc, FUNCTIONS[value])(inner)
        if kind == "op" and value == "(":
            inner = self.expression()
            self.accept(")")                 # auto-close a missing ")"
            return inner
        raise CalculatorError("Invalid expression")


def format_number(value):
    """Turn a float into a clean string for display."""
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise CalculatorError("Result is too large")
        value = round(value, 10)             # hides sin(180) = 1.2e-16 noise
        if value == int(value) and abs(value) < 1e15:
            return str(int(value))
        if abs(value) >= 1e15 or (value != 0 and abs(value) < 1e-9):
            return f"{value:.10g}"
        return f"{value:.10f}".rstrip("0").rstrip(".")
    return str(value)


def evaluate(text, calc=None):
    """Evaluate an expression string and return the result as a string."""
    calc = calc or Calculator()
    return format_number(Parser(calc).parse(text))


def evaluate_number(text, calc=None, x=None):
    """Return the raw number (used by the plotter)."""
    calc = calc or Calculator()
    return Parser(calc, x).parse(text)
