"""
algorithms/knapsack_panel.py
0/1 Knapsack solved with a GA.  Displays chosen items and totals.
"""

import random
from utils.ui_helpers import BasePanel
from algorithms.genetic_base import GeneticAlgorithmBase

# Default sample items: (name, weight, value)
DEFAULT_ITEMS = [
    ("Laptop",    3, 150), ("Camera",  1,  80), ("Tent",     4,  60),
    ("Books",     2,  40), ("Food",    5,  70), ("Clothes",  2,  30),
    ("Medicine",  1,  90), ("Torch",   1,  20), ("Blanket",  3,  25),
    ("Radio",     2,  50),
]


class KnapsackGA(GeneticAlgorithmBase):
    def __init__(self, items, capacity, **kw):
        super().__init__(**kw)
        self.items    = items
        self.capacity = capacity
        self.n        = len(items)

    def create_individual(self):
        return [random.randint(0, 1) for _ in range(self.n)]

    def fitness(self, ind):
        total_w = sum(self.items[i][1] for i in range(self.n) if ind[i])
        total_v = sum(self.items[i][2] for i in range(self.n) if ind[i])
        return total_v if total_w <= self.capacity else 0   # hard penalty

    def crossover(self, p1, p2):
        pt = random.randint(1, self.n - 1)
        return p1[:pt] + p2[pt:]

    def mutate(self, ind):
        return [b if random.random() > self.mutation_rate else 1 - b
                for b in ind]


class KnapsackPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🎒  Knapsack Problem",
            description=(
                "GA selects items to maximise total value without "
                "exceeding the weight capacity."
            )
        )

    def _build_params(self):
        self.e_cap  = self.add_param("Capacity (kg)", "10")
        self.e_pop  = self.add_param("Population",    "60")
        self.e_gens = self.add_param("Generations",   "150")

    def _run(self):
        cap  = float(self.e_cap.get())
        pop  = int(self.e_pop.get())
        gens = int(self.e_gens.get())

        items = DEFAULT_ITEMS
        ga    = KnapsackGA(items, cap, pop_size=pop,
                           generations=gens, mutation_rate=0.03)
        best, value = ga.run()

        chosen = [(items[i][0], items[i][1], items[i][2])
                  for i in range(len(items)) if best[i]]
        total_w = sum(c[1] for c in chosen)

        lines = [
            f"Capacity : {cap} kg",
            f"Items    : {len(items)} available",
            "",
            f"{'Item':<12} {'Weight':>6}  {'Value':>6}",
            "-" * 28,
        ]
        for name, w, v in chosen:
            lines.append(f"{name:<12} {w:>6} kg  ${v:>5}")
        lines += [
            "-" * 28,
            f"{'TOTAL':<12} {total_w:>6} kg  ${value:>5}",
            "",
            f"✓ {len(chosen)} items packed, {cap - total_w:.1f} kg spare.",
        ]
        self.show_output("\n".join(lines))
