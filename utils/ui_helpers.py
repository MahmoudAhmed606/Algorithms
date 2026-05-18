"""
utils/ui_helpers.py
Shared colours, fonts, and a reusable BasePanel that every algorithm panel inherits.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext

# ── Palette (same as app.py – kept here so panels can import it) ─────────
BG      = "#1e1e2e"
SIDEBAR = "#181825"
ACCENT  = "#cba6f7"
TEXT    = "#cdd6f4"
SUBTEXT = "#6c7086"
SURFACE = "#313244"
BTN_BG  = "#cba6f7"
BTN_FG  = "#1e1e2e"
GREEN   = "#a6e3a1"
RED     = "#f38ba8"
YELLOW  = "#f9e2af"


def make_label(parent, text, bold=False, color=TEXT, size=10):
    """Create a styled label."""
    style = "bold" if bold else "normal"
    return tk.Label(parent, text=text, bg=BG, fg=color,
                    font=("Courier", size, style))


def make_entry(parent, default="", width=10):
    """Create a styled entry with a default value."""
    e = tk.Entry(parent, width=width, bg=SURFACE, fg=TEXT,
                 insertbackground=TEXT, relief=tk.FLAT,
                 font=("Courier", 10))
    e.insert(0, default)
    return e


def make_run_button(parent, command):
    """Create the standard Run button."""
    return tk.Button(
        parent, text="▶  Run", command=command,
        bg=BTN_BG, fg=BTN_FG, activebackground=ACCENT,
        font=("Courier", 11, "bold"), relief=tk.FLAT,
        padx=20, pady=6, cursor="hand2"
    )


def make_output_box(parent):
    """Create a scrollable text output area."""
    box = scrolledtext.ScrolledText(
        parent, bg=SIDEBAR, fg=GREEN, font=("Courier", 10),
        relief=tk.FLAT, state=tk.DISABLED, wrap=tk.WORD
    )
    return box


def write_output(box, text, color=None):
    """Write text to an output box."""
    box.configure(state=tk.NORMAL)
    box.delete("1.0", tk.END)
    box.insert(tk.END, text)
    box.configure(state=tk.DISABLED)


class BasePanel(tk.Frame):
    """
    Base class for every algorithm panel.
    Provides:
      - A header label
      - A parameters frame (left column)
      - A run button
      - An output text box (right column)
    Subclasses override _build_params() and _run().
    """

    def __init__(self, parent, title="Algorithm", description=""):
        super().__init__(parent, bg=BG)
        self.title_text = title
        self.desc_text  = description
        self._build_ui()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=BG, pady=16, padx=24)
        hdr.pack(fill=tk.X)

        tk.Label(hdr, text=self.title_text, bg=BG, fg=ACCENT,
                 font=("Courier", 16, "bold")).pack(anchor="w")
        if self.desc_text:
            tk.Label(hdr, text=self.desc_text, bg=BG, fg=SUBTEXT,
                     font=("Courier", 9), wraplength=800, justify=tk.LEFT
                     ).pack(anchor="w", pady=(2, 0))

        sep = tk.Frame(self, bg=SURFACE, height=1)
        sep.pack(fill=tk.X, padx=24)

        # ── Body: params (left) + output (right) ────────────────────────
        body = tk.Frame(self, bg=BG, padx=24, pady=16)
        body.pack(fill=tk.BOTH, expand=True)

        # Left column – parameters
        left = tk.Frame(body, bg=BG, width=240)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left.pack_propagate(False)

        tk.Label(left, text="Parameters", bg=BG, fg=SUBTEXT,
                 font=("Courier", 9, "bold")).pack(anchor="w", pady=(0, 8))

        self.params_frame = tk.Frame(left, bg=BG)
        self.params_frame.pack(fill=tk.X)

        self._build_params()   # ← subclass fills this

        # Run button
        make_run_button(left, self._safe_run).pack(anchor="w", pady=(16, 0))

        # Error label
        self.err_label = tk.Label(left, text="", bg=BG, fg=RED,
                                  font=("Courier", 9), wraplength=220,
                                  justify=tk.LEFT)
        self.err_label.pack(anchor="w", pady=(6, 0))

        # Right column – output
        right = tk.Frame(body, bg=BG)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(right, text="Output", bg=BG, fg=SUBTEXT,
                 font=("Courier", 9, "bold")).pack(anchor="w", pady=(0, 8))

        self.output_box = make_output_box(right)
        self.output_box.pack(fill=tk.BOTH, expand=True)

        # Optional visualisation area (subclasses may add widgets here)
        self.viz_frame = tk.Frame(right, bg=BG)
        self.viz_frame.pack(fill=tk.BOTH, expand=True, pady=(12, 0))

    # ── Helpers subclasses can call ──────────────────────────────────────
    def add_param(self, label, default="", width=12):
        """Add a label + entry row to the params frame. Returns the entry."""
        row = tk.Frame(self.params_frame, bg=BG)
        row.pack(fill=tk.X, pady=3)
        tk.Label(row, text=label, bg=BG, fg=TEXT,
                 font=("Courier", 9), width=18, anchor="w").pack(side=tk.LEFT)
        entry = make_entry(row, default, width=width)
        entry.pack(side=tk.LEFT)
        return entry

    def show_output(self, text):
        write_output(self.output_box, text)
        self.err_label.configure(text="")

    def show_error(self, msg):
        self.err_label.configure(text=f"⚠ {msg}")

    def _safe_run(self):
        """Wrap _run() so errors appear in the UI instead of crashing."""
        self.err_label.configure(text="")
        try:
            self._run()
        except Exception as exc:
            self.show_error(str(exc))

    # ── Subclasses override these ────────────────────────────────────────
    def _build_params(self):
        pass

    def _run(self):
        pass
