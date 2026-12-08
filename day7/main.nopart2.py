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
print("This program only solves for Part 1. Part 2 had to be rewritten. You can see my failed first attempt below:")
print("I had naively thought things would cancel out and lost track. I'm putting it up for display:")

# Part 2
# we need a solver, to use all of the hints
# so we need to note down every hint thats available about every node
# say we have this particularly **evil** input:
# A is at 0,0
# A is between B and F
# C is +1,+1 from B
# D is between C and E
# E is +1,+1 from F

def relate(key, transfo):
  if not (key in relations):
    relations[key] = []
  relations[key].append(transfo)

relations = {}
worklist = []

MIDPOINT = 1
MIDLEFT = 2
MIDRIGHT = 3
OFFSET = 4

class LoopDetected(Exception):
  pass

anchors = set()

other_paths = []

def expr(node, seen = frozenset(), transform = lambda x,y: x):
  global anchors
  # base case, a key
  if isinstance(node, str):
    if node in anchors:
      return transform(node) # this anchor should be emitted as it is
    if node in seen:
      raise LoopDetected()
    
    next_seen = seen | {node}
    rels = relations.get(node, [])
    # if a node only has 1 relation, and that relation is useless, then skip it
    # (and we've kickstarted already)
    if seen and len(rels) == 1 and not isinstance(rels[0], tuple):
      raise LoopDetected()

    valid_exprs = []
    for rel in rels:
      try:
        res = expr(rel, next_seen, transform)
        valid_exprs.append(transform(res)) # this representation doesn't loop
      except LoopDetected:
        # nvm it does...
        continue

    if len(valid_exprs) > 0:
      other_paths.append(valid_exprs[1:])
      return valid_exprs[0]

    return transform(node) # no stable repr, just express it as its symbol

  # operation
  if isinstance(node, Operation):
    expanded = tuple(expr(arg, seen, transform) for arg in node.args)
    return transform(Operation(node.kind, expanded))

  # direct argument
  return transform(node)

def format_tree(node):
  if isinstance(node, Operation):
    return f"{node.kind}({', '.join(format_tree(arg) for arg in node.args)})"
  return str(node)

def simplified_expr(node):
  def simplifier(node):
    def midpoint_reduce_midXX(arg, common, kind):
      if not isinstance(arg, Operation):
        return False # nothing to do
      if arg.kind != kind:
        return False # still nothing
      # Now check if its a MIDPOINT(MIDXX(right, mid), right) (symmetric)
      if arg.args[0] != common:
        return False # Nope
      return arg.args[1] # return mid

    def offset_reduce_chasles(arg, pos):
      if isinstance(arg, Operation) and arg.kind == OFFSET:
        prev_node, prev_pos = arg.args
        combined = (prev_pos[0] + pos[0], prev_pos[1] + pos[1])
        return prev_node if combined == (0, 0) else Operation(OFFSET, (prev_node, combined))
      return None

    def midpoint_reduce_offset(arg, other):
      # checks for MIDPOINT(OFFSET(a, u), other) to OFFSET(MIDPOINT(a, other), u / 2)
      if not isinstance(arg, Operation) or arg.kind != OFFSET:
        return None

      inner_node, vec = arg.args
      half_vec = (vec[0] / 2, vec[1] / 2)

      # recursively simplify the inner MIDPOINT (in case other is ALSO an OFFSET,
      # or in case removing the offset exposes a MIDLEFT/MIDRIGHT cancellation),
      # then simplify the outer OFFSET (which triggers chasles' rule if two offsets stack)
      inner_mid = simplifier(Operation(MIDPOINT, (inner_node, other)))
      return simplifier(Operation(OFFSET, (inner_mid, half_vec)))

    def midside_reduce_offset(kind, ext, mid):
      # Case 1: MIDLEFT/MIDRIGHT(OFFSET(ext, u), mid) -> OFFSET(MIDLEFT/MIDRIGHT(ext, mid), -u)
      if isinstance(ext, Operation) and ext.kind == OFFSET:
        inner_ext, u = ext.args
        neg_u = (-u[0], -u[1])
        inner_op = simplifier(Operation(kind, (inner_ext, mid)))
        return simplifier(Operation(OFFSET, (inner_op, neg_u)))

      # Case 2: MIDLEFT/MIDRIGHT(ext, OFFSET(mid, v)) -> OFFSET(MIDLEFT/MIDRIGHT(ext, mid), 2 * v)
      if isinstance(mid, Operation) and mid.kind == OFFSET:
        inner_mid, v = mid.args
        double_v = (2 * v[0], 2 * v[1])
        inner_op = simplifier(Operation(kind, (ext, inner_mid)))
        return simplifier(Operation(OFFSET, (inner_op, double_v)))

      return None

    if isinstance(node, Operation):
      # both inputs are already FULLY known so we can just get it over with
      a, b = node.args
      if isinstance(a, tuple) and isinstance(b, tuple):
        if node.kind == OFFSET:
          return (a[0] + b[0], a[1] + b[1])
        if node.kind == MIDPOINT:
          return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if node.kind in (MIDLEFT, MIDRIGHT):
          return (2 * b[0] - a[0], 2 * b[1] - a[1])

      if (node.kind == MIDPOINT):
        # Base definitions:
        # MIDLEFT(right, mid) = left
        # MIDRIGHT(left, mid) = right

        # Simplification rules:
        # MIDPOINT(MIDLEFT(right, mid), right) = mid
        # MIDPOINT(left, MIDRIGHT(left, mid)) = mid
        # MIDPOINT(a, b) = MIDPOINT(b, a) also

        # Another mess of rules:
        # MIDPOINT(OFFSET(a, u), b) = OFFSET(MIDPOINT(a, b), u/2) 
        # MIDPOINT(a, OFFSET(b, v)) = OFFSET(MIDPOINT(a, b), v/2))

        # We can deduce this cuz
        # MIDPOINT(a, b) = (a.x + b.x)/2, (a.y + b.y)/2
        # OFFSET(a, vec) = (a.x + vec.x), (a.y + vec.y)
        # So:
        # MIDPOINT(OFFSET(a, u), b):
        # OFFSET(a, u) = (a.x + u.x), (a.y + u.y) ; call it O
        # MIDPOINT(O, B) = (O.x + b.x)/2, (O.y + b.y)/2
        # = (a.x + u.x + b.x) / 2, (a.y + u.y + b.y) / 2
        # = (a.x + b.x) / 2 + u.x / 2, (a.y + b.y) / 2 + u.y / 2
        # = OFFSET(MIDPOINT(a, b), u / 2)
        # The other one can be proven by the fact that MIDPOINT is symmetric
        # Have I truly gone insane?
        left, right = node.args

        pulled = midpoint_reduce_offset(left, right) or midpoint_reduce_offset(right, left)
        if pulled is not None:
          return pulled # this one succeeded

        midleft = midpoint_reduce_midXX(left, right, MIDLEFT) or midpoint_reduce_midXX(right, left, MIDLEFT)
        midright = midpoint_reduce_midXX(right, left, MIDRIGHT) or midpoint_reduce_midXX(left, right, MIDRIGHT)
        return midleft or midright or node
      
      if (node.kind == OFFSET):
        # Base definitions:
        # OFFSET(node, vector) = offset
        
        # Simplification rules:
        # OFFSET(OFFSET(node, -vector), vector) = node

        simpled = offset_reduce_chasles(node.args[0], node.args[1])
        return node if simpled is None else simpled
      if node.kind in (MIDLEFT, MIDRIGHT):
        ext, mid = node.args
        pulled = midside_reduce_offset(node.kind, ext, mid)
        if pulled is not None:
          return pulled

        # MIDLEFT(MIDRIGHT(x, m), m) = m
        # MIDRIGHT(MIDLEFT(x, m), m) = m
        # Same for chaining
        opposite = MIDRIGHT if node.kind == MIDLEFT else MIDLEFT
        if isinstance(ext, Operation) and ext.kind in (MIDLEFT, MIDRIGHT) and ext.args[1] == mid:
          return ext.args[0]

    # elif isinstance(node, str):
      # anchors.add(node)

    return node
  
  return expr(node, transform=simplifier)

class Operation:
  def __init__(self, kind, args):
    self.kind = kind
    self.args = args

  def __eq__(self, value):
    if not isinstance(value, Operation):
      return False
    return self.kind == value.kind and self.args == value.args

# Now, we must create bidirectional connections with everything
# This will make sure that we squeeze out every hint possible
# To solve something, you must go in the inverse steps
# So this is inspired from that
for location, data in full_instrs:
  match data[0]:
    case "abs":
      relate(location, tuple(data[1:]))
    case "lerp":
      a, b = data[1], data[2]
      # LOCATION is the midpoint, so we establish all known hints from that
      # for every extremity
      relate(location, Operation(MIDPOINT, (a, b)))
      relate(a, Operation(MIDLEFT, (b, location)))
      relate(b, Operation(MIDRIGHT, (a, location)))
    case "rel":
      a = data[1]
      pos = tuple(data[2:])
      inv_pos = tuple(-x for x in pos)
      relate(location, Operation(OFFSET, (a, pos)))
      relate(a, Operation(OFFSET, (location, inv_pos))) # we can actually, find A is we do find LOCATION down the line

# for k,v in relations.items():
#   print(f"{k}: {format_tree(simplified_expr(k))}\n")
# print(format_tree(simplified_expr("X")))