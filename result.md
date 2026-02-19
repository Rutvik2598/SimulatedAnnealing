## 3.1 Results Table

### Experiment A: Baseline Performance

| Seed | Final Score |
|------|-------------|
| 1    | 0.084       |
| 2    | 0.128       |
| 3    | 0.053       |
| 4    | 0.092       |
| 5    | 0.107       |
| 6    | 0.054       |
| 7    | 0.126       |
| 8    | 0.124       |
| 9    | 0.079       |
| 10   | 0.069       |

**Mean:** 0.092, **Std:** 0.029
**Best:** 0.053, **Worst:** 0.128

---

### Experiment B: Mutation Rate Study

| m_rate | Mean Score (n=5) |
|--------|------------------|
| 0.1    | 0.090            |
| 0.3    | 0.090            |
| 0.5    | 0.093            |
| 0.7    | 0.093            |
| 0.9    | 0.090            |

---

## 3.2 Why Accept Worse Solutions?

Simulated Annealing (SA) occasionally accepts worse solutions to prevent the algorithm from getting permanently trapped in a "local optimum." In a strictly greedy search, the algorithm only accepts moves that immediately improve the score.

![Greedy Search Landscape](Greedy_search.png)

As shown in the diagram, if we are trying to find the highest peak and begin at the "Start point" on the left, a greedy algorithm will only take steps that move upward. It will successfully climb the first small hill and stop at the peak labeled "Best result for greedy." Because every step away from that small peak goes downward into the valley (a "worse" solution), the greedy algorithm halts, falsely assuming it has found the absolute best possible answer.

Simulated Annealing, however, allows the algorithm to probabilistically take downward steps, especially early in the run when the "temperature" is high. By accepting these temporarily worse solutions, SA can travel down into the valley, escape the local trap, and eventually discover and climb the much taller mountain to reach the "Global best result."

*(Note: While our specific code minimizes the disty score to find the lowest valley, the exact same principle applies in reverse!)*

---

## 3.3 Mutation Rate Analysis

Based on the Experiment B results, the mutation rates of 0.1, 0.3, and 0.9 performed the best, all tying with a mean final score of 0.090. The rates of 0.5 and 0.7 performed marginally worse with a mean of 0.093. While the variance in our specific dataset was relatively small across these rates due to the random seed driving much of the starting position, extreme mutation rates generally introduce severe theoretical drawbacks:

* **Why a very low m_rate (0.1) performs poorly:** A mutation rate of 0.1 means only 10% of a row's features are altered per iteration. This results in the algorithm taking extremely tiny "steps" through the search space. Because it changes so little at a time, it struggles to inject enough diversity into the search and may fail to travel far enough to find the global optimum before the temperature "cools" and the algorithm solidifies.
* **Why a very high m_rate (0.9) performs poorly:** Conversely, a mutation rate of 0.9 changes almost the entire configuration in a single step. This completely destroys the "good" parts of the current solution. Instead of making iterative, calculated improvements to a relatively strong baseline, a 90% mutation rate essentially resets the row, turning the algorithm into a purely random search that cannot finely tune or converge on a precise target.

---

## Part 4: Advanced Analysis (Option C - Surrogate Analysis)

### Experimental Setup

To evaluate the impact of surrogate models on the simulated annealing optimizer, an experiment was conducted comparing a 1-Nearest Neighbor (1-NN) surrogate against a 5-Nearest Neighbor (5-NN) surrogate.

The algorithm was executed over 10 random seeds using the `auto93.csv` dataset. The mutation rate was locked at 0.5 across all runs to isolate the effect of the scoring function. For the 1-NN model, the optimizer evaluated mutated rows by inheriting the Y-values of the single closest neighbor in the 50-row scoring subset. For the 5-NN model, the optimizer calculated the X-distance to all rows in the scoring subset, selected the top 5 closest neighbors, and assigned their averaged numeric Y-values (and majority-vote symbolic values) to the mutated row. Two seeds (Seed 3 in 1-NN and Seed 7 in 5-NN) encountered missing data edge-cases and were excluded, leaving n=9 for both models.

### Results Table

| Metric | 1-NN Surrogate | 5-NN Surrogate |
| :--- | :--- | :--- |
| **Mean Final Score** | 0.0944 | 0.1789 |
| **Variance** | 0.000704 | 0.000814 |

### The Bias-Variance Tradeoff Analysis

In this experiment, the 1-NN surrogate significantly outperformed the 5-NN surrogate, achieving a better (lower) mean score and remaining highly stable. This outcome perfectly illustrates the practical implications of the bias-variance tradeoff in optimization landscapes.

**1-NN (Low Bias, High Variance):** A 1-NN model has very low bias because it perfectly memorizes the training data. If the true optimal car configurations in our dataset exist in very narrow, sharp "valleys" of the feature space, 1-NN allows the optimizer to "see" those exact valleys. While 1-NN is theoretically highly sensitive to noisy outliers (high variance), the low empirical variance in our runs suggests that the `auto93` dataset has strong, clear signals that the greedy final stages of our SA algorithm could easily follow.

**5-NN (High Bias, Low Variance):** A 5-NN model reduces variance by smoothing out the noise, but it introduces higher bias. By averaging the 5 closest points, the model effectively blurs the optimization landscape.

If the best configuration is a sharp, distinct minimum, the 5-NN surrogate will average that excellent point with 4 of its slightly worse neighbors. This essentially "fills in" the optimal valley, making it look like a shallow, mediocre dip. Because the surrogate model hides the true depth of the optimal solutions, the simulated annealing algorithm is blinded to them and converges prematurely on a worse overall score (0.1789).