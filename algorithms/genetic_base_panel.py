"""
algorithms/genetic_base_panel.py
Panel that demonstrates GeneticAlgorithmBase on a simple OneMax problem:
maximise the number of 1-bits in a binary string.
"""

from utils.ui_helpers import BasePanel, SUBTEXT
from algorithms.genetic_base import GeneticAlgorithmBase
import random


class OneMaxGA(GeneticAlgorithmBase):
    """Solve the OneMax problem: find a bit-string of all 1s."""

    def __init__(self, length, **kwargs):
        super().__init__(**kwargs)
        self.length = length

    def create_individual(self):
        return [random.randint(0, 1) for _ in range(self.length)]

    def fitness(self, ind):
        return sum(ind)                         # count of 1-bits

    def crossover(self, p1, p2):
        point = random.randint(1, self.length - 1)
        return p1[:point] + p2[point:]

    def mutate(self, ind):
        return [bit if random.random() > self.mutation_rate
                else 1 - bit for bit in ind]


class GeneticBasePanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🧬  Genetic Algorithm Base",
            description=(
                "Demonstrates the reusable GeneticAlgorithmBase on the "
                "OneMax problem: evolve a binary string so all bits are 1."
            )
        )

    def _build_params(self):
        self.e_length   = self.add_param("String length",   "20")
        self.e_pop      = self.add_param("Population size", "50")
        self.e_gens     = self.add_param("Generations",     "100")
        self.e_mut      = self.add_param("Mutation rate",   "0.01")

    def _run(self):
        length  = int(self.e_length.get())
        pop     = int(self.e_pop.get())
        gens    = int(self.e_gens.get())
        mut     = float(self.e_mut.get())

        ga = OneMaxGA(length=length, pop_size=pop,
                      generations=gens, mutation_rate=mut)
        best, score = ga.run()

        bits  = "".join(str(b) for b in best)
        lines = [
            f"Problem  : OneMax (maximise 1-bits in length-{length} string)",
            f"Settings : pop={pop}  gens={gens}  mut={mut}",
            "",
            f"Best individual : {bits}",
            f"Fitness (1s)    : {score} / {length}",
            "",
            "✓ Perfect solution!" if score == length
            else f"✗ Missed {length - score} bit(s) — try more generations.",
        ]
        self.show_output("\n".join(lines))
