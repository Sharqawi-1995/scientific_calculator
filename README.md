# Scientific Calculator with Function Plotting
A desktop scientific calculator built with Python 3 and Tkinter. It supports
basic and scientific calculations and plots mathematical functions of x.

## Features

**Calculator**
- Add, subtract, multiply, divide, percentage, modulus, decimals, +/- sign
- Square, cube, square root, power, reciprocal, factorial
- sin, cos, tan, log, ln, and the constants pi and e
- Degree and radian modes (Deg/Rad button, default: degrees)
- C (clear), AC (clear and forget the last answer), delete, Answer button
- Keyboard input and clear error messages
- Light and dark theme toggle

**Function plotting**
- Enter functions of x, for example `sin(x)`, `x^2`, `log(x)`, `sqrt(x)`
- Several functions on the same graph, each with its own color and a remove button
- Axes, grid lines and numeric scales
- Zoom and pan (graph toolbar), Reset View and Clear
- Invalid functions are rejected with an error message
- Radians by default, with its own Deg/Rad button

**Safety**
- Expressions are evaluated by a custom parser that only accepts numbers,
  operators, x, pi, e and a fixed list of functions. `eval()` is never used.

## Requirements
- Python 3.10 or newer, with Tkinter
- numpy and matplotlib (listed in `requirements.txt`)

## Installation

1. Install Python 3 from https://www.python.org/downloads/
   - Windows: tick "Add python.exe to PATH" in the installer.
   - macOS: use the python.org installer (it includes Tkinter).
   - Linux (Debian/Ubuntu): `sudo apt install python3 python3-venv python3-tk`
2. Open a terminal in the project folder and create a virtual environment:
   python -m venv .venv

3. Activate it:
   - Windows (PowerShell): `.\.venv\Scripts\Activate.ps1`
   - macOS / Linux: `source .venv/bin/activate`

4. Install the dependencies:
   python -m pip install -r requirements.txt

On macOS and Linux, use `python3` instead of `python` if `python` is not found.

## Running
python app.py

## Running the tests
python -m unittest discover -s tests -v

## Usage

- **Calculator tab:** type with the keyboard (digits, operators and brackets)
  or use the buttons. Press `=` or Enter to calculate. The function buttons
  (sin, cos, ...) add an opening bracket.

- **Plot tab:** type a function of x (for example `sin(x)`) and press Add or
  Enter. Use `^` for powers and write products like `2x` or `x*sin(x)`.
  Use the toolbar to zoom and pan, Reset View to go back to the default view,
  and the x next to a function to remove it.

## Project structure
app.py                  entry point
calculator/
    engine.py           calculation logic (no GUI code)
    parser.py           safe expression parser
    plotting.py         turns a function into x/y arrays (NumPy)
ui/
    main_window.py      main window, tabs and theme
    calculator_frame.py calculator tab
    plot_frame.py       plot tab (Matplotlib in Tkinter)
tests/                  unit tests

## Screenshots
![Calculator](Scientific%20Calculator%20Project/screenshots/calculator.png)
![Graph](Scientific%20Calculator%20Project/screenshots/graph.png)