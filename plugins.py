import random
from constraints import Job, Vehicle, Problem
from constraints import CapacityConstraint, TimeWindowConstraint, SkillsConstraint, PriorityConstraint


def installation_plugin(n_jobs=8, n_vehicles=3, seed=42):
    """
    Installation services.
    Constraints used: Capacity + TimeWindow
    """
    rng = random.Random(seed)
    jobs = [
        Job(id=f"install_{i}",
            x=rng.uniform(0, 100), y=rng.uniform(0, 100),
            duration=rng.randint(30, 60),
            demand=rng.randint(1, 3),
            time_window=(rng.choice([0, 60, 120, 180]), rng.choice([180, 240, 300, 360])))
        for i in range(1, n_jobs + 1)
    ]
    vehicles = [Vehicle(id=f"van_{v}", capacity=10) for v in range(n_vehicles)]
    constraints = [CapacityConstraint(), TimeWindowConstraint()]
    return Problem(jobs=jobs, vehicles=vehicles), constraints


def healthcare_plugin(n_jobs=8, n_vehicles=3, seed=99):
    """
    Healthcare visits.
    Constraints used: Capacity + TimeWindow + SkillsConstraint + PriorityConstraint

    Two NEW constraint modules added vs installation — core solver untouched.
    """
    rng = random.Random(seed)
    skills_pool = ["basic_care", "wound_care", "IV_therapy"]

    jobs = [
        Job(id=f"patient_{i}",
            x=rng.uniform(0, 100), y=rng.uniform(0, 100),
            duration=rng.randint(20, 45),
            demand=1,
            time_window=(rng.choice([0, 30, 60, 90, 120]), rng.choice([120, 180, 240, 300])),
            required_skill=rng.choice(skills_pool),
            priority=rng.randint(0, 2))
        for i in range(1, n_jobs + 1)
    ]
    cert_sets = [{"basic_care", "wound_care"}, {"basic_care", "IV_therapy"},
                 {"basic_care", "wound_care", "IV_therapy"}]
    vehicles = [
        Vehicle(id=f"nurse_{v}", capacity=8, skills=cert_sets[v % len(cert_sets)])
        for v in range(n_vehicles)
    ]
    constraints = [CapacityConstraint(), TimeWindowConstraint(),
                   SkillsConstraint(), PriorityConstraint()]  # ← 2 new modules
    return Problem(jobs=jobs, vehicles=vehicles), constraints
