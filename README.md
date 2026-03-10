# FieldGenius — Pluggable Planning Platform Demo

A minimal working demonstration of a **generic, extensible field service planning engine**
built on top of Google OR-Tools.

---

## What This Demo Shows

The core idea is simple:

> The same solver handles multiple industries by swapping **constraint modules** and **plugins**.
> The core solver is **never modified**.

Two industries are implemented side by side:

| | Installation Services | Healthcare Visits |
|---|---|---|
| Plugin | `installation_plugin()` | `healthcare_plugin()` |
| Capacity | ✅ | ✅ |
| Time Windows | ✅ | ✅ |
| Skills & Certifications | ❌ not needed | 🆕 **added** |
| Job Priority | ❌ not needed | 🆕 **added** |
| Core solver | identical | identical |

Healthcare introduces two **new constraint modules** (`SkillsConstraint`, `PriorityConstraint`)
without touching `core_solver.py` at all.
This is the pluggable architecture in action.

---

## Architecture (5 Layers)

```
Industry / ERP Data
        ↓
[ Layer 1 — Plugin ]
  Translates industry data → generic Problem object
  One plugin per industry (installation, healthcare, logistics, ...)

        ↓
[ Layer 2 — Intelligence ]  (not active in this minimal demo)
  ML enrichers: duration prediction, SLA risk scoring, ...

        ↓
[ Layer 3 — Constraint Modules ]
  Self-contained modules, selected per industry:
  • CapacityConstraint
  • TimeWindowConstraint
  • SkillsConstraint      ← only active for healthcare
  • PriorityConstraint    ← only active for healthcare

        ↓
[ Layer 4 — Core Solver ]   ← core_solver.py, NEVER changes
  OR-Tools: constructive heuristic + local search
  Receives Problem + active constraint modules → returns routes

        ↓
[ Layer 5 — State Store ]   (not active in this minimal demo)
  Frozen/flexible zones, incremental re-planning, history for ML
```

---

## Project Structure

```
fieldgenius_minimal/
├── app.py            ← Streamlit UI
├── constraints.py    ← Domain model + all constraint modules
├── plugins.py        ← Industry plugins (installation, healthcare)
├── core_solver.py    ← OR-Tools solver (never changes)
├── requirements.txt
└── Dockerfile
```

---

## How to Run

### Option A — Local (venv)

```bash
cd fieldgenius_minimal

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Open **http://localhost:8501**

### Option B — Docker

```bash
cd fieldgenius_minimal
docker build -t fieldgenius .
docker run -p 8501:8501 fieldgenius
```

Open **http://localhost:8501**

---

## How to Use the UI

1. Select **Industry** in the sidebar (Installation or Healthcare)
2. Adjust number of jobs and vehicles
3. Click **Run Solver**
4. See:
   - Metrics: total distance, active routes, dropped jobs, solve time
   - Map: optimised routes per vehicle
   - Architecture table: which constraint modules are active and which are new

---

## How to Add a New Industry

1. Create a new function in `plugins.py`:

```python
def logistics_plugin(n_jobs=8, n_vehicles=3):
    jobs = [...]      # map your data to Job objects
    vehicles = [...]  # map your data to Vehicle objects
    constraints = [
        CapacityConstraint(),
        PickupDeliveryConstraint(),   # reuse existing or add new
    ]
    return Problem(jobs=jobs, vehicles=vehicles), constraints
```

2. Add it to `app.py` sidebar options.
3. Done. `core_solver.py` is never touched.

---

## Key Design Decisions

**Why keep the core solver unchanged?**
OR-Tools is a mature, battle-tested engine. The goal is to express richer problems
to it, not replace it. All extensibility happens above the solver layer.

**Why constraint modules instead of one big solver?**
Each module is self-contained, testable, and reusable across industries.
Adding a constraint for one industry does not risk breaking another.

**Why plugins?**
Real-world ERP systems have different data schemas. The plugin is the only place
that knows about the industry's data format. Below the plugin, everything is generic.
