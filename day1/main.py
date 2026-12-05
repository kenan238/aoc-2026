from collections import Counter
import heapq

def product(k):
  f = 1
  for p in k: f *= p
  return f

with open("input.txt", "r") as f:
  lines = map(int, f.readlines())
  counter = Counter(lines)
  top = heapq.nsmallest(3, counter.keys(), key=counter.get)
  bot = heapq.nlargest(3, counter.keys(), key=counter.get)
  print("Part 1 & 2:", product(top), product(bot))