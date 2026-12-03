from collections import Counter
import heapq

def product(k):
  f = 1
  for p in k: f *= p
  return f

with open("input.txt", "r") as f:
  lines = map(int, f.readlines())
  cock = Counter(lines)
  top = heapq.nsmallest(3, cock.keys(), key=cock.get)
  bot = heapq.nlargest(3, cock.keys(), key=cock.get)
  print("Part 1 & 2:", product(top), product(bot))