"""
algorithms/pso_panel.py
Particle Swarm Optimisation on classic benchmark functions
(Sphere, Rastrigin, Rosenbrock).
Shows a convergence curve via Matplotlib.
"""

import random
import math
import tkinter as tk
from utils.ui_helpers import BasePanel, BG, TEXT

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


# ── Benchmark functions ──────────────────────────────────────────────────────
def sphere(x):
    return sum(xi ** 2 for xi in x)

def rastrigin(x):
    n = len(x)
    return 10 * n + sum(xi**2 - 10 * math.cos(2 * math.pi * xi) for xi in x)

def rosenbrock(x):
    return sum(100 * (x[i+1] - x[i]**2)**2 + (1 - x[i])**2
               for i in range(len(x) - 1))

FUNCTIONS = {
    "Sphere":     (sphere,     -5.12, 5.12,  0.0),
    "Rastrigin":  (rastrigin,  -5.12, 5.12,  0.0),
    "Rosenbrock": (rosenbrock, -2.0,  2.0,   0.0),
}


class PSO:
    """Standard PSO with inertia weight."""

    def __init__(self, func, dims, lo, hi,
                 n_particles=30, iterations=100,
                 w=0.7, c1=1.5, c2=1.5):
        self.func       = func
        self.dims       = dims
        self.lo, self.hi = lo, hi
        self.n          = n_particles
        self.iters      = iterations
        self.w, self.c1, self.c2 = w, c1, c2

    def run(self):
        # Initialise
        pos = [[random.uniform(self.lo, self.hi) for _ in range(self.dims)]
               for _ in range(self.n)]
        vel = [[random.uniform(-1, 1) for _ in range(self.dims)]
               for _ in range(self.n)]

        pbest     = [p[:] for p in pos]
        pbest_val = [self.func(p) for p in pos]

        gbest_idx = pbest_val.index(min(pbest_val))
        gbest     = pbest[gbest_idx][:]
        gbest_val = pbest_val[gbest_idx]

        history = [gbest_val]

        for _ in range(self.iters):
            for i in range(self.n):
                for d in range(self.dims):
                    r1, r2 = random.random(), random.random()
                    vel[i][d] = (self.w * vel[i][d]
                                 + self.c1 * r1 * (pbest[i][d] - pos[i][d])
                                 + self.c2 * r2 * (gbest[d] - pos[i][d]))
                    pos[i][d] = max(self.lo, min(self.hi,
                                                  pos[i][d] + vel[i][d]))

                val = self.func(pos[i])
                if val < pbest_val[i]:
                    pbest[i]     = pos[i][:]
                    pbest_val[i] = val
                    if val < gbest_val:
                        gbest     = pos[i][:]
                        gbest_val = val

            history.append(gbest_val)

        return gbest, gbest_val, history


class PSOPanel(BasePanel):
    def __init__(self, parent):
        super().__init__(
            parent,
            title="🐦  Particle Swarm Optimisation",
            description="PSO minimises a benchmark function. Watch the swarm converge."
        )

    def _build_params(self):
        import tkinter as tk
        from utils.ui_helpers import SURFACE, TEXT
        # Function selector
        row = tk.Frame(self.params_frame, bg="#1e1e2e")
        row.pack(fill=tk.X, pady=3)
        tk.Label(row, text="Function", bg="#1e1e2e", fg=TEXT,
                 font=("Courier", 9), width=18, anchor="w").pack(side=tk.LEFT)
        self.func_var = tk.StringVar(value="Rastrigin")
        menu = tk.OptionMenu(row, self.func_var, *FUNCTIONS.keys())
        menu.configure(bg="#313244", fg=TEXT, activebackground="#313244",
                       relief=tk.FLAT, font=("Courier", 9))
        menu["menu"].configure(bg="#313244", fg=TEXT)
        menu.pack(side=tk.LEFT)

        self.e_dims    = self.add_param("Dimensions",    "5")
        self.e_parts   = self.add_param("Particles",     "30")
        self.e_iters   = self.add_param("Iterations",    "150")

    def _run(self):
        fname   = self.func_var.get()
        dims    = int(self.e_dims.get())
        parts   = int(self.e_parts.get())
        iters   = int(self.e_iters.get())

        func, lo, hi, optimum = FUNCTIONS[fname]
        pso = PSO(func, dims, lo, hi, n_particles=parts, iterations=iters)
        best_pos, best_val, history = pso.run()

        pos_str = ", ".join(f"{v:.4f}" for v in best_pos[:5])
        if dims > 5:
            pos_str += ", ..."

        lines = [
            f"Function  : {fname}",
            f"Dims      : {dims}  |  Particles : {parts}  |  Iters : {iters}",
            f"Known opt : {optimum}",
            "",
            f"Best value    : {best_val:.6f}",
            f"Best position : [{pos_str}]",
            f"Gap from opt  : {abs(best_val - optimum):.6f}",
        ]
        self.show_output("\n".join(lines))
        self._draw_convergence(history, fname)

    def _draw_convergence(self, history, fname):
        for w in self.viz_frame.winfo_children():
            w.destroy()

        if not HAS_MPL:
            tk.Label(self.viz_frame, text="Install matplotlib for convergence plot.",
                     bg=BG, fg=TEXT).pack()
            return

        fig = Figure(figsize=(5, 2.8), facecolor="#1e1e2e")
        ax  = fig.add_subplot(111, facecolor="#181825")
        ax.plot(history, color="#cba6f7", linewidth=1.5)
        ax.set_xlabel("Iteration", color="#6c7086", fontsize=8)
        ax.set_ylabel("Best value", color="#6c7086", fontsize=8)
        ax.set_title(f"{fname} Convergence", color="#cdd6f4", fontsize=9)
        ax.tick_params(colors="#6c7086")
        for sp in ax.spines.values(): sp.set_edgecolor("#313244")
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.viz_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
