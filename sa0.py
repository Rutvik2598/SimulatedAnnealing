#!/usr/bin/env python3 -B
"""
sa.py: simulated annealing optimizer
Homework skeleton - complete the TODOs
"""
import sys, math, random
from ezr import csv, distx, disty, gauss, sd, pick, Data, nearest, o, clone

def sa(data, k=4000, m_rate=0.5, use_knn=False, loud=False):
  # Extract bounds for numeric columns
  LO, HI = {}, {}
  for c in data.cols.x:
    if "mu" in c:
      LO[c.at], *_, HI[c.at] = sorted(r[c.at] for r in data.rows if r[c.at] != "?")

  def mutate(c, v):
    """TODO 1: Return mutated value."""
    if "has" in c:
      return pick(c.has, c.n)
    else:
      lo = LO[c.at]
      hi = HI[c.at]
      
      # FIX: Handle missing values gracefully so the script doesn't crash!
      if v == "?":
          return lo + random.random() * (hi - lo)
          
      return lo + (gauss(float(v), sd(c)) - lo) % (hi - lo + 1E-32)
  
  # Prior to running SA, shuffle and split the data
  random.shuffle(data.rows)
  scoring = clone(data, data.rows[:50]) # The 50 rows we use to guess scores
  data = clone(data, data.rows[50:])    # The rest of the data we use for mutations

  def score_knn(row, k_neighbors=5):
    """Option C: Estimate row's quality using k-NN surrogate."""
    # 1. Sort all scoring rows by their X-distance to our new mutated row
    sorted_rows = sorted(scoring.rows, key=lambda r: distx(scoring, row, r))
    neighbors = sorted_rows[:k_neighbors]
    
    # 2. Build a safe copy so we don't permanently alter the original row
    new = row[:]
    for y in data.cols.y:
        vals = [n[y.at] for n in neighbors]
        if "mu" in y:  # numeric: calculate average
            new[y.at] = sum(float(v) for v in vals) / len(vals)
        else:          # symbolic: calculate majority vote
            counts = {}
            for v in vals: counts[v] = counts.get(v, 0) + 1
            new[y.at] = max(counts, key=counts.get)
            
    # 3. Return the calculated distance score 
    return disty(scoring, new)

  def score(row):
    """TODO 2: Estimate row's quality using nearest neighbor surrogate."""
    near = nearest(scoring, row, scoring.rows)
    new = row[:] # Safe copy
    for y in data.cols.y:
        new[y.at] = near[y.at]
    return disty(scoring, new)

  # Initialize: random starting point
  s = random.choice(data.rows)[:]
  
  # Dynamically choose the scoring function based on the flag
  e = score_knn(s) if use_knn else score(s)
  
  # Track the best score safely!
  best, best_e = s[:], e

  for heat in range(k):
    # Generate neighbor by mutating some features
    sn = s[:]
    for c in random.choices(data.cols.x, k=max(1, int(m_rate * len(data.cols.x)))):
      sn[c.at] = mutate(c, sn[c.at])

    en = score_knn(sn) if use_knn else score(sn)
    
    # TODO 3: Metropolis-Hastings acceptance criterion
    T = max(1 - (heat / k), 1E-5) # Prevent division by zero
    
    if en < e or random.random() < math.exp((e - en) / T):  
      s, e = sn, en
      # Track against best_e instead of calculating disty with missing Y-values
      if en < best_e:
        best, best_e = s[:], en
        if loud: print(f"{heat:<5} {best_e:.3f}", o(best))

  return best

if __name__ == "__main__":
  args = sys.argv[1:]
  seed = int(args[0])
  file = args[1]
  
  # Default m_rate to 0.5 if not provided
  m_rate_arg = float(args[2]) if len(args) > 2 else 0.5
  
  # Check for a 4th argument to enable k-NN (e.g., passing "knn" or "true")
  use_knn_arg = False
  if len(args) > 3:
      use_knn_arg = args[3].lower() in ['true', '1', 'knn']
  
  random.seed(seed)
  sa(Data(csv(file)), m_rate=m_rate_arg, use_knn=use_knn_arg, loud=True)