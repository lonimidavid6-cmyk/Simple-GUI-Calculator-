import tkinter as tk
from tkinter import font as tkfont
import math

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CALC")
        self.configure(bg="#0a0a0a")
        self.minsize(320, 520)
        self.geometry("380x620")
        self.resizable(True, True)

        self.expression = ""
        self.display_var = tk.StringVar(value="0")
        self.sub_var = tk.StringVar(value="")
        self.just_evaluated = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_display()
        self._build_buttons()
        self.bind("<Configure>", self._on_resize)
        self.bind("<Key>", self._on_key)

    # ── Display ──────────────────────────────────────────────────────────
    def _build_display(self):
        display_frame = tk.Frame(self, bg="#0a0a0a", padx=18, pady=10)
        display_frame.grid(row=0, column=0, sticky="ew")
        display_frame.columnconfigure(0, weight=1)

        self.sub_label = tk.Label(
            display_frame,
            textvariable=self.sub_var,
            bg="#0a0a0a",
            fg="#555555",
            anchor="e",
            font=("Courier New", 13),
        )
        self.sub_label.grid(row=0, column=0, sticky="ew")

        self.main_label = tk.Label(
            display_frame,
            textvariable=self.display_var,
            bg="#0a0a0a",
            fg="#f5f5f5",
            anchor="e",
            font=("Courier New", 42, "bold"),
        )
        self.main_label.grid(row=1, column=0, sticky="ew")

        separator = tk.Frame(self, bg="#222222", height=1)
        separator.grid(row=0, column=0, sticky="sew")

    # ── Buttons ──────────────────────────────────────────────────────────
    def _build_buttons(self):
        self.btn_frame = tk.Frame(self, bg="#0a0a0a", padx=14, pady=14)
        self.btn_frame.grid(row=1, column=0, sticky="nsew")

        for i in range(4):
            self.btn_frame.columnconfigure(i, weight=1, uniform="col")
        for i in range(5):
            self.btn_frame.rowconfigure(i, weight=1, uniform="row")

        layout = [
            [("AC", "fn"), ("±", "fn"), ("%", "fn"), ("÷", "op")],
            [("7", "num"), ("8", "num"), ("9", "num"), ("×", "op")],
            [("4", "num"), ("5", "num"), ("6", "num"), ("−", "op")],
            [("1", "num"), ("2", "num"), ("3", "num"), ("+", "op")],
            [("0", "num"), (".", "num"), ("⌫", "fn"), ("=", "eq")],
        ]

        self.buttons = {}
        for r, row in enumerate(layout):
            for c, (label, kind) in enumerate(row):
                btn = RoundedButton(
                    self.btn_frame,
                    text=label,
                    kind=kind,
                    command=lambda l=label: self._press(l),
                )
                btn.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
                self.buttons[label] = btn

    # ── Logic ─────────────────────────────────────────────────────────────
    def _press(self, key):
        op_map = {"÷": "/", "×": "*", "−": "-", "+": "+"}

        if key == "AC":
            self.expression = ""
            self.display_var.set("0")
            self.sub_var.set("")
            self.just_evaluated = False

        elif key == "=":
            try:
                self.sub_var.set(self.expression + " =")
                result = eval(self.expression)
                result = int(result) if isinstance(result, float) and result.is_integer() else round(result, 10)
                self.display_var.set(str(result))
                self.expression = str(result)
                self.just_evaluated = True
            except:
                self.display_var.set("Error")
                self.expression = ""
                self.just_evaluated = True

        elif key in op_map:
            if self.expression:
                self.just_evaluated = False
                self.expression += op_map[key]
                self.display_var.set(op_map[key])

        elif key == "±":
            try:
                val = float(eval(self.expression)) if self.expression else 0
                val = -val
                val = int(val) if val == int(val) else val
                self.expression = str(val)
                self.display_var.set(self.expression)
            except:
                pass

        elif key == "%":
            try:
                val = float(eval(self.expression)) if self.expression else 0
                val /= 100
                val = int(val) if val == int(val) else round(val, 10)
                self.expression = str(val)
                self.display_var.set(self.expression)
            except:
                pass

        elif key == "⌫":
            if self.expression:
                self.expression = self.expression[:-1]
                self.display_var.set(self.expression if self.expression else "0")

        elif key == ".":
            parts = self.expression.replace("*", "+").replace("/", "+").replace("-", "+").split("+")
            if "." not in (parts[-1] if parts else ""):
                if self.just_evaluated:
                    self.expression = "0."
                    self.just_evaluated = False
                else:
                    self.expression += "." if self.expression else "0."
                self.display_var.set(self.expression.split("+")[-1].split("*")[-1].split("/")[-1].split("-")[-1] or "0.")

        else:  # digit
            if self.just_evaluated:
                self.expression = key
                self.just_evaluated = False
            else:
                if self.expression == "0":
                    self.expression = key
                else:
                    self.expression += key
            # show only the current number segment
            raw = self.expression
            for sep in ["*", "/", "+", "-"]:
                raw = raw.replace(sep, "‖")
            self.display_var.set(raw.split("‖")[-1] or "0")

    def _on_key(self, event):
        k = event.char
        key_map = {"/": "÷", "*": "×", "-": "−", "\r": "=", "\x08": "⌫"}
        if k in key_map:
            self._press(key_map[k])
        elif k in "0123456789.+":
            self._press(k)
        elif event.keysym == "Escape":
            self._press("AC")

    def _on_resize(self, event):
        w = self.winfo_width()
        size = max(28, min(48, int(w * 0.11)))
        self.main_label.configure(font=("Courier New", size, "bold"))
        for btn in self.buttons.values():
            btn._resize(w)


# ── Rounded Button ────────────────────────────────────────────────────────
class RoundedButton(tk.Canvas):
    PALETTE = {
        "num": {"bg": "#1c1c1c", "fg": "#f5f5f5", "hover": "#2e2e2e", "press": "#3a3a3a"},
        "fn":  {"bg": "#2d2d2d", "fg": "#f5f5f5", "hover": "#3d3d3d", "press": "#4a4a4a"},
        "op":  {"bg": "#f5f5f5", "fg": "#0a0a0a", "hover": "#dddddd", "press": "#cccccc"},
        "eq":  {"bg": "#f5f5f5", "fg": "#0a0a0a", "hover": "#dddddd", "press": "#cccccc"},
    }

    def __init__(self, parent, text, kind, command, **kw):
        super().__init__(parent, bg="#0a0a0a", highlightthickness=0, **kw)
        self.text = text
        self.kind = kind
        self.command = command
        self.colors = self.PALETTE[kind]
        self._radius = 16
        self._font_size = 18
        self._rect = None
        self._label = None
        self._current_bg = self.colors["bg"]

        self.bind("<Configure>", self._draw)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _draw(self, event=None):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        r = min(self._radius, w // 4, h // 4)
        bg = self._current_bg
        self._rect = self._round_rect(2, 2, w - 2, h - 2, r, fill=bg, outline="")
        fs = max(13, min(22, int(h * 0.32)))
        self._label = self.create_text(
            w // 2, h // 2,
            text=self.text,
            fill=self.colors["fg"],
            font=("Courier New", fs, "bold"),
        )

    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        pts = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        return self.create_polygon(pts, smooth=True, **kw)

    def _set_bg(self, color):
        self._current_bg = color
        if self._rect:
            self.itemconfig(self._rect, fill=color)

    def _on_press(self, e):
        self._set_bg(self.colors["press"])
        self.command()

    def _on_release(self, e):
        self._set_bg(self.colors["hover"])

    def _on_enter(self, e):
        self._set_bg(self.colors["hover"])

    def _on_leave(self, e):
        self._set_bg(self.colors["bg"])
        self._current_bg = self.colors["bg"]

    def _resize(self, window_width):
        pass  # handled via <Configure>


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
