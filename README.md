# Optimization Algorithms Demo

A beginner-friendly desktop app built with Python + Tkinter that lets you
interactively run and visualise classic optimization algorithms.

## Algorithms included

| Algorithm | Approach | Visualisation |
|-----------|----------|---------------|
| Genetic Algorithm Base | OneMax demo | text |
| Feature Selection | GA + 1-NN | text |
| TSP | GA + 2-opt | route map |
| Knapsack | GA | text table |
| Graph Coloring | GA | colored graph |
| N-Queens | GA (permutation) | chess board |
| VRP | GA | route map |
| Nurse Scheduling | GA | shift grid |
| PSO | Particle Swarm | convergence plot |

## Setup

```bash
# 1. Clone / unzip the project
cd optimization_demo

# 2. (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

**Python 3.8+** is required. Tkinter comes bundled with standard Python
installers. If it is missing on Linux run:

```bash
sudo apt-get install python3-tk
```

## Project layout

```
optimization_demo/
├── app.py                        # Entry point – builds the main window
├── requirements.txt
├── README.md
├── utils/
│   └── ui_helpers.py             # Shared palette, BasePanel, helpers
└── algorithms/
    ├── genetic_base.py           # Reusable GeneticAlgorithmBase class
    ├── genetic_base_panel.py     # OneMax demo panel
    ├── feature_selection_panel.py
    ├── tsp_panel.py
    ├── knapsack_panel.py
    ├── graph_coloring_panel.py
    ├── nqueens_panel.py
    ├── vrp_panel.py
    ├── nurse_scheduling_panel.py
    └── pso_panel.py
```

## Extending the app

1. Create `algorithms/my_algo_panel.py` with a class that inherits `BasePanel`.
2. Override `_build_params()` to add input fields and `_run()` to run your
   algorithm and call `self.show_output(...)`.
3. Add your panel to the `ALGORITHMS` list in `app.py`.

No other changes needed.
