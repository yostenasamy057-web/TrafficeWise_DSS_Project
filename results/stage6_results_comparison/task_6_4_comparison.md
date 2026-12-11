# Task 6.4 - AHP vs TOPSIS Comparison

*Scope note: Hypothetical Alexandria Traffic Management Authority. The dataset represents a Greater Cairo corridor scenario (literature-informed estimates and assumptions), not Alexandria field measurements.*

**How to read this report.** Sections marked **[General methodology]** explain how the techniques work in general. Sections marked **[Our project's results]** use the approved Stage 5 numbers. Nothing here recalculates or changes Stage 5: the Stage 5 AHP and TOPSIS functions are re-run on the approved inputs only to trace the numbers, and they reproduce the saved results.

## 1. Two different questions [General methodology + our project's roles]

A decision with several criteria needs two separate answers:

1. **What matters most?** Cost, traffic reduction, travel time, safety and CO₂ reduction are not equally important. -> **AHP**.
2. **Which option is best?** Given what matters, which of the five alternatives performs best? -> **TOPSIS**.

```
10 pairwise judgments ──AHP──> criteria weights (w1..w5) ──┐
                                                                ├──TOPSIS──> CC per alternative ──> ranking
5x5 decision matrix (A1..A5 x C1..C5) ─────────────────────────┘
```

AHP produces the weights, and TOPSIS cannot produce them by itself; TOPSIS then uses them, together with the decision matrix, to rank the alternatives.

## 2. Side-by-side comparison

| Scope | Aspect | AHP | TOPSIS |
|---|---|---|---|
| General | Full name | Analytic Hierarchy Process | Technique for Order Preference by Similarity to Ideal Solution |
| General | Family | Multi-criteria decision-making (MCDM): weighting method (it can also compare alternatives, but see 'Our project' rows) | Multi-criteria decision-making (MCDM): ranking method |
| General | Question it answers | Which criteria matter more than others, and by how much? | Which alternative performs best, given the criteria and their weights? |
| General | Kind of information used | Human judgments about importance (subjective preferences) | Performance data of each alternative on each criterion |
| General | Core calculation | Pairwise comparison on Saaty's 1-9 scale, reciprocal matrix, normalization, priority vector, consistency check | Vector normalization, weighting, ideal best/worst solutions, Euclidean distances, closeness coefficient |
| General | Output | A priority vector (weights that sum to 1) and a Consistency Ratio | A score (CC) for every alternative and a ranking |
| General | Built-in quality check | Yes: Consistency Ratio (CR) | No built-in check; the analyst validates the calculation |
| General | Needs the other method? | No. It does not need the decision matrix | Yes. It needs weights from somewhere (AHP, experts, or equal weights) |
| General | Main weakness | Depends on subjective judgments; many judgments needed if there are many criteria | Depends on the data and the weights; vector normalization lets one extreme value dominate a column |
| Our project | What AHP does here | Gives weights to the 5 criteria C1-C5 from 10 approved pairwise judgments (written from the viewpoint of a hypothetical traffic authority) | - |
| Our project | What TOPSIS does here | - | Ranks the 5 alternatives A1-A5 using the 5x5 decision matrix and the AHP weights |
| Our project | Inputs | 10 approved judgments (Saaty scale) | 5x5 decision matrix (Base values, literature-informed estimates) + AHP weights + criterion types (Cost/Benefit) |
| Our project | Role in the DSS | Step 1: decide how much each criterion counts | Step 2: use those weights to find and rank the best alternative |
| Our project | Design choice | AHP is used for the criteria only; it is not used to compare alternatives pairwise | TOPSIS handles the alternatives because we have numerical data for them |

## 3. How AHP produces the weights [General methodology]

1. **Pairwise matrix.** For every pair of criteria, judge 'how much more important is row than column?' on Saaty's scale (1 equal, 3 moderate, 5 strong, 7 very strong, 9 extreme; 2/4/6/8 in between). The diagonal is 1 and the reverse comparison is the reciprocal.
2. **Column sums.** Add up each column.
3. **Normalize.** Divide every cell by its column sum, so each column adds up to 1. This puts the columns on the same footing.
4. **Weights.** The average of each row of the normalized matrix is that criterion's weight. The five weights add up to 1.
5. **Consistency check.** Test whether the judgments contradict each other (CR, explained in section 6).

## 4. How AHP's weights become TOPSIS's input: our numbers [Our project's results]

### 4.1 From judgments to weights (AHP)

Pairwise matrix (rows = criteria, read as row vs column): 

| | C1 | C2 | C3 | C4 | C5 |
|---|---|---|---|---|---|
| **C1** Implementation Cost | 1 | 1 | 2 | 1 | 3 |
| **C2** Traffic Reduction | 1 | 1 | 2 | 1 | 3 |
| **C3** Travel Time | 1/2 | 1/2 | 1 | 1/2 | 2 |
| **C4** Safety | 1 | 1 | 2 | 1 | 3 |
| **C5** CO₂ Emission Reduction | 1/3 | 1/3 | 1/2 | 1/3 | 1 |
| **Column sum** | 3.8333 | 3.8333 | 7.5000 | 3.8333 | 12.0000 |

**Worked example, C1 Implementation Cost (first row):**

- Row of the pairwise matrix: 1, 1, 2, 1, 3
- Divide each by its column sum: 1/3.8333 = 0.260870, 1/3.8333 = 0.260870, 2/7.5 = 0.266667, 1/3.8333 = 0.260870, 3/12 = 0.250000
- Average of these five numbers = **0.259855** (25.99%) -> weight of C1.

**Worked example, C5 CO₂ Emission Reduction (last row):**

- Row: 1/3, 1/3, 1/2, 1/3, 1 -> normalized: 0.086957, 0.086957, 0.066667, 0.086957, 0.083333
- Average = **0.082174** (8.22%) -> weight of C5.

| Criterion | Weight | % |
|---|---|---|
| C1 Implementation Cost | 0.259855 | 25.99% |
| C2 Traffic Reduction | 0.259855 | 25.99% |
| C3 Travel Time | 0.138261 | 13.83% |
| C4 Safety | 0.259855 | 25.99% |
| C5 CO₂ Emission Reduction | 0.082174 | 8.22% |
| **Total** | **1.000000** | **100%** | 

The weights were obtained with the row-average method; the principal-eigenvector method gives nearly identical values (largest difference 0.000126).

### 4.2 From weights to a weighted TOPSIS value (TOPSIS)

TOPSIS first normalizes the decision matrix **without using any weight** (r = x / sqrt(sum of x² in its column)), and only then multiplies by the AHP weight: **v = w × r**. Here is the full trace for alternative A1 Smart Traffic Lights, one row per criterion:

| Criterion | AHP weight w | A1 raw value x | column length √Σx² | normalized r = x / length | weighted v = w × r |
|---|---|---|---|---|---|
| C1 Implementation Cost | 0.259855 | 25.20 M EGP | 1,268,337,500.6077 | 0.019869 | 0.005163 |
| C2 Traffic Reduction | 0.259855 | 12% | 0.1868 | 0.642345 | 0.166917 |
| C3 Travel Time | 0.138261 | 29.8 min | 71.9785 | 0.414013 | 0.057242 |
| C4 Safety | 0.259855 | 7 | 14.2478 | 0.491304 | 0.127668 |
| C5 CO₂ Emission Reduction | 0.082174 | 8% | 0.1526 | 0.524097 | 0.043067 |

**Example, C1:** r = 25,200,000 ÷ 1,268,337,500.6 = 0.019869; v = 0.259855 × 0.019869 = **0.005163**.
**Example, C5:** r = 0.08 ÷ 0.152643 = 0.524097; v = 0.082174 × 0.524097 = **0.043067**.

From here TOPSIS compares these weighted values with A+ and A- (Task 6.3): S+ = 0.0283, S- = 0.2833, giving **CC = 0.9093**, Rank 1.

### 4.3 What the weight does [Interpretation]

A larger weight scales a criterion's normalized values up, so differences between alternatives on that criterion become larger distances. For A1, C5 has a normalized value of 0.524 (higher than C1's 0.020), but its weight of 0.0822 brings its weighted value down to 0.0431. The weights are therefore the way AHP's view of 'what matters' reaches the final ranking.

## 5. Why both are needed [General methodology + our project]

- **General:** TOPSIS needs weights but has no way to produce them; AHP produces weights but, used on criteria alone, does not evaluate alternatives. Together they cover 'what matters' and 'what performs best'.
- **Our project:** without AHP the five criteria would have to be treated as equally important or weighted by guesswork; without TOPSIS the five weighted criteria would not be combined into one ranking of A1-A5.
- **Important:** AHP's weights come from our approved pairwise judgments, written from the viewpoint of a hypothetical traffic authority (the label used in the Stage 5 workbook; they are not an official statement of a real authority), while TOPSIS's inputs are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements.

## 6. CR versus CC [General methodology, with our values]

| Aspect | CR (AHP) | CC (TOPSIS) |
|---|---|---|
| Belongs to | AHP | TOPSIS |
| Question it answers | Are my pairwise judgments consistent with each other? | How close is an alternative to the best possible and how far from the worst possible? |
| What it measures | Quality of the judgments (a check on the AHP INPUT) | Performance score of each alternative (the TOPSIS OUTPUT) |
| Formula | CR = CI / RI, with CI = (lambda_max - n) / (n - 1) | CC = S- / (S+ + S-) |
| Data it uses | Only the pairwise comparison matrix and the Random Index | Decision matrix + AHP weights + criterion types |
| How many values | One number for the whole judgment matrix | One number per alternative |
| Range and good direction | 0 or more; LOWER is better (0 = perfectly consistent) | Between 0 and 1; HIGHER is better |
| Decision rule | CR < 0.10 = acceptable consistency (rule of thumb) | No pass/fail threshold; used to rank (highest = Rank 1) |
| Depends on the other alternatives? | No (alternatives are not involved) | Yes (A+ and A- are built from the alternatives being compared) |
| What it cannot tell you | Whether the judgments are RIGHT (only that they do not contradict each other) | Whether an alternative is good in absolute terms (only relative to the others in this matrix) |
| Our project's value | CR = 0.002226 (acceptable, below 0.10) | A1 = 0.9093; A2 = 0.7385; A3 = 0.5976; A4 = 0.3356; A5 = 0.6816 |

**In plain words:** CR asks whether the *person judging* contradicts themselves; CC asks how good each *alternative* is relative to the others. They answer different questions and are not comparable numbers. A very low CR (ours: 0.0022) says the judgments are consistent, not that the weights or the alternatives are 'correct'; a high CC (A1: 0.9093) says A1 is relatively the closest to the ideal, not that it is perfect.

**Our worked CR numbers [Our project's results]:** lambda_max = 5.009974; CI = (5.009974 − 5) / 4 = 0.002494; RI = 1.12; CR = 0.002494 / 1.12 = **0.002226** < 0.10.

## 7. How to explain it to your instructor

> AHP decides how much each criterion counts, using ten pairwise judgments and a consistency check (CR = 0.0022). TOPSIS then takes those weights and our decision matrix, measures each alternative's distance to the best and worst possible solutions, and ranks them by closeness coefficient. CR checks our judgments; CC scores the alternatives.

## 8. Limits

- The weights are our judgments, and the decision matrix is estimated data. Both methods give consistent answers to the inputs they receive, not guaranteed truth.
- This task compares the methods and traces the approved numbers. It does not test other weights; whether the ranking changes under different weights is Task 6.6.
