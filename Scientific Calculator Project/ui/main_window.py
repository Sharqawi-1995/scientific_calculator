import tkinter as tk
from tkinter import ttk
from ui.calculator_frame import CalculatorFrame
from ui.plot_frame import PlotFrame

LIGHT = {
    "bg": "#f0f0f0", "fg": "#202020", "tab": "#e1e1e1",
    "Primary": "#2c3e50", "Secondary": "#95a5a6", "Success": "#18bc9c",
    "Info": "#3498db", "Warning": "#f39c12", "Danger": "#e74c3c",
}
DARK = {
    "bg": "#222222", "fg": "#f0f0f0", "tab": "#303030",
    "Primary": "#375a7f", "Secondary": "#444444", "Success": "#00bc8c",
    "Info": "#3498db", "Warning": "#f39c12", "Danger": "#e74c3c",
}
BUTTON_KINDS = ["Primary", "Secondary", "Success", "Info", "Warning", "Danger"]


def darker(color, amount=25):
    """Return the color slightly darker, for hover/pressed states."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02x}{:02x}{:02x}".format(max(r - amount, 0),
                                        max(g - amount, 0),
                                        max(b - amount, 0))


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Scientific Calculator")
        self.geometry("1000x500")
        self.minsize(700, 450)

        self.style = ttk.Style(self)
        # built-in theme that accepts custom colors
        self.style.theme_use("clam")
        self.is_dark = False

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        notebook.add(CalculatorFrame(notebook), text="Calculator")
        notebook.add(PlotFrame(notebook), text="Plot")

        # Theme toggle, in the top right corner at the same level as the tabs
        self.theme_icon = ttk.Label(notebook, text="☾",
                                    font=("Segoe UI Symbol", 18),
                                    cursor="hand2")
        self.theme_icon.place(relx=1.0, x=-10, y=0, anchor="ne")
        self.theme_icon.bind("<Button-1>", lambda event: self.toggle_theme())

        self.apply_theme()

    def apply_theme(self):
        colors = DARK if self.is_dark else LIGHT
        self.configure(bg=colors["bg"])
        self.style.configure(
            ".", background=colors["bg"], foreground=colors["fg"])
        self.style.configure("TFrame", background=colors["bg"])
        self.style.configure(
            "TLabel", background=colors["bg"], foreground=colors["fg"])
        self.style.configure(
            "TEntry", fieldbackground=colors["bg"], foreground=colors["fg"])
        self.style.configure("TNotebook", background=colors["bg"])
        self.style.configure("TNotebook.Tab", background=colors["tab"],
                             foreground=colors["fg"])
        self.style.configure("TButton", font=("Arial", 18), foreground="white",
                             borderwidth=0, focusthickness=0)

        # One style per button color: Primary.TButton, Danger.TButton, ...
        for kind in BUTTON_KINDS:
            base = colors[kind]
            name = f"{kind}.TButton"
            self.style.configure(name, background=base, foreground="white")
            self.style.map(name,
                           background=[("pressed", darker(base, 40)),
                                       ("active", darker(base, 20))])

        self.theme_icon.config(text="☀" if self.is_dark else "☾")

        # One style per button color: Primary.TButton, Danger.TButton, ...
        for kind in BUTTON_KINDS:
            base = colors[kind]
            name = f"{kind}.TButton"
            self.style.configure(name, background=base, foreground="white")
            self.style.map(name,
                           background=[("pressed", darker(base, 40)),
                                       ("active", darker(base, 20))])

        self.theme_icon.config(text="☀" if self.is_dark else "☾")

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.apply_theme()
