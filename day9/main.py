from collections import deque
from itertools import combinations
import sys

sys.setrecursionlimit(4000)

with open("input.txt", "r") as f:
    grid = [[*x.strip()] for x in f.readlines()]
    width, height = len(grid[0]), len(grid)

calc_cost = lambda x, y: 1 + y + x * 1000
out_of_bounds = lambda x, y: x < 0 or y < 0 or x >= width or y >= height
get = lambda x, y, grid: '#' if out_of_bounds(x, y) else grid[y][x]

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

def score_of(grid):
    score = 0
    for y,line in enumerate(grid):
        for x,cell in enumerate(line):
            if cell in '#.':
                continue
            score += calc_cost(x, y) * time_LUT[cell]
    return score

def mutate_grid(x, y, newch, grid):
    newgrid = [[ch for ch in line] for line in grid]
    newgrid[y][x] = newch
    return newgrid

def trace_connections(x, y, grid):
    must_connect = set() # directions we have to connect to, since we can't NOT face a pipe
    can_connect = set() # .. fallback

    for dx, dy in DIRS:
        neighbor = get(x + dx, y + dy, grid)
        if neighbor == '.':
            can_connect.add((dx, dy))
        elif neighbor in traces and (-dx, -dy) in traces[neighbor]:
            must_connect.add((dx, dy))
            can_connect.add((dx, dy))

    return must_connect, can_connect

def guess_trace(x, y):
    must_connect, can_connect = trace_connections(x, y, grid)
    
    if len(must_connect) == 2: # is there one DEFINITIVE item that can connect back?
        return dir_to_char[frozenset(must_connect)]
    if len(can_connect) == 2: # is there one DEFINITIVE item that *should* plug back?
        return dir_to_char[frozenset(can_connect)]
    return '.'

def possible_traces(x, y, grid):
    must_connect, can_connect = trace_connections(x, y, grid)
    if len(must_connect) > 2 or len(can_connect) < 2:
        return [] # dead end
    # always use the required connections
    needed = 2 - len(must_connect) # if we can already deduce a "must connect" trace this goes to zero
    optional = can_connect - must_connect
    return [
        dir_to_char[frozenset(must_connect | set(extra))]
        for extra in combinations(optional, needed)
    ]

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
print("Part 1", score_of(grid))

# Part 2
# I just spammed heuristics, might take a hot minute to run
# (MAY IMPROVE IN THE FUTURE?)
find_of = lambda grid, predicate: next(((x, y) for y, row in enumerate(grid) for x, cell in enumerate(row) if predicate(cell)), None)
total_pipes = sum(cell != '#' for row in grid for cell in row) # how many pipes should the path have

def is_singular_loop(grid):
    start = find_of(grid, lambda cell: cell in traces)
    visited = {start}
    stack = [start]
    while stack:
        cx, cy = stack.pop()
        for dx, dy in traces[grid[cy][cx]]:
            nx, ny = cx + dx, cy + dy
            pos = (nx, ny)
            if pos not in visited:
                visited.add(pos)
                stack.append(pos)
    return len(visited) == total_pipes

def pick_next(grid):
    best = None
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell != '.':
                continue
            # analyze the board and look at a couple of heuristics
            opts = possible_traces(x, y, grid)
            if len(opts) == 0: # this board has a cell thats completely dead, kill the whole tree
                return "BURN"
            # pick the one with the smallest amount of options to quickly work things out
            if best is None or len(opts) < len(best[2]):
                best = (x, y, opts)
                # this cell only has one possible option so we DIRECTLY pick it (forced)
                if len(opts) == 1:
                    return best
    return best

# a heuristic to find if there's a smaller loop in the grid that doesn't cover everything
# (cuz if there is one, then the whole board's dead, more pruning = better)
def closes_early_loop(grid, sx, sy):
    # walk down the circuit
    visited = {(sx, sy)}
    stack = [(sx, sy)]
    while stack:
        cx, cy = stack.pop()
        for dx, dy in traces[grid[cy][cx]]:
            nx, ny = cx + dx, cy + dy
            if out_of_bounds(nx, ny) or grid[ny][nx] not in traces:
                return False # still an open path, all good
            if (nx, ny) not in visited:
                visited.add((nx, ny))
                stack.append((nx, ny))

    # if we have visited less than total pipes, this is a small loop that doesn't span the whole board
    return len(visited) < total_pipes

def solve(grid):
    nxt = pick_next(grid)
    if nxt == "BURN":
        return None
    if nxt is None:
        return grid if is_singular_loop(grid) else None

    x, y, opts = nxt
    for possible in opts:
        world = mutate_grid(x, y, possible, grid)
        if closes_early_loop(world, x, y):
            continue
        res = solve(world)
        if res is not None:
            return res

    return None


print("Part 2:", score_of(solve(grid)))