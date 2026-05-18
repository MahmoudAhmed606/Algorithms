"""
algorithms/tsp_panel.py
Travelling Salesman Problem solved with a GA + 2-opt local search.
Displays the best route on a Matplotlib canvas embedded in Tkinter.
"""

import random
import math
import tkinter as tk
from utils.ui_helpers import BasePanel, SURFACE, BG, ACCENT, GREEN, TEXT
from algorithms.genetic_base import GeneticAlgorithmBase

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def route_length(route, cities):
    return sum(dist(cities[route[i]], cities[route[(i + 1) % len(route)]])
               for i in range(len(route)))


def two_opt(route, cities):
    """Simple 2-opt improvement pass."""
    best = route[:]
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 1):
            for j in range(i + 1, len(best)):
                new = best[:i] + best[i:j + 1][::-1] + best[j + 1:]
                if route_length(new, cities) < route_length(best, cities):
                    best = new
                    improved = True
    return best


class TSPGA(GeneticAlgorithmBase):
    def __init__(self, cities, **kw):
        super().__init__(**kw)
        self.cities = cities
        self.n = len(cities)

    def create_individual(self):
        ind = list(range(self.n))
        random.shuffle(ind)
        return ind

    def fitness(self, ind):
        return -route_length(ind, self.cities)   # negative because GA maximises

    def crossover(self, p1, p2):
        # Order crossover (OX)
        a, b = sorted(random.sample(range(self.n), 2))
        child = [-1] * self.n
        child[a:b] = p1[a:b]
        fill = [x for x in p2 if x not in child]
        idx = 0
        for i in range(self.n):
            if child[i] == -1:
                child[i] = fill[idx]; idx += 1
        return child

    def mutate(self, ind):
        if random.random() < self.mutation_rate:
            i, j = random.sample(range(self.n), 2)
            ind[i], ind[j] = ind[j], ind[i]
        return ind


class TSPPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🗺️  Travelling Salesman Problem",
            description="GA + 2-opt finds a short tour visiting all cities."
        )
        self._canvas_widget = None

    def _build_params(self):
        self.e_cities = self.add_param("# Cities",        "15")
        self.e_pop    = self.add_param("Population size", "80")
        self.e_gens   = self.add_param("Generations",     "200")
        self.e_seed   = self.add_param("Random seed",     "7")

    def _run(self):
        n     = int(self.e_cities.get())
        pop   = int(self.e_pop.get())
        gens  = int(self.e_gens.get())
        seed  = int(self.e_seed.get())

        random.seed(seed)
        cities = [(random.uniform(0, 100), random.uniform(0, 100))
                  for _ in range(n)]

        ga = TSPGA(cities, pop_size=pop, generations=gens, mutation_rate=0.02)
        best_route, neg_dist = ga.run()
        best_route = two_opt(best_route, cities)
        total = route_length(best_route, cities)

        order = " → ".join(str(c) for c in best_route[:8])
        if n > 8:
            order += " → ..."

        lines = [
            f"Cities     : {n}",
            f"Tour order : {order}",
            f"Distance   : {total:.2f} units",
        ]
        self.show_output("\n".join(lines))
        self._draw_route(cities, best_route)

    def _draw_route(self, cities, route):
        # Clear previous canvas
        for w in self.viz_frame.winfo_children():
            w.destroy()

        if not HAS_MPL:
            tk.Label(self.viz_frame,
                     text="Install matplotlib for route visualisation.",
                     bg=BG, fg=TEXT).pack()
            return

        fig = Figure(figsize=(5, 3.2), facecolor="#1e1e2e")
        ax  = fig.add_subplot(111, facecolor="#181825")
        ax.tick_params(colors="#6c7086")
        for spine in ax.spines.values():
            spine.set_edgecolor("#313244")

        # Draw edges
        full = route + [route[0]]
        xs = [cities[i][0] for i in full]
        ys = [cities[i][1] for i in full]
        ax.plot(xs, ys, color="#cba6f7", linewidth=1.2, zorder=1)

        # Draw cities
        cx = [c[0] for c in cities]
        cy = [c[1] for c in cities]
        ax.scatter(cx, cy, color="#a6e3a1", s=40, zorder=2)

        # Label start city
        ax.scatter([cities[route[0]][0]], [cities[route[0]][1]],
                   color="#f9e2af", s=80, zorder=3)
        ax.set_title("Best Route", color="#cdd6f4", fontsize=9)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.viz_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
