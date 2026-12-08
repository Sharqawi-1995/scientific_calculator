from tkinter import ttk


class PlotFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        ttk.Label(self, text="Plot area coming soon").pack()
