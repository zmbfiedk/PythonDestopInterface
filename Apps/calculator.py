import math
import tkinter as tk
from tkinter import ttk
from typing import Optional

from Core.window_manager import create_application_window
from theme import COLORS, FONT_SIZES, SPACING, font_spec, load_font_families


class CalculatorPanel:
    """Build the calculator controls and manage basic arithmetic input."""

    _OPERATORS = {
        "+": "+",
        "−": "-",
        "×": "*",
        "÷": "/",
    }

    def __init__(self, parent: ttk.Frame):
        self.display = tk.StringVar(parent, value="0")
        self.pending_value: Optional[float] = None
        self.pending_operator: Optional[str] = None
        self.replace_display = False
        self._build(parent)

    def _build(self, parent: ttk.Frame) -> None:
        families = load_font_families(parent)
        style = ttk.Style(parent)
        style.configure(
            "Calculator.TButton",
            font=font_spec(
                families, "text", FONT_SIZES["calculator_button"], "bold"
            ),
            padding=(SPACING["sm"], SPACING["xs"]),
        )
        style.configure(
            "CalculatorOperator.TButton",
            font=font_spec(
                families, "text", FONT_SIZES["calculator_button"], "bold"
            ),
            padding=(SPACING["sm"], SPACING["xs"]),
            foreground=COLORS["accent"],
        )
        style.configure(
            "CalculatorUtility.TButton",
            font=font_spec(
                families, "text", FONT_SIZES["calculator_utility"], "bold"
            ),
            padding=(SPACING["sm"], SPACING["xs"]),
            foreground=COLORS["forest"],
        )
        style.configure(
            "CalculatorEquals.TButton",
            font=font_spec(
                families, "text", FONT_SIZES["calculator_button"], "bold"
            ),
            padding=(SPACING["sm"], SPACING["xs"]),
            background=COLORS["forest"],
            foreground=COLORS["paper"],
        )
        style.map(
            "CalculatorEquals.TButton",
            background=[("active", COLORS["accent"]), ("pressed", COLORS["accent"])],
            foreground=[("active", COLORS["paper"]), ("pressed", COLORS["paper"])],
        )
        style.configure(
            "CalculatorDisplay.TEntry",
            font=font_spec(
                families, "text", FONT_SIZES["calculator_display"]
            ),
            padding=SPACING["sm"],
        )

        for column in range(4):
            parent.columnconfigure(column, weight=1, uniform="calculator")
        for row in range(6):
            parent.rowconfigure(row, weight=1, uniform="calculator")

        display = ttk.Entry(
            parent,
            textvariable=self.display,
            state="readonly",
            justify="right",
            style="CalculatorDisplay.TEntry",
        )
        display.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="nsew",
            pady=(0, SPACING["sm"]),
        )

        buttons = (
            ("C", 1, 0, 1, 1),
            ("DEL", 1, 1, 1, 1),
            ("÷", 1, 2, 1, 1),
            ("×", 1, 3, 1, 1),
            ("7", 2, 0, 1, 1),
            ("8", 2, 1, 1, 1),
            ("9", 2, 2, 1, 1),
            ("−", 2, 3, 1, 1),
            ("4", 3, 0, 1, 1),
            ("5", 3, 1, 1, 1),
            ("6", 3, 2, 1, 1),
            ("+", 3, 3, 1, 1),
            ("1", 4, 0, 1, 1),
            ("2", 4, 1, 1, 1),
            ("3", 4, 2, 1, 1),
            ("=", 4, 3, 2, 1),
            ("0", 5, 0, 1, 2),
            (".", 5, 2, 1, 1),
        )
        for label, row, column, rowspan, columnspan in buttons:
            if label == "=":
                button_style = "CalculatorEquals.TButton"
            elif label in self._OPERATORS:
                button_style = "CalculatorOperator.TButton"
            elif label in ("C", "DEL"):
                button_style = "CalculatorUtility.TButton"
            else:
                button_style = "Calculator.TButton"

            ttk.Button(
                parent,
                text=label,
                style=button_style,
                command=lambda value=label: self._press(value),
            ).grid(
                row=row,
                column=column,
                rowspan=rowspan,
                columnspan=columnspan,
                sticky="nsew",
                padx=SPACING["xs"],
                pady=SPACING["xs"],
            )

    def _press(self, value: str) -> None:
        if value.isdigit():
            self._input_digit(value)
        elif value == ".":
            self._input_decimal()
        elif value == "C":
            self._clear()
        elif value == "DEL":
            self._backspace()
        elif value == "=":
            self._calculate()
        elif value in self._OPERATORS:
            self._select_operator(self._OPERATORS[value])
        else:
            self._show_error()

    def _input_digit(self, digit: str) -> None:
        current = self.display.get()
        if current == "Error" or self.replace_display:
            self.display.set(digit)
            self.replace_display = False
        elif current == "0":
            self.display.set(digit)
        elif len(current) < 16:
            self.display.set(current + digit)

    def _input_decimal(self) -> None:
        current = self.display.get()
        if current == "Error" or self.replace_display:
            self.display.set("0.")
            self.replace_display = False
        elif "." not in current and len(current) < 16:
            self.display.set(current + ".")

    def _backspace(self) -> None:
        current = self.display.get()
        if current == "Error" or self.replace_display:
            self.display.set("0")
            self.replace_display = False
            return
        shortened = current[:-1]
        self.display.set(shortened if shortened not in ("", "-") else "0")

    def _clear(self) -> None:
        self.display.set("0")
        self.pending_value = None
        self.pending_operator = None
        self.replace_display = False

    def _select_operator(self, operator: str) -> None:
        if operator not in self._OPERATORS.values():
            self._show_error()
            return
        value = self._read_current_value()
        if value is None:
            return
        if (
            self.pending_operator is not None
            and self.pending_value is not None
            and not self.replace_display
        ):
            result = self._apply(self.pending_value, value, self.pending_operator)
            if result is None:
                self._show_error()
                return
            value = result
            self.display.set(self._format(value))

        self.pending_value = value
        self.pending_operator = operator
        self.replace_display = True

    def _calculate(self) -> None:
        if self.pending_operator is None or self.pending_value is None:
            return
        current = self._read_current_value()
        if current is None:
            return

        result = self._apply(
            self.pending_value,
            current,
            self.pending_operator,
        )
        self.pending_value = None
        self.pending_operator = None
        if result is None:
            self._show_error()
            return
        self.display.set(self._format(result))
        self.replace_display = True

    def _read_current_value(self) -> Optional[float]:
        try:
            value = float(self.display.get())
        except ValueError:
            self._show_error()
            return None
        if not math.isfinite(value):
            self._show_error()
            return None
        return value

    @staticmethod
    def _apply(left: float, right: float, operator: str) -> Optional[float]:
        if operator == "+":
            result = left + right
        elif operator == "-":
            result = left - right
        elif operator == "*":
            result = left * right
        elif operator == "/":
            if right == 0:
                return None
            result = left / right
        else:
            return None

        return result if math.isfinite(result) else None

    @staticmethod
    def _format(value: float) -> str:
        if value.is_integer() and abs(value) < 1e15:
            return str(int(value))
        return f"{value:.12g}"

    def _show_error(self) -> None:
        self.display.set("Error")
        self.pending_value = None
        self.pending_operator = None
        self.replace_display = True


def build_calculator_panel(parent: ttk.Frame) -> None:
    CalculatorPanel(parent)


def open_app(parent: tk.Misc) -> tk.Toplevel:
    return create_application_window(parent, "Calculator", build_calculator_panel)