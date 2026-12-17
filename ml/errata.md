# Textbook & PYQ Errata — VTU BIC703 (Machine Learning)

Prescribed Textbook: S. Sridhar & M. Vijayalakshmi, *Machine Learning*, Oxford University Press, 2021 (1st Ed.).
All discrepancies below were verified using `scripts/verify_math.py`.

## Module 1
1. **Binning Example 2.1 (TB p. 31–32 vs. BIC703 Dec 2025/Jan 2026 Q.2b):**
   - Textbook Example 2.1 lists 9 values `{5, 12, 14, 19, 22, 24, 26, 28, 31, 34}` (10 values in problem statement, then uses 9 values in bins `[12,14,19]`, `[22,24,26]`, `[28,31,32]` replacing `34` with `32` and omitting `5`).
   - BIC703 Q.2b gives the 8-element set `S = {12, 14, 19, 22, 26, 28, 31, 34}`. Both the exact 8-element QP calculation and the textbook Example 2.1 convention are documented cleanly in `M1.pdf`.
2. **Min-Max Normalization Example 2.2 (TB p. 33):**
   - For `V = 92` in `{88, 90, 92, 94}` mapped to `[0, 1]`: `(92 - 88) / (94 - 88) = 4/6 = 0.6667` (rounds to `0.67`; textbook prints `0.66` by truncation).

## Module 2
3. **Covariance & Correlation Example 2.6–2.7 (TB p. 46–47 vs. BIC703 Dec 2025/Jan 2026 Q.3b):**
   - Textbook computes population covariance `Cov(X,Y) = 60/5 = 12`, then divides by `sigma_x = 1.41` (population SD `sqrt(2)`) and `sigma_y = 8.6486` (population SD `sqrt(74.8)`) to print `r = 12 / (1.41 * 8.6486) = 0.984`; the exact value without intermediate rounding of `sqrt(2)` is `r = 0.9811`.
4. **Gaussian Elimination in BCS602 Dec 2025/Jan 2026 Q.3a (Supplementary QP):**
   - The system `x + y + z = 2`, `x + 2y + 3z = 5`, `2x + 3y + 4z = 11` is **inconsistent** (`Row 3 LHS = Row 1 LHS + Row 2 LHS`, giving `0z = 4`, so `rank(A) = 2 < rank([A|b]) = 3`, no solution). Noted explicitly if referenced as a practice warning.

## Module 3
5. **Locally Weighted Regression Example 4.4 (TB p. 125–126 & BIC703 June/July 2026 Q.6a):**
   - For `tau = 0.4`, `w_2 = w_4 = exp(-3.125) = 0.04394` (textbook truncates to `0.043`), yielding exact cost `J(beta) = 0.6988` (textbook prints `0.6953` using truncated `0.043`).
6. **Multiple Linear Regression Example 5.5 (TB p. 142):**
   - Exact OLS solution `(X^T X)^{-1} X^T Y = [-1.6995, 3.4836, -0.0546]` (rounds to `a_0 = -1.70, a_1 = 3.48, a_2 = -0.05`; textbook truncates `a_0` to `-1.69`).
7. **Logistic Regression Example 5.7 (TB p. 146):**
   - Given `a_0 = 1, a_1 = 8, x = 60`, `z = 1 + 8*60 = 481`. Exact sigmoid is `y = 1 / (1 + exp(-481)) = 1.0000` (Predicts Class 1 = Selected).
   - **Textbook typo:** Prints `y = 1 / (1 + exp(-481)) = 1 / 2.271 = 0.44` (Not Selected), which corresponds to `z ≈ -0.24`, not `481`.
8. **Regression Tree Example 6.6 (TB p. 186–189):**
   - **Denominator mismatch:** Printed square-root formulas divide by `N` (`10, 5, 3, 2, 6, 4`), whereas the printed numerical values (`16.55, 10.9, 11.01, 14.14, 14.98, 14.7, 12.6, 13.39`) use sample SD `N - 1` (`ddof=1`).
   - **TB p. 189 (`Project = No`) typos:**
     - Prints `Average = (70 + 45 + 75 + 58) = 62` (missing `/ 4`).
     - Prints `(70 - 75)^2 + (45 - 75)^2 + (75 - 75)^2 + (58 - 75)^2` (wrongly substitutes overall mean `75` instead of `62`, while computing the value `13.39` using the correct mean `62` with `N - 1 = 3`).
     - Prints `Weighted standard deviation for Assessment = (6/10) * 2.6 + (4/10) * 13.39 = 12.92` — should read **for Project** and **`12.6`** (exact weighted sample SD with `12.64` & `13.39` is `12.94`, `SDR = 3.60`).

## Module 4
9. **Gaussian Naive Bayes Eq. (8.6) & Example 8.4 (TB p. 245–247):**
   - Equation (8.6) and the substituted exponents omit the negative sign (`-`) in `exp(-(x_k - mu)^2 / (2 * sigma^2))`, although the numerical results (`0.594` and `0.369`) were computed using the negative exponent.
   - Page 247 prints `P(X_CGPA = 8.5 | C_{Job Offer = Yes})` and `= P(Job Offer = No) = 0.369` by copy-paste typo in the `Job Offer = No` block (`P(Job Offer = No) = 3/10`).
10. **Perceptron AND Gate (TB Ex. 10.1 p. 286 vs. BIC703 Dec 2025/Jan 2026 Q.8b):**
    - Textbook Example 10.1 initializes `w_1 = 0.3, w_2 = -0.2` (Figure 10.6), converging in 4 epochs.
    - BIC703 Dec 2025/Jan 2026 Q.8b prints `w_1 = 0.3, w_2 = 0.2, theta = 0.4`, which already satisfies all 4 AND truth-table rows in Epoch 1 with zero weight updates. Both cases are documented.
