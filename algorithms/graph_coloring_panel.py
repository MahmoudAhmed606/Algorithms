"""
algorithms/graph_coloring_panel.py
Graph Coloring via GA.  Finds a coloring that minimises conflicts.
Visualises the colored graph with Matplotlib.
"""

import random
import math
import tkinter as tk
from utils.ui_helpers import BasePanel, BG, TEXT
from algorithms.genetic_base import GeneticAlgorithmBase

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

# Sample graph: Petersen graph edges (10 nodes)
PETERSEN_EDGES = [
    (0,1),(1,2),(2,3),(3,4),(4,0),   # outer pentagon
    (0,5),(1,6),(2,7),(3,8),(4,9),   # spokes
    (5,7),(7,9),(9,6),(6,8),(8,5),   # inner pentagram
]

MCOLORS = ["#f38ba8","#a6e3a1","#89b4fa","#f9e2af",
           "#cba6f7","#fab387","#94e2d5","#eba0ac"]


def conflicts(coloring, edges):
    return sum(1 for u, v in edges if coloring[u] == coloring[v])


class GraphColoringGA(GeneticAlgorithmBase):
    def __init__(self, n_nodes, edges, n_colors, **kw):
        super().__init__(**kw)
        self.n      = n_nodes
        self.edges  = edges
        self.k      = n_colors

    def create_individual(self):
        return [random.randint(0, self.k - 1) for _ in range(self.n)]

    def fitness(self, ind):
        return -conflicts(ind, self.edges)   # fewer conflicts = better

    def crossover(self, p1, p2):
        pt = random.randint(1, self.n - 1)
        return p1[:pt] + p2[pt:]

    def mutate(self, ind):
        return [c if random.random() > self.mutation_rate
                else random.randint(0, self.k - 1) for c in ind]


class GraphColoringPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🎨  Graph Coloring",
            description="GA colors the Petersen graph using k colors with no adjacent vertices sharing a color."
        )

    def _build_params(self):
        self.e_colors = self.add_param("# Colors",       "3")
        self.e_pop    = self.add_param("Population",     "80")
        self.e_gens   = self.add_param("Generations",    "300")

    def _run(self):
        k    = int(self.e_colors.get())
        pop  = int(self.e_pop.get())
        gens = int(self.e_gens.get())

        edges = PETERSEN_EDGES
        n     = 10

        ga   = GraphColoringGA(n, edges, k, pop_size=pop,
                               generations=gens, mutation_rate=0.05)
        best, neg_conf = ga.run()
        conf = -int(neg_conf)

        lines = [
            f"Graph     : Petersen ({n} nodes, {len(edges)} edges)",
            f"Colors    : {k}",
            f"Conflicts : {conf}",
            "",
        ]
        for node, color in enumerate(best):
            lines.append(f"  Node {node:2d}  →  color {color}")

        lines += ["", "✓ Valid coloring!" if conf == 0
                  else f"✗ {conf} conflict(s) — try more colors or generations."]
        self.show_output("\n".join(lines))
        self._draw_graph(n, edges, best, k)

    def _draw_graph(self, n, edges, coloring, k):
        for w in self.viz_frame.winfo_children():
            w.destroy()

        if not HAS_MPL:
            tk.Label(self.viz_frame,
                     text="Install matplotlib for graph visualisation.",
                     bg=BG, fg=TEXT).pack()
            return

        # Node positions on a circle
        pos = [(math.cos(2 * math.pi * i / n),
                math.sin(2 * math.pi * i / n)) for i in range(n)]

        fig = Figure(figsize=(4, 3.2), facecolor="#1e1e2e")
        ax  = fig.add_subplot(111, facecolor="#181825")
        ax.set_aspect("equal"); ax.axis("off")

        for u, v in edges:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                    color="#313244", linewidth=1, zorder=1)

        for i, (x, y) in enumerate(pos):
            c = MCOLORS[coloring[i] % len(MCOLORS)]
            ax.scatter(x, y, color=c, s=220, zorder=2, edgecolors="#cdd6f4", linewidths=0.8)
            ax.text(x, y, str(i), ha="center", va="center",
                    color="#1e1e2e", fontsize=7, fontweight="bold", zorder=3)

        ax.set_title("Colored Petersen Graph", color="#cdd6f4", fontsize=9)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.viz_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
