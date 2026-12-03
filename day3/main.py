with open("input.txt", "r") as f:
  x, y = 0, 0
  grid, heads = [], []
  for l in f.readlines():
    line = []
    x = 0
    for ch in l.strip():
      line.append(ch)
      if ch == '#':
        heads.append((x, y))
      x += 1
    y += 1
    grid.append(line)

  width, height = len(grid[0]), len(grid)

def try_square(x, y):
  levels = []
  count = 0
  for xx in range(x + 1, width):
    if grid[y][xx] == '#':
      levels.append(xx - x)

  for level in levels:
    y1 = y + level
    y2, x2 = y + level, x + level
    if y1 >= height or x2 >= width or y2 >= height:
      continue
    if grid[y1][x] != '#' or grid[y2][x2] != '#':
      continue

    # square confirmed
    count += 1

  return count

total = 0
for h in heads:
  x, y = h
  total += try_square(x, y)

print("Part 1", total)

def inbound(*args):
  OK = True
  for arg in args:
    x, y = arg
    OK &= x >= 0 and x < width and y >= 0 and y < height
  return OK

xor = lambda a, b: (not a and b) or (a and not b)

def try_square_rot(head, tail):
  if head == None or tail == None:
    return False
  
  x1, y1 = head
  x2, y2 = tail
  
  dx = x2 - x1
  dy = y2 - y1

  if dx < 0 or dy < 0:
    return False

  x3 = x1 - dy
  y3 = y1 + dx

  x4 = x3 + dx
  y4 = y3 + dy

  if not inbound((x1, y1), (x2, y2), (x3, y3), (x4, y4)):
    return False

  a, b, c, d = grid[y1][x1], grid[y2][x2], grid[y3][x3], grid[y4][x4]

  return a == b == c == d == "#"

rotcount = 0
for slop in heads:
  for jank in heads:
    # dont count 90 degree cases by checking that dy is not zero
    # since we're gonna hit another point where its the case anyways
    if slop != jank and (slop[1] - jank[1] != 0):
      if try_square_rot(slop, jank):
        rotcount += 1

print("Part 2", rotcount)