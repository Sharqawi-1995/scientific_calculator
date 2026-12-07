import tkinter as tk

window = tk.Tk()
window.title("Scinetific Calculator")
window.geometry("900x500")
label = tk.Label(window, text="Calculator~v1",
                 font=("Arial", 24), fg="black", bg="sky blue",
                 padx=20, pady=10
                 )
label.pack()

window.mainloop()
