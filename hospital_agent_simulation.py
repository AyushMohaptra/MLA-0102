
import heapq
from dataclasses import dataclass, field


# Hospital floor graph: adjacency list with edge travel times (seconds)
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

# Admissible straight-line estimate (seconds) to 2nd floor destinations
HEURISTIC = {
    "Pharmacy": 55,
    "Corridor_A": 38,
    "Corridor_B": 42,
    "Elevator_1": 25,
    "Elevator_2": 22,
    "Stair_Ramp": 32,
    "Corridor_C": 20,
    "Ward_2F": 0,
    "ICU_2F": 0,
}


@dataclass
class AgentBeliefState:
    location: str = "Pharmacy"
    battery_pct: float = 100.0
    blocked_edges: set = field(default_factory=set)
    elevator_delay: int = 0
    safety_events: int = 0


def astar_search(graph, start, goal, blocked_edges, elevator_delay=0):
    """Find minimum expected-cost path using A* while avoiding blocked edges."""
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
                new_f = new_g + HEURISTIC.get(nxt, 0)
                heapq.heappush(pq, (new_f, new_g, nxt, path + [nxt]))

    return None, float("inf")


def compute_utility(travel_time, deadline, safety_events, energy_pct, priority="routine"):
    """Compute weighted composite utility score U in [0, 100]."""
    on_time = 1.0 if travel_time <= deadline else max(0.0, 1.0 - (travel_time - deadline) / 60.0)
    time_score = max(0.0, 1.0 - travel_time / 120.0)
    safety_score = max(0.0, 1.0 - 0.35 * safety_events)
    energy_score = max(0.0, 1.0 - energy_pct / 20.0)

    if priority == "urgent":
        w_t, w_s, w_e, w_q = 0.40, 0.35, 0.05, 0.20
    else:
        w_t, w_s, w_e, w_q = 0.25, 0.40, 0.15, 0.20

    utility = 100.0 * (w_t * time_score + w_s * safety_score + w_e * energy_score + w_q * on_time)
    return round(utility, 2)


class HospitalDeliveryAgent:
    def __init__(self, graph):
        self.graph = graph
        self.state = AgentBeliefState()

    def update_percepts(self, blocked_edges=None, elevator_delay=0):
        """Update internal belief state from sensor/Wi-Fi percepts."""
        if blocked_edges:
            self.state.blocked_edges.update(blocked_edges)
        self.state.elevator_delay = elevator_delay

    def plan_and_execute(self, case_name, start, goal, deadline, priority="routine"):
        self.state.location = start
        path, travel_time = astar_search(
            self.graph, start, goal, self.state.blocked_edges, self.state.elevator_delay
        )
        if path is None:
            return {"case": case_name, "status": "FAILED - NO PATH", "path": [], "time": float("inf")}

        energy_rate = 0.10 if priority == "urgent" else 0.08
        energy_used = round(travel_time * energy_rate, 2)
        self.state.battery_pct = round(max(0.0, self.state.battery_pct - energy_used), 2)
        self.state.location = goal

        utility = compute_utility(
            travel_time, deadline, self.state.safety_events, energy_used, priority
        )
        on_time = travel_time <= deadline
        status = "COMPLETED ON-TIME" if on_time else "COMPLETED LATE"

        return {
            "case": case_name,
            "priority": priority.upper(),
            "start": start,
            "goal": goal,
            "path": path,
            "time": travel_time,
            "deadline": deadline,
            "energy": energy_used,
            "battery_left": self.state.battery_pct,
            "safety_events": self.state.safety_events,
            "utility": utility,
            "status": status,
        }


def print_report(result):
    print(f"\n[{result['case']}] (Priority: {result['priority']})")
    print(f"  Route        : {' -> '.join(result['path'])}")
    print(f"  Travel Time  : {result['time']} s (Deadline: {result['deadline']} s)")
    print(f"  Energy Used  : {result['energy']}% (Battery Left: {result['battery_left']}%)")
    print(f"  Safety Events: {result['safety_events']}")
    print(f"  Utility (U)  : {result['utility']}")
    print(f"  Status       : {result['status']}")


def main():
    print("=" * 72)
    print("  HOSPITAL AUTONOMOUS DELIVERY AGENT - SIMULATION RUN (A* + UTILITY)")
    print("=" * 72)

    results = []

    agent1 = HospitalDeliveryAgent(HOSPITAL_GRAPH)
    r1 = agent1.plan_and_execute("Case 1: Normal Operation", "Pharmacy", "Ward_2F", deadline=90, priority="routine")
    print_report(r1)
    results.append(r1)

 
    agent2 = HospitalDeliveryAgent(HOSPITAL_GRAPH)
    agent2.update_percepts(blocked_edges={("Corridor_A", "Elevator_1")}, elevator_delay=25)
    r2 = agent2.plan_and_execute("Case 2: Unexpected Obstacle", "Pharmacy", "Ward_2F", deadline=90, priority="routine")
    print_report(r2)
    results.append(r2)


    agent3 = HospitalDeliveryAgent(HOSPITAL_GRAPH)
    agent3.update_percepts(blocked_edges={("Corridor_A", "Elevator_1")}, elevator_delay=10)
    r3 = agent3.plan_and_execute("Case 3: Urgent Delivery", "Pharmacy", "ICU_2F", deadline=80, priority="urgent")
    print_report(r3)
    results.append(r3)

    
    agent4 = HospitalDeliveryAgent(HOSPITAL_GRAPH)
    agent4.update_percepts(
        blocked_edges={("Corridor_A", "Elevator_1"), ("Corridor_A", "Corridor_C")},
        elevator_delay=5,
    )
    r4 = agent4.plan_and_execute("Case 4: Dual Blockage", "Pharmacy", "Ward_2F", deadline=90, priority="routine")
    print_report(r4)
    results.append(r4)

    agent5 = HospitalDeliveryAgent(HOSPITAL_GRAPH)
    agent5.update_percepts(blocked_edges=set(), elevator_delay=40)
    r5 = agent5.plan_and_execute("Case 5: Elevator Congestion", "Pharmacy", "Ward_2F", deadline=80, priority="urgent")
    print_report(r5)
    results.append(r5)

  
    assert r1["time"] == 60 and r1["status"] == "COMPLETED ON-TIME"
    assert ("Corridor_A", "Elevator_1") not in zip(r2["path"], r2["path"][1:])
    assert r3["goal"] == "ICU_2F" and r3["time"] <= r3["deadline"]
    assert "Corridor_B" in r4["path"] and r4["status"] == "COMPLETED ON-TIME"
    assert "Elevator_1" not in r5["path"] and r5["time"] <= r5["deadline"]

    print("\n" + "=" * 72)
    print("  ALL 5 SCENARIOS PASSED SELF-CHECK (0 SAFETY VIOLATIONS)")
    print("=" * 72)


if __name__ == "__main__":
    main()
