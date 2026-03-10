from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional
import numpy as np


# ── Domain Model ──────────────────────────────────────────────────────────────

@dataclass
class Job:
    id: str
    x: float
    y: float
    duration: int = 30
    demand: int = 1
    time_window: Optional[tuple] = None
    required_skill: Optional[str] = None
    priority: int = 0
    sla_risk: float = 0.0

@dataclass
class Vehicle:
    id: str
    capacity: int = 10
    skills: set = field(default_factory=set)

@dataclass
class Problem:
    jobs: list
    vehicles: list
    depot: tuple = (50, 50)

    def dist(self, ax, ay, bx, by) -> int:
        return int(np.hypot(ax - bx, ay - by))


# ── Constraint Module Interface ───────────────────────────────────────────────

class ConstraintModule(ABC):
    @abstractmethod
    def register(self, routing, manager, problem, transit_idx):
        ...
    @property
    def name(self): return self.__class__.__name__


# ── Constraint Modules ────────────────────────────────────────────────────────

class CapacityConstraint(ConstraintModule):
    def register(self, routing, manager, problem, transit_idx):
        def demand_cb(idx):
            node = manager.IndexToNode(idx)
            if node == 0: return 0
            return problem.jobs[node - 1].demand

        d_idx = routing.RegisterUnaryTransitCallback(demand_cb)
        routing.AddDimensionWithVehicleCapacity(
            d_idx, 0, [v.capacity for v in problem.vehicles], True, "Capacity"
        )

class TimeWindowConstraint(ConstraintModule):
    def register(self, routing, manager, problem, transit_idx):
        locs = [(problem.depot[0], problem.depot[1])] + [(j.x, j.y) for j in problem.jobs]

        def time_cb(from_idx, to_idx):
            i, j = manager.IndexToNode(from_idx), manager.IndexToNode(to_idx)
            service = 0 if i == 0 else problem.jobs[i-1].duration
            return problem.dist(locs[i][0], locs[i][1], locs[j][0], locs[j][1]) + service

        t_idx = routing.RegisterTransitCallback(time_cb)
        routing.AddDimension(t_idx, 60, 480, False, "Time")
        time_dim = routing.GetDimensionOrDie("Time")

        for i, job in enumerate(problem.jobs):
            if job.time_window:
                idx = manager.NodeToIndex(i + 1)
                time_dim.CumulVar(idx).SetRange(job.time_window[0], job.time_window[1])

        for v in range(len(problem.vehicles)):
            routing.AddVariableMinimizedByFinalizer(time_dim.CumulVar(routing.End(v)))

class SkillsConstraint(ConstraintModule):
    def register(self, routing, manager, problem, transit_idx):
        for i, job in enumerate(problem.jobs):
            if not job.required_skill:
                continue
            forbidden = [
                int(vi) for vi, v in enumerate(problem.vehicles)
                if job.required_skill not in v.skills
            ]
            idx = manager.NodeToIndex(i + 1)
            for fv in forbidden:
                routing.solver().Add(
                    routing.VehicleVar(idx) != fv
                )




class PriorityConstraint(ConstraintModule):
    def register(self, routing, manager, problem, transit_idx):
        for i, job in enumerate(problem.jobs):
            penalty = 10_000 * (1 + job.priority)
            routing.AddDisjunction([manager.NodeToIndex(i + 1)], penalty)
