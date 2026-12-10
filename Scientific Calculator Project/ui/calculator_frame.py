import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from calculator.engine import Calculator, CalculatorError
from calculator.parser import evaluate

# First row: all eight buttons share the full width equally
TOP_ROW = ["sin(", "cos(", "tan(", "log(", "sqrt(", "ln(", "C", "AC"]

# Second row: angle mode toggle and shortcut buttons
EXTRA_ROW = ["Deg", "x²", "x³", "1/x", "n!"]
INSERT_TEXT = {"x²": "^2", "x³": "^3", "1/x": "1/(", "n!": "!"}

# "Ans" is the Answer button. A tuple means "two half-width buttons in one cell"
BUTTONS = [
    ["(", ")", "^", "mod", "⌫"],
    ["7", "8", "9", "/", "Ans"],
    ["4", "5", "6", "*", "pi"],
    ["1", "2", "3", "-", "e"],
    [".", "0", "%", "+", ("=", "+/-")],
]

# Used only when there is no previous answer
BLOCKED_AT_START = {"+", "^", "%", "="}
ONE_BEFORE = {"/", "*"}
OPERATORS = {"+", "-", "*", "/", "^", "%"}
SEPARATOR = re.compile(r"[+\-*/^%(),]|mod")
ALLOWED_CHARS = set("0123456789.+-*/^%()")
OPERATOR_KEYS = {
    "slash": "/", "KP_Divide": "/",
    "asterisk": "*", "KP_Multiply": "*",
    "plus": "+", "KP_Add": "+",
    "minus": "-", "KP_Subtract": "-",
    "asciicircum": "^",
    "percent": "%",
}


def style_for(text):
    if text == "=":
        return "Success.TButton"
    if text in ("C", "AC"):
        return "Danger.TButton"
    if text == "⌫":
        return "Warning.TButton"
    if text in OPERATORS or text in ("(", ")", "+/-", "mod"):
        return "Info.TButton"
    if text.isdigit() or text == ".":
        return "Secondary.TButton"
    return "Primary.TButton"          # sin(, cos(, pi, e, sqrt(, Deg, ...


def number_has_dot(text, pos):
    """True if the number around position `pos` already contains a dot."""
    left = SEPARATOR.split(text[:pos])[-1]
    right = SEPARATOR.split(text[pos:])[0]
    return "." in left or "." in right


def starts_number(text):
    """True if a new number would start right after `text`."""
    return not text or text[-1] in "+-*/^%(" or text.endswith("mod")


def ends_with_value(text):
    """True if `text` ends with something that has a value (5, ), pi, e, ...)."""
    return bool(text) and (text[-1].isdigit() or text[-1] in ").%!"
                           or text.endswith(("pi", "e")))


def add_operator(current, op):
    """Return the new text after pressing operator `op`, or None to ignore it."""
    if current.endswith("mod"):
        # "5mod" + "-" -> "5mod-" (negative number), otherwise replace mod
        return current + op if op == "-" else current[:-3] + op

    if current[-1] == "(":
        return current + op if op == "-" else None

    trail = ""
    for ch in reversed(current):
        if ch in OPERATORS:
            trail = ch + trail
        else:
            break

    if not trail:
        return current + op                    # normal case: "5" -> "5+"
    if op == "-" and trail in ("*", "/", "^"):
        return current + op                    # allow negatives: "5*" -> "5*-"
    return current[:-len(trail)] + op          # replace: "5+" -> "5*"


def add_mod(current):
    """Return the new text after pressing mod, or None to ignore it."""
    if current.endswith("mod"):
        return None
    stripped = current.rstrip("+-*/^")         # "5+" -> "5"
    if ends_with_value(stripped):
        return stripped + "mod"
    return None


class CalculatorFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.calc = Calculator()          # one calculator, so Deg/Rad is remembered
        self.expression = tk.StringVar()
        self.last_answer = ""             # empty means "no answer yet"
        self.full_result = ""

        vcmd = (self.register(self.validate_input), "%P")
        self.entry = ttk.Entry(self, textvariable=self.expression,
                               font=("Arial", 24), justify="right",
                               validate="key", validatecommand=vcmd)
        self.entry.grid(row=0, column=0, columnspan=5,
                        sticky="ew", pady=(0, 10))
        self.entry.bind("<Return>", lambda event: self.calculate())
        self.entry.bind("<KeyPress-period>", self.on_period_key)
        for key in OPERATOR_KEYS:
            self.entry.bind("<KeyPress>", self.on_key)
            self.entry.bind("<<Paste>>", self.on_paste)
            self.entry.bind(f"<KeyPress-{key}>", self.on_operator_key)
        self.entry.focus()

        # Limit the entry to the width it can show
        self.entry_font = tkfont.Font(font=("Arial", 24))
        self.last_valid = ""
        self.expression.trace_add("write", self.limit_length)

        # width=1 stops a long answer from stretching the layout
        self.result = ttk.Label(self, text="", font=("Arial", 18), width=1,
                                anchor="e")
        self.result.grid(row=1, column=0, columnspan=5,
                         sticky="ew", pady=(0, 10))
        self.result.bind("<Configure>", lambda event: self.fit_result())

        # First row: functions + C/AC, all the same width
        top = ttk.Frame(self)
        top.grid(row=2, column=0, columnspan=5, sticky="nsew", padx=2, pady=2)
        top.rowconfigure(0, weight=1)
        for i, text in enumerate(TOP_ROW):
            top.columnconfigure(i, weight=1, uniform="top")
            self.make_button(top, text).grid(
                row=0, column=i, sticky="nsew", padx=1)

        # Second row: Deg/Rad, square, cube, reciprocal, factorial
        extra = ttk.Frame(self)
        extra.grid(row=3, column=0, columnspan=5,
                   sticky="nsew", padx=2, pady=2)
        extra.rowconfigure(0, weight=1)
        for i, text in enumerate(EXTRA_ROW):
            extra.columnconfigure(i, weight=1, uniform="extra")
            self.make_button(extra, text).grid(
                row=0, column=i, sticky="nsew", padx=1)

        # The rest of the grid
        for r, row in enumerate(BUTTONS, start=4):
            for c, cell in enumerate(row):
                if isinstance(cell, tuple):           # two half-width buttons
                    holder = ttk.Frame(self)
                    holder.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)
                    holder.rowconfigure(0, weight=1)
                    for i, text in enumerate(cell):
                        holder.columnconfigure(i, weight=1, uniform="half")
                        self.make_button(holder, text).grid(
                            row=0, column=i, sticky="nsew", padx=1)
                else:
                    self.make_button(self, cell).grid(
                        row=r, column=c, sticky="nsew", padx=2, pady=2)

        # Let the columns and rows stretch with the window
        for c in range(5):
            self.columnconfigure(c, weight=1, uniform="cols")
        for r in range(2, 4 + len(BUTTONS)):
            self.rowconfigure(r, weight=1)

    def make_button(self, parent, text):
        """Create one button; "Ans" and "Deg" are special."""
        if text == "Ans":
            self.ans_button = ttk.Button(parent, text="Answer",
                                         style="Secondary.TButton",
                                         command=self.insert_answer)
            self.ans_button.bind("<Configure>",
                                 lambda event: self.fit_ans_label())
            return self.ans_button
        if text == "Deg":
            self.mode_button = ttk.Button(parent, text="Deg",
                                          style="Primary.TButton",
                                          command=self.toggle_angle_mode)
            return self.mode_button
        return ttk.Button(parent, text=text, style=style_for(text),
                          command=lambda t=text: self.on_press(t))

    # ---------- angle mode ----------

    def toggle_angle_mode(self):
        """Switch between degrees and radians."""
        if self.calc.get_angle_mode() == "degrees":
            self.calc.set_angle_mode("radians")
            self.mode_button.config(text="Rad")
        else:
            self.calc.set_angle_mode("degrees")
            self.mode_button.config(text="Deg")
        self.entry.focus()

    # ---------- width limits ----------

    def fits(self, text):
        """True if the text fits inside the entry's visible width."""
        available = self.entry.winfo_width() - 20
        if available <= 20:
            return True                       # window not drawn yet
        return self.entry_font.measure(text) <= available

    def limit_length(self, *_):
        """Undo any change that is too wide or starts with a blocked character."""
        text = self.expression.get()
        starts_badly = bool(text) and text[0] in BLOCKED_AT_START
        if self.fits(text) and not starts_badly:
            self.last_valid = text
        else:
            self.expression.set(self.last_valid)
        self.entry.config(validate="key")      # in case Tk switched it off

    def show_result(self, text):
        self.full_result = text
        self.fit_result()

    def fit_result(self):
        """Show as much of the result as fits, ending with … if it is cut."""
        text = self.full_result
        font = tkfont.Font(font=("Arial", 18))
        available = self.result.winfo_width() - 10
        if available > 20 and font.measure(text) > available:
            while text and font.measure(text + "…") > available:
                text = text[:-1]
            text += "…"
        self.result.config(text=text)

    def fit_ans_label(self):
        """Use the short label "Ans" when the button is too narrow."""
        font = tkfont.Font(font=("Arial", 18))
        needed = font.measure("Answer") + 30
        short = self.ans_button.winfo_width() < needed
        wanted = "Ans" if short else "Answer"
        if self.ans_button.cget("text") != wanted:
            self.ans_button.config(text=wanted)

    # ---------- answer helpers ----------

    def with_answer(self, operator):
        """Return the last answer followed by the operator."""
        ans = self.last_answer
        if ans.startswith("-"):
            ans = f"({ans})"              # so -5^2 isn't misread
        return ans + operator

    def insert_answer(self):
        """Insert the last answer at the end of the entry."""
        if not self.last_answer:
            return                        # no answer yet
        ans = self.last_answer
        if ans.startswith("-"):
            ans = f"({ans})"
        self.entry.insert("end", ans)
        self.entry.icursor("end")
        self.entry.focus()

    def toggle_sign(self):
        """Flip the sign of the number at the end of the expression."""
        current = self.expression.get()
        m = re.search(r"(\d+\.?\d*|\.\d+)$", current)
        if not m:
            if not current:
                self.expression.set("-")  # start a negative number
            return
        before, number = current[:m.start()], m.group()
        if before.endswith("-") and (len(before) == 1 or before[-2] in "+-*/^%("):
            new = before[:-1] + number        # "-5" -> "5", "2*-3" -> "2*3"
        elif before.endswith("+"):
            new = before[:-1] + "-" + number  # "5+3" -> "5-3"
        elif before.endswith("-"):
            new = before[:-1] + "+" + number  # "5-3" -> "5+3"
        else:
            new = before + "-" + number       # "5" -> "-5", "2^3" -> "2^-3"
        self.expression.set(new)

    def insert_shortcut(self, key):
        """Handle the x², x³, 1/x and n! buttons."""
        current = self.expression.get()
        piece = INSERT_TEXT[key]

        if key == "1/x":
            if starts_number(current):            # "" , "5+", "(" ...
                self.expression.set(current + piece)
        elif not current:
            if self.last_answer:                  # "^2" -> "60^2"
                self.expression.set(self.with_answer(piece))
        elif ends_with_value(current):
            self.expression.set(current + piece)
        self.entry.icursor("end")
        self.entry.focus()

    # ---------- input handling ----------

    def on_press(self, text):
        if text in INSERT_TEXT:
            self.insert_shortcut(text)
            return

        current = self.expression.get()
        has_ans = bool(self.last_answer)

        if not current and text in BLOCKED_AT_START:
            # operators are allowed when there is an answer to put before them
            if not (text in OPERATORS and has_ans):
                return

        if text == "C":
            self.expression.set("")
            self.show_result("")
        elif text == "AC":
            self.expression.set("")
            self.show_result("")
            self.last_answer = ""             # forget the answer too
        elif text == "+/-":
            self.toggle_sign()
        elif text == "⌫":
            self.expression.set(current[:-1])
        elif text == "=":
            self.calculate()
        elif text == "mod":
            if not current:
                if has_ans:
                    self.expression.set(self.with_answer("mod"))
            else:
                new = add_mod(current)
                if new is not None:
                    self.expression.set(new)
        elif text in OPERATORS and current:
            new = add_operator(current, text)  # replaces a previous operator
            if new is not None:
                self.expression.set(new)
        else:
            if not current and text in OPERATORS and has_ans:
                text = self.with_answer(text)     # "+" -> "60+"
            elif not current and text in ONE_BEFORE:
                text = "1" + text                 # "/" -> "1/"
            elif text == ".":
                if number_has_dot(current, len(current)):
                    return                        # ignore the extra dot
                if starts_number(current):
                    text = "0."
            self.expression.set(current + text)
        self.entry.icursor("end")

    def validate_input(self, new_text):
        # Reject the edit if the field would start with a blocked character
        return not (new_text and new_text[0] in BLOCKED_AT_START)

    def on_operator_key(self, event):
        current = self.expression.get()
        char = OPERATOR_KEYS[event.keysym]

        if current:
            # only handle typing at the end of the text; otherwise type normally
            if self.entry.index("insert") != len(current):
                return
            new = add_operator(current, char)
            if new is not None:
                self.expression.set(new)
                self.entry.icursor("end")
            return "break"

        if self.last_answer:
            self.entry.insert(0, self.with_answer(char))
        elif char in ONE_BEFORE:
            self.entry.insert(0, "1" + char)
        else:
            return                        # normal typing (validator decides)
        self.entry.icursor("end")
        return "break"                    # stop the key from also being typed

    def on_period_key(self, event):
        current = self.expression.get()
        pos = self.entry.index("insert")

        if number_has_dot(current, pos):
            return "break"                # block the extra dot

        if starts_number(current[:pos]):
            self.entry.insert(pos, "0.")
            return "break"

    def on_key(self, event):
        """Block typed characters that are not digits, operators or brackets."""
        if event.char and event.char.isprintable() and event.char not in ALLOWED_CHARS:
            return "break"

    def on_paste(self, event):
        """Paste only the allowed characters, so letters can't sneak in."""
        try:
            text = self.clipboard_get()
        except tk.TclError:
            return "break"
        cleaned = "".join(ch for ch in text if ch in ALLOWED_CHARS)
        if self.entry.selection_present():
            self.entry.delete("sel.first", "sel.last")
        if cleaned:
            self.entry.insert("insert", cleaned)
        return "break"

    def calculate(self):
        expr = self.expression.get()
        if not expr:
            return
        try:
            value = evaluate(expr, self.calc)     # uses the Deg/Rad setting
            self.show_result(value)
            self.last_answer = value
            self.expression.set("")       # clear the entry after answering
        except CalculatorError as error:
            self.show_result(f"Error: {error}")
        except (OverflowError, ValueError, ZeroDivisionError):
            self.show_result("Error: Invalid calculation")
