from collections import deque


def water_jug(cx, cy, target):
    q = deque([((0, 0), [(0, 0)])])
    seen = {(0, 0)}

    while q:
        (x, y), path = q.popleft()
        if x == target or y == target:
            return path
        moves = [
            (cx, y),
            (x, cy),
            (0, y),
            (x, 0),
            (x - min(x, cy - y), y + min(x, cy - y)),
            (x + min(y, cx - x), y - min(y, cx - x)),
        ]
        for m in moves:
            if m not in seen:
                seen.add(m)
                q.append((m, path + [m]))
    return None


print(water_jug(4, 3, 2))
