import ttkbootstrap as ttk
from ui.calculator_frame import CalculatorFrame
from ui.plot_frame import PlotFrame

LIGHT_THEME = "flatly"
DARK_THEME = "darkly"


class MainWindow(ttk.Window):
    def __init__(self):
        super().__init__(themename=LIGHT_THEME)
        self.apply_fonts()
        self.title("Scientific Calculator")
        self.geometry("1000x500")
        self.minsize(700, 450)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        notebook.add(CalculatorFrame(notebook), text="Calculator")
        notebook.add(PlotFrame(notebook), text="Plot")

        # Theme toggle, in the top right corner at the same level as the tabs
        self.theme_icon = ttk.Label(notebook, text="☾",
                                    font=("Segoe UI Symbol", 18),
                                    cursor="hand2")
        self.theme_icon.place(relx=1.0, x=-10, y=0, anchor="ne")
        self.theme_icon.bind("<Button-1>", lambda e: self.toggle_theme())

    def apply_fonts(self):
        self.style.configure("TButton", font=("Arial", 18))

    def toggle_theme(self):
        if self.style.theme.name == LIGHT_THEME:
            self.style.theme_use(DARK_THEME)
            # click to go back to light
            self.theme_icon.config(text="☀")
        else:
            self.style.theme_use(LIGHT_THEME)
            self.theme_icon.config(text="☾")   # click to go dark
        self.apply_fonts()                     # a theme change resets the button font
