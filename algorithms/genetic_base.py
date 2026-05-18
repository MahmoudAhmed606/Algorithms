"""
algorithms/genetic_base.py
A reusable Genetic Algorithm base class.
Subclasses implement: create_individual, fitness, crossover, mutate.
"""

import random


class GeneticAlgorithmBase:
    """
    Generic GA skeleton.
    Override the four abstract methods to solve any problem.
    """

    def __init__(self, pop_size=50, generations=100, mutation_rate=0.01):
        self.pop_size      = pop_size
        self.generations   = generations
        self.mutation_rate = mutation_rate

    # ── Abstract interface ───────────────────────────────────────────────
    def create_individual(self):
        raise NotImplementedError

    def fitness(self, individual):
        raise NotImplementedError

    def crossover(self, p1, p2):
        raise NotImplementedError

    def mutate(self, individual):
        raise NotImplementedError

    # ── Tournament selection ─────────────────────────────────────────────
    def select(self, population):
        k = max(2, len(population) // 10)
        tournament = random.sample(population, k)
        return max(tournament, key=self.fitness)

    # ── Main loop ────────────────────────────────────────────────────────
    def run(self):
        population = [self.create_individual() for _ in range(self.pop_size)]
        best = max(population, key=self.fitness)

        for _ in range(self.generations):
            new_pop = []
            while len(new_pop) < self.pop_size:
                p1 = self.select(population)
                p2 = self.select(population)
                child = self.mutate(self.crossover(p1, p2))
                new_pop.append(child)
            population = new_pop
            candidate = max(population, key=self.fitness)
            if self.fitness(candidate) > self.fitness(best):
                best = candidate

        return best, self.fitness(best)
