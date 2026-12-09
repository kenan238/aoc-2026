with open("input.txt", "r") as f:
    grid = [[*x.strip()] for x in f.readlines()]
    width, height = len(grid[0]), len(grid)

calc_cost = lambda x, y: 1 + y + x * 1000
get = lambda x, y: '#' if x < 0 or y < 0 or x >= width or y >= height else grid[y][x]

traces = {
    '-': {(-1, 0), (1, 0)},
    '|': {(0, -1), (0, 1)},
    'F': {(0, 1), (1, 0)},
    '7': {(0, 1), (-1, 0)},
    'L': {(0, -1), (1, 0)},
    'J': {(0, -1), (-1, 0)},
}

time_LUT = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]
dir_to_char = {frozenset(v): k for k, v in traces.items()}

def guess_trace(x, y):
    must_connect = set()
    can_connect = set()

    for dx, dy in DIRS:
        neighbor = get(x + dx, y + dy)
        if neighbor == '.':
            can_connect.add((dx, dy))
        elif neighbor in traces and (-dx, -dy) in traces[neighbor]:
            must_connect.add((dx, dy))
            can_connect.add((dx, dy))

    if len(must_connect) == 2:
        return dir_to_char[frozenset(must_connect)]
    if len(can_connect) == 2:
        return dir_to_char[frozenset(can_connect)]
    return '.'

print_grid = lambda: '\n'.join(''.join(line) for line in grid)

# need another pass to place the lines
for i in range(24): # number... fresh from the deepest depths...
    for y,line in enumerate(grid):
        for x,cell in enumerate(line):
            if cell != '.':
                continue
            guess = guess_trace(x, y)
            line[x] = guess

# calc score
score = 0
for y,line in enumerate(grid):
    for x,cell in enumerate(line):
        if cell in '#.':
            continue
        score += calc_cost(x, y) * time_LUT[cell]
print("Part 1", score)