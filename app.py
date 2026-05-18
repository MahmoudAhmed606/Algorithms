"""
app.py - Main entry point for the Optimization Algorithms Demo App
Run with: python app.py
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import traceback

# Import all algorithm panels
from algorithms.genetic_base_panel import GeneticBasePanel
from algorithms.feature_selection_panel import FeatureSelectionPanel
from algorithms.tsp_panel import TSPPanel
from algorithms.knapsack_panel import KnapsackPanel
from algorithms.graph_coloring_panel import GraphColoringPanel
from algorithms.nqueens_panel import NQueensPanel
from algorithms.vrp_panel import VRPPanel
from algorithms.nurse_scheduling_panel import NurseSchedulingPanel
from algorithms.pso_panel import PSOPanel

# ── Colour palette ──────────────────────────────────────────────────────────
BG        = "#1e1e2e"   # main background
SIDEBAR   = "#181825"   # sidebar background
ACCENT    = "#cba6f7"   # purple accent (active item)
TEXT      = "#cdd6f4"   # primary text
SUBTEXT   = "#6c7086"   # muted text
SURFACE   = "#313244"   # card / frame background
BTN_BG    = "#cba6f7"   # run button background
BTN_FG    = "#1e1e2e"   # run button text

ALGORITHMS = [
    ("🧬  Genetic Base",       GeneticBasePanel),
    ("🔬  Feature Selection",  FeatureSelectionPanel),
    ("🗺️  TSP",                TSPPanel),
    ("🎒  Knapsack",           KnapsackPanel),
    ("🎨  Graph Coloring",     GraphColoringPanel),
    ("👑  N-Queens",           NQueensPanel),
    ("🚚  VRP",                VRPPanel),
    ("🏥  Nurse Scheduling",   NurseSchedulingPanel),
    ("🐦  PSO",                PSOPanel),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Optimization Algorithms Demo")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(bg=BG)

        self._active_btn = None
        self._panels = {}

        self._build_layout()
        # Select first algorithm by default
        self._select(0)

    # ── Layout ──────────────────────────────────────────────────────────────
    def _build_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self, bg=SIDEBAR, width=210)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        title_lbl = tk.Label(
            self.sidebar, text="⚙ Optimizers",
            bg=SIDEBAR, fg=ACCENT,
            font=("Courier", 14, "bold"), pady=18
        )
        title_lbl.pack(fill=tk.X)

        sep = tk.Frame(self.sidebar, bg=SURFACE, height=1)
        sep.pack(fill=tk.X, padx=12, pady=4)

        # Sidebar buttons
        self._sidebar_btns = []
        for i, (label, _) in enumerate(ALGORITHMS):
            btn = tk.Button(
                self.sidebar, text=label, anchor="w",
                bg=SIDEBAR, fg=TEXT, activebackground=SURFACE,
                activeforeground=ACCENT, relief=tk.FLAT,
                font=("Courier", 10), padx=16, pady=8, cursor="hand2",
                command=lambda idx=i: self._select(idx)
            )
            btn.pack(fill=tk.X)
            self._sidebar_btns.append(btn)

        # Main content area
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # ── Navigation ──────────────────────────────────────────────────────────
    def _select(self, index):
        # Update sidebar highlight
        if self._active_btn is not None:
            self._active_btn.configure(bg=SIDEBAR, fg=TEXT)
        btn = self._sidebar_btns[index]
        btn.configure(bg=SURFACE, fg=ACCENT)
        self._active_btn = btn

        # Hide all panels
        for panel in self._panels.values():
            panel.pack_forget()

        # Show (or create) the selected panel
        if index not in self._panels:
            _, PanelClass = ALGORITHMS[index]
            panel = PanelClass(self.content)
            self._panels[index] = panel

        self._panels[index].pack(fill=tk.BOTH, expand=True)


if __name__ == "__main__":
    app = App()
    app.mainloop()
