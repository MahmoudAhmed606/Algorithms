"""
algorithms/vrp_panel.py
Vehicle Routing Problem (simplified).
A depot + N customers; K vehicles each with a capacity.
GA builds routes; fitness penalises overloaded vehicles and long distance.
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

DEPOT = (50, 50)
CUSTOMERS = [
    (10, 20, 3), (30, 10, 2), (70, 15, 4), (90, 30, 1), (80, 70, 3),
    (60, 90, 2), (20, 80, 5), (40, 60, 2), (55, 35, 3), (75, 55, 1),
]  # (x, y, demand)

ROUTE_COLORS = ["#f38ba8","#a6e3a1","#89b4fa","#f9e2af","#cba6f7"]


def rdist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def decode(individual, customers, n_vehicles, capacity):
    """Split permutation into vehicle routes respecting capacity."""
    routes = [[] for _ in range(n_vehicles)]
    loads  = [0] * n_vehicles
    v = 0
    for idx in individual:
        dem = customers[idx][2]
        # Try next vehicle if current is full
        attempts = 0
        while loads[v] + dem > capacity and attempts < n_vehicles:
            v = (v + 1) % n_vehicles
            attempts += 1
        routes[v].append(idx)
        loads[v] += dem
    return routes


def total_distance(routes, customers):
    total = 0
    for route in routes:
        if not route:
            continue
        prev = DEPOT
        for idx in route:
            cur = (customers[idx][0], customers[idx][1])
            total += rdist(prev, cur)
            prev = cur
        total += rdist(prev, DEPOT)
    return total


class VRPGA(GeneticAlgorithmBase):
    def __init__(self, customers, n_vehicles, capacity, **kw):
        super().__init__(**kw)
        self.customers  = customers
        self.n_vehicles = n_vehicles
        self.capacity   = capacity
        self.n          = len(customers)

    def create_individual(self):
        ind = list(range(self.n))
        random.shuffle(ind)
        return ind

    def fitness(self, ind):
        routes = decode(ind, self.customers, self.n_vehicles, self.capacity)
        d      = total_distance(routes, self.customers)
        # Penalise unserved customers
        served = sum(len(r) for r in routes)
        penalty = (self.n - served) * 500
        return -(d + penalty)

    def crossover(self, p1, p2):
        a, b = sorted(random.sample(range(self.n), 2))
        child = [-1] * self.n
        child[a:b] = p1[a:b]
        fill = [x for x in p2 if x not in child]
        fi = 0
        for i in range(self.n):
            if child[i] == -1:
                child[i] = fill[fi]; fi += 1
        return child

    def mutate(self, ind):
        if random.random() < self.mutation_rate:
            i, j = random.sample(range(self.n), 2)
            ind[i], ind[j] = ind[j], ind[i]
        return ind


class VRPPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🚚  Vehicle Routing Problem",
            description="GA routes K vehicles from a central depot to serve all customers within capacity."
        )

    def _build_params(self):
        self.e_vehicles = self.add_param("# Vehicles",  "3")
        self.e_cap      = self.add_param("Capacity",    "10")
        self.e_pop      = self.add_param("Population",  "80")
        self.e_gens     = self.add_param("Generations", "200")

    def _run(self):
        nv   = int(self.e_vehicles.get())
        cap  = int(self.e_cap.get())
        pop  = int(self.e_pop.get())
        gens = int(self.e_gens.get())

        customers = CUSTOMERS
        ga = VRPGA(customers, nv, cap, pop_size=pop,
                   generations=gens, mutation_rate=0.05)
        best, _ = ga.run()
        routes = decode(best, customers, nv, cap)
        dist   = total_distance(routes, customers)

        lines = [f"Vehicles : {nv}  |  Capacity : {cap}",
                 f"Customers: {len(customers)}",
                 f"Total distance: {dist:.1f}",
                 ""]
        for i, route in enumerate(routes):
            load  = sum(customers[j][2] for j in route)
            stops = " → ".join(f"C{j}" for j in route) or "(empty)"
            lines.append(f"Vehicle {i+1}: [{stops}]  load={load}")
        self.show_output("\n".join(lines))
        self._draw(customers, routes)

    def _draw(self, customers, routes):
        for w in self.viz_frame.winfo_children():
            w.destroy()

        if not HAS_MPL:
            tk.Label(self.viz_frame, text="Install matplotlib for map.",
                     bg=BG, fg=TEXT).pack()
            return

        fig = Figure(figsize=(4.5, 3.2), facecolor="#1e1e2e")
        ax  = fig.add_subplot(111, facecolor="#181825")
        ax.tick_params(colors="#6c7086")
        for sp in ax.spines.values(): sp.set_edgecolor("#313244")

        # Depot
        ax.scatter(*DEPOT, color="#f9e2af", s=120, zorder=4, marker="*")
        ax.annotate("Depot", DEPOT, color="#f9e2af", fontsize=7,
                    xytext=(3, 3), textcoords="offset points")

        # Routes
        for vi, route in enumerate(routes):
            if not route: continue
            col   = ROUTE_COLORS[vi % len(ROUTE_COLORS)]
            path  = [DEPOT] + [(customers[j][0], customers[j][1]) for j in route] + [DEPOT]
            xs, ys = zip(*path)
            ax.plot(xs, ys, color=col, linewidth=1.2, zorder=2,
                    label=f"V{vi+1}")
            for j in route:
                ax.scatter(customers[j][0], customers[j][1],
                           color=col, s=40, zorder=3)
                ax.annotate(f"C{j}", (customers[j][0], customers[j][1]),
                            color=col, fontsize=6,
                            xytext=(3, 3), textcoords="offset points")

        ax.legend(fontsize=7, labelcolor="white",
                  facecolor="#313244", edgecolor="#6c7086")
        ax.set_title("Vehicle Routes", color="#cdd6f4", fontsize=9)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.viz_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
