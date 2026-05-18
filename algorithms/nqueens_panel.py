"""
algorithms/nqueens_panel.py
N-Queens solved with a GA.  Shows the board in a Tkinter Canvas.
"""

import random
import tkinter as tk
from utils.ui_helpers import BasePanel, BG, SURFACE, ACCENT, TEXT
from algorithms.genetic_base import GeneticAlgorithmBase


def queen_conflicts(placement):
    """Count attacking queen pairs."""
    n    = len(placement)
    conf = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (placement[i] == placement[j] or
                    abs(placement[i] - placement[j]) == abs(i - j)):
                conf += 1
    return conf


class NQueensGA(GeneticAlgorithmBase):
    def __init__(self, n, **kw):
        super().__init__(**kw)
        self.n = n

    def create_individual(self):
        ind = list(range(self.n))
        random.shuffle(ind)
        return ind                        # permutation → no column conflicts

    def fitness(self, ind):
        return -queen_conflicts(ind)

    def crossover(self, p1, p2):
        # PMX crossover
        a, b = sorted(random.sample(range(self.n), 2))
        child = [-1] * self.n
        child[a:b] = p1[a:b]
        for i in range(a, b):
            if p2[i] not in child:
                pos = i
                while a <= pos < b:
                    pos = p2.index(p1[pos])
                child[pos] = p2[i]
        for i in range(self.n):
            if child[i] == -1:
                child[i] = p2[i]
        return child

    def mutate(self, ind):
        if random.random() < self.mutation_rate:
            i, j = random.sample(range(self.n), 2)
            ind[i], ind[j] = ind[j], ind[i]
        return ind


class NQueensPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="👑  N-Queens Problem",
            description="Place N queens on an N×N board so none attack each other."
        )

    def _build_params(self):
        self.e_n    = self.add_param("N (board size)", "8")
        self.e_pop  = self.add_param("Population",     "100")
        self.e_gens = self.add_param("Generations",    "300")

    def _run(self):
        n    = int(self.e_n.get())
        pop  = int(self.e_pop.get())
        gens = int(self.e_gens.get())

        if n < 4 or n > 20:
            raise ValueError("N must be between 4 and 20.")

        ga   = NQueensGA(n, pop_size=pop, generations=gens, mutation_rate=0.05)
        best, neg_conf = ga.run()
        conf = -int(neg_conf)

        lines = [
            f"Board size : {n}×{n}",
            f"Conflicts  : {conf}",
            "",
            "Placement (row → queen column):",
        ]
        for row, col in enumerate(best):
            lines.append(f"  Row {row:2d}  →  col {col}")
        lines += ["", "✓ Valid solution!" if conf == 0
                  else f"✗ {conf} conflict(s) — try more generations."]
        self.show_output("\n".join(lines))
        self._draw_board(n, best)

    def _draw_board(self, n, placement):
        for w in self.viz_frame.winfo_children():
            w.destroy()

        # Limit rendered size so the board fits comfortably
        cell = max(18, min(36, 280 // n))
        size = n * cell

        canvas = tk.Canvas(self.viz_frame, width=size, height=size,
                           bg="#181825", highlightthickness=0)
        canvas.pack(anchor="nw")

        for row in range(n):
            for col in range(n):
                x0, y0 = col * cell, row * cell
                fill = "#313244" if (row + col) % 2 == 0 else "#1e1e2e"
                canvas.create_rectangle(x0, y0, x0 + cell, y0 + cell,
                                        fill=fill, outline="")
                if placement[row] == col:
                    # Draw queen as a circle with crown label
                    pad = max(2, cell // 6)
                    canvas.create_oval(x0 + pad, y0 + pad,
                                       x0 + cell - pad, y0 + cell - pad,
                                       fill="#cba6f7", outline="")
                    if cell >= 22:
                        canvas.create_text(x0 + cell // 2, y0 + cell // 2,
                                           text="♛", fill="#1e1e2e",
                                           font=("Arial", max(8, cell // 3)))
