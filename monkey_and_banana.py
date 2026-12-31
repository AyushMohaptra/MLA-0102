from collections import deque
positions = ["door", "window", "middle"]
start = ("door", "window", "on_floor", False)
queue = deque([(start, [])])
visited = {start}
solution = None
while queue:
    (monkey, box, height, has_banana), actions = queue.popleft()
    if has_banana:
        solution = actions
        break
    moves = []
    if height == "on_floor":
        for p in positions:
            if p != monkey:
                moves.append(((p, box, "on_floor", False), f"Walk from {monkey} to {p}"))
        if monkey == box:
            for p in positions:
                if p != box:
                    moves.append(((p, p, "on_floor", False), f"Push box from {box} to {p}"))
            moves.append(((monkey, box, "on_box", False), "Climb on the box"))
    elif monkey == "middle" and box == "middle" and not has_banana:
        moves.append(((monkey, box, "on_box", True), "Grasp the bananas"))
    for next_state, action in moves:
        if next_state not in visited:
            visited.add(next_state)
            queue.append((next_state, actions + [action]))
for i, step in enumerate(solution, 1):
    print(f"Step {i}: {step}")
