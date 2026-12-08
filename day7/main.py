from collections import defaultdict
import sys

pos_instrs = {}
full_instrs = []
positions = {}

with open("input.txt", "r") as f:
  for line in f.readlines():
    location, position_data = line.strip().split(" is ")
    data = None
    if position_data.startswith("at "):
      x, y = map(int, position_data[3:].split(","))
      data = ["abs", x, y]
    elif position_data.startswith("between "):
      a, b = position_data[8:].split(" and ")
      data = ["lerp", a, b]
    else:
      coord_data, rel = position_data.split(" from ")
      coords = map(int, coord_data.split(","))
      data = ["rel", rel, *coords]
    pos_instrs[location] = data
    full_instrs.append((location, data)) # make sure to note everything down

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

# Part 2
eqt_x = {}
eqt_y = {}
for location, data in full_instrs:
  data_x, data_y = defaultdict(float), defaultdict(float)
  match data[0]:
    case "abs":
      data_x = {"_const": data[1]}
      data_y = {"_const": data[2]}
    case "lerp":
      data_x[data[1]] += 0.5
      data_x[data[2]] += 0.5
      data_y[data[1]] += 0.5
      data_y[data[2]] += 0.5
    case "rel":
      point = data[1]
      x, y = data[2:]
      data_x[point] = 1 # 1*A + x
      data_x["_const"] = x

      data_y[point] = 1 # 1*A + y
      data_y["_const"] = y
  eqt_x[location] = data_x | eqt_x.get(location, {})
  eqt_y[location] = data_y | eqt_y.get(location, {})

def scale_expr(expr, scalar):
  scaled = {}
  for k,v in expr.items():
    scaled[k] = v*scalar # mul every term
  return scaled

def find_expr(expr_key, dico):
  if expr_key in dico:
    return expr_key, dico[expr_key]

  for k,v in dico.items():
    if expr_key in v:
      # found it! solve for that key and return
      return k, solve_for(v, expr_key)
      
  if expr_key not in dico:
    print("Cannot find target expression.")
    sys.exit(1)

def cleaned(expr):
  return {k: v for k, v in expr.items() if abs(v) > 1e-5}

def substitute(expr, var, replacement):
  if var not in expr:
    return cleaned(expr)

  new = expr.copy()
  
  coef = new[var]
  del new[var]

  scaled = scale_expr(replacement, coef)

  for k,v in scaled.items():
    new[k] = new.get(k, 0.0) + v

  return cleaned(new)

def solve_for(expr, var):
  if var not in expr:
    return expr

  coef = expr[var]
  scaled = scale_expr(expr, -1/coef) # divide all sides and move to lhs
  del scaled[var]
  return scaled

def substep(node, dico):
  actual_key, expr = find_expr(node, dico)
  while True:
    unknowns = [k for k in expr if k != "_const" and k != actual_key]
    for u in unknowns: expr = substitute(expr, u, find_expr(u, dico)[1])
    if len(expr) <= 1 and expr.items()[0] == node:
      break

def build_equations(full_instrs, coord_idx):
  # coord_idx: 0 for x, 1 for y
  # each equation represents: sum(coeff * var) + const = 0
  equations = []
  for location, data in full_instrs:
    kind = data[0]
    if kind == "abs":
      val = data[1 + coord_idx]
      equations.append(cleaned({location: 1.0, "_const": -val}))
    elif kind == "lerp":
      a, b = data[1], data[2]
      eq = {location: 1.0, a: -0.5, b: -0.5}
      equations.append(cleaned(eq))
    elif kind == "rel":
      src = data[1]
      offset = data[2 + coord_idx]
      equations.append(cleaned({location: 1.0, src: -1.0, "_const": -offset}))
  return equations

def solve_coordinate(full_instrs, coord_idx, target="X"):
  equations = build_equations(full_instrs, coord_idx)

  while equations:
    # check if any equation ONLY has target
    for eq in equations:
      vars_in_eq = [k for k in eq if k != "_const"]
      if vars_in_eq == [target]:
        coef = eq[target]
        const = eq.get("_const", 0.0)
        return -const / coef

    # slowly eliminate other unknowns
    chosen_var = None
    chosen_idx = None
    for idx, eq in enumerate(equations):
      candidates = [k for k in eq if k != "_const" and k != target]
      if candidates:
        chosen_var = candidates[0]
        chosen_idx = idx
        break

    if chosen_var is None:
      raise ValueError(f"Could not solve for {target}; remaining equations: {equations}")

    # pop the chosen equation, solve it for chosen_var, and sub into the rest
    pivot_eq = equations.pop(chosen_idx)
    formula = solve_for(pivot_eq, chosen_var)
    equations = [substitute(eq, chosen_var, formula) for eq in equations]

  raise ValueError(f"No solution found for {target}")

x_val = solve_coordinate(full_instrs, 0, "X")
y_val = solve_coordinate(full_instrs, 1, "X")
print(f"Part 2: {x_val:.0f},{y_val:.0f}")