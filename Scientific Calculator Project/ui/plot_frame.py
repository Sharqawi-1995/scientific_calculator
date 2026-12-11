from tkinter import ttk

from matplotlib.backends.backend_tkagg import (FigureCanvasTkAgg,
                                               NavigationToolbar2Tk)
from matplotlib.figure import Figure

from calculator.engine import Calculator, CalculatorError
from calculator.plotting import FunctionPlotter

DEFAULT_LIMITS = (-10, 10)
COLORS = ["#1f77b4", "#d62728", "#2ca02c", "#ff7f0e", "#9467bd",
          "#8c564b", "#e377c2", "#17becf"]
MAX_FUNCTIONS = len(COLORS)


class PlotFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.calc = Calculator()
        # sin(x) looks right in radians
        self.calc.set_angle_mode("radians")
        self.plotter = FunctionPlotter(self.calc)
        self.plotter.POINTS = 1500
        # [{"text": ..., "color": ...}]
        self.functions = []
        self.lines = []                          # the matching graph lines
        self.redraw_job = None

        # ---- top bar: entry + buttons ----
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text="y =", font=("Arial", 18)).pack(side="left",
                                                            padx=(0, 6))
        self.entry = ttk.Entry(top, font=("Arial", 18))
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda event: self.add_function())
        self.entry.focus()

        ttk.Button(top, text="Add", style="Success.TButton",
                   command=self.add_function).pack(side="left", padx=(6, 0))
        ttk.Button(top, text="Clear", style="Danger.TButton",
                   command=self.clear).pack(side="left", padx=(6, 0))
        ttk.Button(top, text="Reset View", style="Secondary.TButton",
                   command=self.reset_view).pack(side="left", padx=(6, 0))
        self.mode_button = ttk.Button(top, text="Rad", style="Primary.TButton",
                                      command=self.toggle_angle_mode)
        self.mode_button.pack(side="left", padx=(6, 0))

        # ---- message line (errors) ----
        self.message = ttk.Label(self, text="", font=("Arial", 12))
        self.message.pack(fill="x", pady=(6, 0))

        # ---- list of functions, each with a remove button ----
        self.chips = ttk.Frame(self)
        self.chips.pack(fill="x", pady=(4, 0))

        # ---- the graph ----
        self.figure = Figure(layout="constrained")
        self.ax = self.figure.add_subplot(111)
        self.setup_axes()

        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        toolbar_frame = ttk.Frame(self)
        toolbar_frame.pack(side="bottom", fill="x")
        self.toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Recompute the curves whenever the visible x range changes
        self.ax.callbacks.connect("xlim_changed", self.schedule_redraw)

    # ---------- graph setup ----------

    def setup_axes(self):
        self.ax.set_xlim(*DEFAULT_LIMITS)
        self.ax.set_ylim(*DEFAULT_LIMITS)
        self.ax.set_autoscale_on(False)          # keep the view we set
        self.ax.grid(True, alpha=0.35)
        self.ax.axhline(0, color="black", linewidth=1)   # the x axis
        self.ax.axvline(0, color="black", linewidth=1)   # the y axis
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("y")

    def schedule_redraw(self, *_):
        """Wait until zooming or panning pauses, then redraw once."""
        if self.redraw_job is not None:
            self.after_cancel(self.redraw_job)
        self.redraw_job = self.after(80, self.redraw)

    def redraw(self):
        """Recompute every function for the current view and draw it."""
        self.redraw_job = None
        for line in self.lines:
            line.remove()
        self.lines = []

        xmin, xmax = self.ax.get_xlim()
        width = xmax - xmin
        for item in self.functions:
            # compute a bit beyond the view so small pans stay filled in
            x, y = self.plotter.compute(
                item["text"], xmin - width, xmax + width)
            line, = self.ax.plot(x, y, color=item["color"])
            self.lines.append(line)
        self.canvas.draw_idle()

    # ---------- the function list ----------

    def refresh_chips(self):
        for child in self.chips.winfo_children():
            child.destroy()
        for item in self.functions:
            chip = ttk.Frame(self.chips)
            chip.pack(side="left", padx=(0, 14))
            ttk.Label(chip, text=f"y = {item['text']}", foreground=item["color"],
                      font=("Arial", 12, "bold")).pack(side="left")
            close = ttk.Label(chip, text="✕", cursor="hand2",
                              font=("Arial", 12))
            close.pack(side="left", padx=(4, 0))
            close.bind("<Button-1>",
                       lambda event, it=item: self.remove_function(it))

    def remove_function(self, item):
        self.functions.remove(item)
        self.refresh_chips()
        self.redraw()

    # ---------- actions ----------

    def add_function(self):
        text = self.entry.get().strip()
        if len(self.functions) >= MAX_FUNCTIONS:
            self.message.config(
                text=f"Error: at most {MAX_FUNCTIONS} functions at once")
            return
        if any(item["text"] == text for item in self.functions):
            self.message.config(text="Error: that function is already plotted")
            return
        try:
            self.plotter.validate(text)
        except CalculatorError as error:
            self.message.config(text=f"Error: {error}")
            return

        used = {item["color"] for item in self.functions}
        color = next(c for c in COLORS if c not in used)
        self.functions.append({"text": text, "color": color})
        self.entry.delete(0, "end")
        self.message.config(text="")
        self.refresh_chips()
        self.redraw()

    def clear(self):
        self.functions = []
        self.message.config(text="")
        self.refresh_chips()
        self.redraw()

    def reset_view(self):
        self.ax.set_xlim(*DEFAULT_LIMITS)
        self.ax.set_ylim(*DEFAULT_LIMITS)
        self.toolbar.update()
        self.canvas.draw_idle()

    def toggle_angle_mode(self):
        if self.calc.get_angle_mode() == "radians":
            self.calc.set_angle_mode("degrees")
            self.mode_button.config(text="Deg")
        else:
            self.calc.set_angle_mode("radians")
            self.mode_button.config(text="Rad")
        self.redraw()
