import tkinter as tk
from tkinter import ttk

from ui.calculator_frame import CalculatorFrame
from ui.plot_frame import PlotFrame


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Scientific Calculator")
        self.geometry("1000x500")
        self.minsize(700, 450)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        notebook.add(CalculatorFrame(notebook), text="Calculator")
        notebook.add(PlotFrame(notebook), text="Plot")
