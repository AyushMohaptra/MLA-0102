import heapq
from dataclasses import dataclass, field

HOSPITAL_GRAPH = {
    "Pharmacy": [("Corridor_A", 20), ("Corridor_B", 25)],
    "Corridor_A": [("Pharmacy", 20), ("Elevator_1", 15), ("Corridor_C", 25)],
    "Corridor_B": [("Pharmacy", 25), ("Stair_Ramp", 30), ("Elevator_2", 20)],
    "Elevator_1": [("Corridor_A", 15), ("Ward_2F", 25)],
    "Elevator_2": [("Corridor_B", 20), ("Ward_2F", 22)],
    "Stair_Ramp": [("Corridor_B", 30), ("Corridor_C", 20)],
    "Corridor_C": [("Corridor_A", 25), ("Stair_Ramp", 20), ("ICU_2F", 30), ("Ward_2F", 20)],
    "Ward_2F": [("Elevator_1", 25), ("Elevator_2", 22), ("Corridor_C", 20), ("ICU_2F", 15)],
    "ICU_2F": [("Ward_2F", 15), ("Corridor_C", 30)],
}

HEURISTIC = {
    "Pharmacy": 55, "Corridor_A": 38, "Corridor_B": 42,
    "Elevator_1": 25, "Elevator_2": 22, "Stair_Ramp": 32,
    "Corridor_C": 20, "Ward_2F": 0, "ICU_2F": 0,
}

@dataclass
class AgentBeliefState:
    location: str = "Pharmacy"
    battery_pct: float = 100.0
    blocked_edges: set = field(default_factory=set)
    elevator_delay: int = 0
    safety_events: int = 0

def astar_search(graph, start, goal, blocked_edges, elevator_delay=0):
    pq = [(HEURISTIC.get(start, 0), 0, start, [start])]
    visited = set()
    while pq:
        f_cost, g_cost, node, path = heapq.heappop(pq)
        if node == goal:
            return path, g_cost
        if node in visited:
            continue
        visited.add(node)
        for nxt, edge_cost in graph.get(node, []):
            if (node, nxt) in blocked_edges or (nxt, node) in blocked_edges:
                continue
            step_cost = edge_cost + (elevator_delay if "Elevator" in nxt else 0)
            if nxt not in visited:
                new_g = g_cost + step_cost
                heapq.heappush(pq, (new_g + HEURISTIC.get(nxt, 0), new_g, nxt, path + [nxt]))
    return None, float("inf")

def compute_utility(travel_time, deadline, safety_events, energy_pct, priority="routine"):
    on_time = 1.0 if travel_time <= deadline else max(0.0, 1.0 - (travel_time - deadline) / 60.0)
    time_score = max(0.0, 1.0 - travel_time / 120.0)
    safety_score = max(0.0, 1.0 - 0.35 * safety_events)
    energy_score = max(0.0, 1.0 - energy_pct / 20.0)
    w_t, w_s, w_e, w_q = (0.40, 0.35, 0.05, 0.20) if priority == "urgent" else (0.25, 0.40, 0.15, 0.20)
    return round(100.0 * (w_t * time_score + w_s * safety_score + w_e * energy_score + w_q * on_time), 2)
