import subprocess
import statistics

seeds = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
data_file = "auto93.csv"
m_rate = "0.5" 

print("--- Running 1-NN Surrogate (Standard) ---")
scores_1nn = []
for seed in seeds:
    # Notice this now explicitly calls sa0.py
    cmd = ["python3", "sa0.py", str(seed), data_file, m_rate]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    output_lines = result.stdout.strip().split("\n")
    if output_lines and len(output_lines[-1].split()) > 1:
        try:
            score = float(output_lines[-1].split()[1])
            scores_1nn.append(score)
            print(f"Seed {seed:<2}: {score}")
        except ValueError:
            print(f"Error parsing output for seed {seed}: {output_lines[-1]}")
    else:
        print(f"Seed {seed} crashed! Error message:")
        print(result.stderr.strip())

print("\n--- Running 5-NN Surrogate (k-NN) ---")
scores_knn = []
for seed in seeds:
    # Also explicitly calling sa0.py
    cmd = ["python3", "sa0.py", str(seed), data_file, m_rate, "knn"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    output_lines = result.stdout.strip().split("\n")
    if output_lines and len(output_lines[-1].split()) > 1:
        try:
            score = float(output_lines[-1].split()[1])
            scores_knn.append(score)
            print(f"Seed {seed:<2}: {score}")
        except ValueError:
            print(f"Error parsing output for seed {seed}: {output_lines[-1]}")
    else:
        print(f"Seed {seed} crashed! Error message:")
        print(result.stderr.strip())

# Calculate means and variances
print("\n--- Final Results (Part 4: Option C) ---")
if len(scores_1nn) > 1 and len(scores_knn) > 1:
    print(f"1-NN -> Mean: {statistics.mean(scores_1nn):.4f} | Variance: {statistics.variance(scores_1nn):.6f}")
    print(f"5-NN -> Mean: {statistics.mean(scores_knn):.4f} | Variance: {statistics.variance(scores_knn):.6f}")
else:
    print("Not enough data to calculate variance.")