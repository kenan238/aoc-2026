pos_instrs = {}
positions = {}

with open("input.txt", "r") as f:
  for line in f.readlines():
    location, position_data = line.strip().split(" is ")
    if position_data.startswith("at "):
      x, y = map(int, position_data[3:].split(","))
      pos_instrs[location] = ["abs", x, y]
    elif position_data.startswith("between "):
      a, b = position_data[8:].split(" and ")
      pos_instrs[location] = ["lerp", a, b]
    else:
      coord_data, rel = position_data.split(" from ")
      coords = map(int, coord_data.split(","))
      pos_instrs[location] = ["rel", rel, *coords]

def evaluate(location):
  data = pos_instrs[location]
  kind = data[0]

  if kind == "abs":
    return data[1:]

  if kind == "lerp":
    a, b = evaluate(data[1]), evaluate(data[2])
    return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]

  if kind == "rel":
    a = evaluate(data[1])
    return [data[2] + a[0], data[3] + a[1]]

  raise Exception("Invalid kind")

x, y = evaluate("SHOVEL")
print(f"Part 1: {x:.0f},{y:.0f}")

