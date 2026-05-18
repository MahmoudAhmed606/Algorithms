"""
algorithms/feature_selection_panel.py
GA-based feature selection demo.
A synthetic dataset with n_features is created; each GA individual is a
binary mask choosing a subset.  Fitness = accuracy of a 1-NN classifier
on a held-out split, penalised by the fraction of features selected.
"""

import random
from utils.ui_helpers import BasePanel
from algorithms.genetic_base import GeneticAlgorithmBase


# ── Tiny k-NN (no sklearn needed) ───────────────────────────────────────────
def euclidean(a, b, mask):
    return sum((a[i] - b[i]) ** 2 for i in range(len(a)) if mask[i]) ** 0.5


def knn_accuracy(train_X, train_y, test_X, test_y, mask):
    if sum(mask) == 0:
        return 0.0
    correct = 0
    for tx, ty in zip(test_X, test_y):
        dists  = [(euclidean(tx, rx, mask), ry) for rx, ry in zip(train_X, train_y)]
        pred   = min(dists, key=lambda x: x[0])[1]
        correct += int(pred == ty)
    return correct / len(test_y)


# ── Synthetic dataset ────────────────────────────────────────────────────────
def make_dataset(n_samples=80, n_features=12, n_classes=3, seed=42):
    random.seed(seed)
    # First 4 features are informative; rest are noise
    X, y = [], []
    for _ in range(n_samples):
        cls = random.randint(0, n_classes - 1)
        row = [random.gauss(cls * 2, 1) for _ in range(4)]       # informative
        row += [random.gauss(0, 3) for _ in range(n_features - 4)]  # noise
        X.append(row)
        y.append(cls)
    split = int(0.75 * n_samples)
    return X[:split], y[:split], X[split:], y[split:], n_features


class FeatureSelectionGA(GeneticAlgorithmBase):
    def __init__(self, train_X, train_y, test_X, test_y, n_features, **kw):
        super().__init__(**kw)
        self.train_X, self.train_y = train_X, train_y
        self.test_X,  self.test_y  = test_X,  test_y
        self.n_features = n_features

    def create_individual(self):
        return [random.randint(0, 1) for _ in range(self.n_features)]

    def fitness(self, ind):
        acc   = knn_accuracy(self.train_X, self.train_y,
                             self.test_X,  self.test_y, ind)
        ratio = sum(ind) / self.n_features   # penalise using many features
        return acc - 0.1 * ratio

    def crossover(self, p1, p2):
        pt = random.randint(1, self.n_features - 1)
        return p1[:pt] + p2[pt:]

    def mutate(self, ind):
        return [b if random.random() > self.mutation_rate else 1 - b
                for b in ind]


class FeatureSelectionPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🔬  Feature Selection (GA)",
            description=(
                "Evolves a binary feature mask to maximise 1-NN accuracy "
                "on a synthetic dataset while minimising the number of "
                "features selected."
            )
        )

    def _build_params(self):
        self.e_features = self.add_param("# Features",      "12")
        self.e_samples  = self.add_param("# Samples",       "80")
        self.e_pop      = self.add_param("Population size", "30")
        self.e_gens     = self.add_param("Generations",     "60")
        self.e_mut      = self.add_param("Mutation rate",   "0.05")

    def _run(self):
        n_feat  = int(self.e_features.get())
        n_samp  = int(self.e_samples.get())
        pop     = int(self.e_pop.get())
        gens    = int(self.e_gens.get())
        mut     = float(self.e_mut.get())

        trX, trY, teX, teY, nf = make_dataset(n_samp, n_feat)

        # Baseline: use all features
        base_acc = knn_accuracy(trX, trY, teX, teY, [1] * nf)

        ga   = FeatureSelectionGA(trX, trY, teX, teY, nf,
                                  pop_size=pop, generations=gens,
                                  mutation_rate=mut)
        best, _ = ga.run()
        selected = [i + 1 for i, b in enumerate(best) if b]
        ga_acc   = knn_accuracy(trX, trY, teX, teY, best)

        lines = [
            f"Dataset     : {n_samp} samples, {nf} features",
            f"             (features 1-4 informative, rest noise)",
            "",
            f"Baseline    : all {nf} features → accuracy {base_acc:.2%}",
            "",
            f"GA selected : {len(selected)} / {nf} features",
            f"Features    : {selected}",
            f"GA accuracy : {ga_acc:.2%}",
            "",
            "✓ GA found fewer features with similar/better accuracy!"
            if ga_acc >= base_acc - 0.05
            else "→ Try more generations for a better result.",
        ]
        self.show_output("\n".join(lines))
