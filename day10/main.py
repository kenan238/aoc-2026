from collections import deque
import heapq

with open("input.txt", "r") as f:
    zones = f.read().strip().replace("\r\n", "\n").split('\n\n')
    regions = [zone.split('\n') for zone in zones]

DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]

oob = lambda x, y, reg: x < 0 or y < 0 or x >= len(reg[0]) or y >= len(reg)

def bfs(start, region):
    queue = deque([(*start, 0)])
    seen = {start}
    while queue:
        x, y, dist = queue.popleft()
        if region[y][x] == 'S':
            return dist

        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in seen and not oob(nx, ny, region) and region[ny][nx] != '#':
                seen.add((nx, ny))
                queue.append((nx, ny, dist + 1))

def find_cells(region, predicate):
    return [(x, y) for y, line in enumerate(region) for x, cell in enumerate(line) if predicate(cell)]

manhattan_distance = lambda x1, y1, x2, y2: abs(x2 - x1) + abs(y2 - y1)
closest_goal_memo = {}
def closest_goal(x, y, goals):
    if (x, y) in closest_goal_memo:
        return closest_goal_memo[(x, y)]

    best = float('inf')
    for x1, y1 in goals:
        d = manhattan_distance(x, y, x1, y1)
        if best > d:
            best = d

    closest_goal_memo[(x, y)] = best
    return best

total = 1
for region in regions:
    bots = find_cells(region, lambda x: x == '@')
    region_sum = sum(bfs(bot, region) for bot in bots)
    total *= region_sum

print('Part 1', total)

import heapq

def heuristic_search(positions, goals, region):
    start = frozenset(positions)
    visited = set()

    start_h = max(closest_goal(x, y, goals) for x, y in start)
    pq = [(start_h, 0, start)]  # (f_score, steps, positions)

    while pq:
        _, steps, current = heapq.heappop(pq)

        if current in visited:
            continue
        visited.add(current)

        if all(region[y][x] == 'S' for x, y in current):
            return steps

        for dx, dy in DIRS:
            new_positions = frozenset(
                (x + dx, y + dy) 
                if not oob(x + dx, y + dy, region) and region[y + dy][x + dx] != '#' 
                else (x, y) 
                for x, y in current)

            # everybody loves additional checks
            if new_positions in visited:
                continue

            # we use max(dist_of_all_bots) as a heuristic
            heuristic = (steps + 1) + max(closest_goal(x, y, goals) for x, y in new_positions)
            heapq.heappush(pq, (heuristic, steps + 1, new_positions))

    return None

total = 1
for region in regions:
    bots = find_cells(region, lambda x: x == '@')
    goals = find_cells(region, lambda x: x == 'S')
    total *= heuristic_search(frozenset(bots), tuple(goals), region)
    closest_goal_memo.clear()

print('Part 2', total)