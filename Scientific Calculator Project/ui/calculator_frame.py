import tkinter as tk
from tkinter import ttk

BUTTONS = [
    ["sin(", "cos(", "tan(", "log(", "C"],
    ["(", ")", "^", "sqrt(", "⌫"],
    ["7", "8", "9", "/", "ln("],
    ["4", "5", "6", "*", "pi"],
    ["1", "2", "3", "-", "e"],
    ["0", ".", "ans", "+", "="],
]


class CalculatorFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.expression = tk.StringVar()

        entry = ttk.Entry(self, textvariable=self.expression,
                          font=("Arial", 24), justify="right")
        entry.grid(row=0, column=0, columnspan=5, sticky="ew", pady=(0, 10))
        entry.bind("<Return>", lambda e: self.calculate())
        entry.focus()

        self.result = ttk.Label(self, text="", font=("Arial", 16), anchor="e")
        self.result.grid(row=1, column=0, columnspan=5,
                         sticky="ew", pady=(0, 10))

        for r, row in enumerate(BUTTONS, start=2):
            for c, text in enumerate(row):
                ttk.Button(self, text=text,
                           command=lambda t=text: self.on_press(t)
                           ).grid(row=r, column=c, sticky="nsew", padx=2, pady=2)

        for c in range(5):
            self.columnconfigure(c, weight=1)
        for r in range(2, 2 + len(BUTTONS)):
            self.rowconfigure(r, weight=1)

    def on_press(self, text):
        if text == "C":
            self.expression.set("")
            self.result.config(text="")
        elif text == "⌫":
            self.expression.set(self.expression.get()[:-1])
        elif text == "=":
            self.calculate()
        else:
            self.expression.set(self.expression.get() + text)

    def calculate(self):
        expr = self.expression.get()
        try:
            # TODO: replace with a call to engine
            self.result.config(text=f"= {expr}")
        except Exception as error:
            self.result.config(text=f"Error: {error}")
