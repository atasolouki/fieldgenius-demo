"""
Core Solver — never changes regardless of industry or constraints.
Receives a Problem + list of ConstraintModules, returns routes.
"""
import time
from ortools.constraint_solver import routing_enums_pb2, pywrapcp


def solve(problem, active_constraints):
    t0 = time.time()
    locs = [(problem.depot[0], problem.depot[1])] + [(j.x, j.y) for j in problem.jobs]
    n_locs = len(locs)
    n_vehicles = len(problem.vehicles)

    manager = pywrapcp.RoutingIndexManager(n_locs, n_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    def dist(a, b):
        return problem.dist(locs[a][0], locs[a][1], locs[b][0], locs[b][1])

    transit_idx = routing.RegisterTransitCallback(
        lambda i, j: dist(manager.IndexToNode(i), manager.IndexToNode(j))
    )
    routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

    # Default drop penalty (overridden by PriorityConstraint if active)
    has_priority = any(c.name == "PriorityConstraint" for c in active_constraints)
    if not has_priority:
        for i in range(len(problem.jobs)):
            routing.AddDisjunction([manager.NodeToIndex(i + 1)], 10_000)

    for module in active_constraints:
        module.register(routing, manager, problem, transit_idx)

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.seconds = 5

    assignment = routing.SolveWithParameters(params)
    elapsed = (time.time() - t0) * 1000

    if not assignment:
        return {"routes": [], "dropped": [j.id for j in problem.jobs],
                "total_dist": 0, "solve_ms": elapsed, "feasible": False}

    routes, served, total = [], set(), 0
    for v in range(n_vehicles):
        path, dist_v = [], 0
        idx = routing.Start(v)
        while not routing.IsEnd(idx):
            node = manager.IndexToNode(idx)
            served.add(node)
            path.append(node)
            nxt = assignment.Value(routing.NextVar(idx))
            dist_v += dist(node, manager.IndexToNode(nxt))
            idx = nxt
        path.append(0)
        total += dist_v
        if len(path) > 2:
            routes.append({"vehicle": problem.vehicles[v].id,
                           "path": path, "dist": dist_v})

    dropped = [j.id for j in problem.jobs
               if (problem.jobs.index(j) + 1) not in served]
    return {"routes": routes, "dropped": dropped,
            "total_dist": total, "solve_ms": elapsed, "feasible": True}
