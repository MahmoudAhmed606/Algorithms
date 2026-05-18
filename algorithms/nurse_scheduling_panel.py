"""
algorithms/nurse_scheduling_panel.py
Simplified nurse scheduling: assign N nurses to 3 shifts × 7 days.
GA minimises under-staffing and over-work.
"""

import random
from utils.ui_helpers import BasePanel
from algorithms.genetic_base import GeneticAlgorithmBase

DAYS   = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SHIFTS = ["Morning", "Afternoon", "Night"]
MIN_PER_SHIFT = 2   # minimum nurses per shift slot


def decode_schedule(individual, n_nurses, n_days=7, n_shifts=3):
    """individual is a list of 0/1 per (nurse, day, shift) slot."""
    sched = {}
    idx = 0
    for nurse in range(n_nurses):
        sched[nurse] = {}
        for day in range(n_days):
            sched[nurse][day] = []
            for shift in range(n_shifts):
                if individual[idx]:
                    sched[nurse][day].append(shift)
                idx += 1
    return sched


def evaluate(individual, n_nurses, n_days=7, n_shifts=3):
    sched    = decode_schedule(individual, n_nurses, n_days, n_shifts)
    penalty  = 0

    # Coverage: each shift each day needs MIN_PER_SHIFT nurses
    for day in range(n_days):
        for shift in range(n_shifts):
            count = sum(1 for n in range(n_nurses)
                        if shift in sched[n][day])
            if count < MIN_PER_SHIFT:
                penalty += (MIN_PER_SHIFT - count) * 10

    # Fairness: no nurse should work more than 5 shifts/day-slots total
    for nurse in range(n_nurses):
        total = sum(len(sched[nurse][d]) for d in range(n_days))
        if total > 5:
            penalty += (total - 5) * 5

    return -penalty


class NurseGA(GeneticAlgorithmBase):
    def __init__(self, n_nurses, **kw):
        super().__init__(**kw)
        self.n_nurses = n_nurses
        self.length   = n_nurses * 7 * 3

    def create_individual(self):
        return [random.randint(0, 1) for _ in range(self.length)]

    def fitness(self, ind):
        return evaluate(ind, self.n_nurses)

    def crossover(self, p1, p2):
        pt = random.randint(1, self.length - 1)
        return p1[:pt] + p2[pt:]

    def mutate(self, ind):
        return [b if random.random() > self.mutation_rate else 1 - b
                for b in ind]


class NurseSchedulingPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🏥  Nurse Scheduling",
            description=(
                "GA assigns nurses to Morning / Afternoon / Night shifts "
                "across 7 days, minimising coverage gaps and overwork."
            )
        )

    def _build_params(self):
        self.e_nurses = self.add_param("# Nurses",    "5")
        self.e_pop    = self.add_param("Population",  "60")
        self.e_gens   = self.add_param("Generations", "200")

    def _run(self):
        n    = int(self.e_nurses.get())
        pop  = int(self.e_pop.get())
        gens = int(self.e_gens.get())

        if n < 2 or n > 10:
            raise ValueError("Nurses must be between 2 and 10.")

        ga   = NurseGA(n, pop_size=pop, generations=gens, mutation_rate=0.03)
        best, score = ga.run()
        sched = decode_schedule(best, n)

        penalty = -int(score)
        lines   = [
            f"Nurses   : {n}",
            f"Penalty  : {penalty}  (0 = perfect)",
            "",
            f"{'':8}" + "  ".join(f"{d:>9}" for d in DAYS),
            "-" * (8 + 11 * 7),
        ]
        shift_abbr = ["M", "A", "N"]
        for nurse in range(n):
            row = f"Nurse {nurse+1:<2}"
            for day in range(7):
                cell = "".join(shift_abbr[s] for s in sched[nurse][day]) or "-"
                row += f"  {cell:>9}"
            lines.append(row)

        lines += ["",
                  "Legend: M=Morning  A=Afternoon  N=Night",
                  "",
                  "✓ Feasible schedule!" if penalty == 0
                  else f"✗ Penalty {penalty} — try more nurses or generations."]
        self.show_output("\n".join(lines))
