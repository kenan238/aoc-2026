from collections import deque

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

total = 1
for region in regions:
    bots = find_cells(region, lambda x: x == '@')
    region_sum = sum(bfs(bot, region) for bot in bots)
    total *= region_sum

print(total)