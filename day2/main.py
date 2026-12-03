seq = "roygbv"
seq2 = "rvbgyor"
usable = [0] * len(seq)
uses = 0

def thingy(prog, part2 = False):
  global uses, usable
  cur = 0
  dist = 0
  for instr in prog:
    ind = seq.find(instr)
    if not part2: 
      usable[seq2.find(instr)] += 1
      uses += 1
    if ind <= cur:
      a = len(seq) - cur
      dist += a + ind
    else:
      dist += ind - cur
    cur = ind
  return dist

with open("input.txt", "r") as f:
  program = f.readline()
  print("Part 1", thingy(program))

  # this could've done in a way better way, using some counting and edge case handling
  # around the checkpoint transitions, but I had to go to sleep
  program = ""
  for i,c in enumerate(usable):
    if usable[i] <= 0: continue
    program += seq2[i] * usable[i]

  print("Part 2", thingy(program, True))