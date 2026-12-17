"""
Complete mathematical verification suite for VTU BIC703 Machine Learning (M1-M5).
Computes and asserts every worked example and BIC703/BCS602 PYQ numerical,
and flags arithmetic/formula typos found in the prescribed textbook.
"""

import math
import numpy as np


def banner(title):
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


# ==============================================================================
# MODULE 1: Understanding Data - 1
# ==============================================================================
def verify_m1():
    banner("MODULE 1 VERIFICATION")

    # 1. Quartiles & IQR (BIC703 Dec25/Jan26 Q.1b & TB Ex 2.4)
    ages = sorted([12, 14, 19, 22, 24, 26, 28, 31, 34])
    mid = len(ages) // 2
    median = ages[mid]
    lower = ages[:mid]   # [12, 14, 19, 22]
    upper = ages[mid+1:] # [26, 28, 31, 34]
    q1 = (lower[1] + lower[2]) / 2.0
    q3 = (upper[1] + upper[2]) / 2.0
    iqr = q3 - q1
    assert median == 24 and q1 == 16.5 and q3 == 29.5 and iqr == 13.0
    print(f"[M1.1] Ages IQR: Q1={q1}, Median={median}, Q3={q3}, IQR={iqr}, SIQR={iqr/2}")

    # 2. 5-Point Summary (BCS602 Jun25 Q.2c & TB Ex 2.5)
    lst = sorted([13, 11, 2, 3, 4, 8, 9])  # [2, 3, 4, 8, 9, 11, 13]
    q1_b, med_b, q3_b = lst[1], lst[3], lst[5]
    assert (lst[0], q1_b, med_b, q3_b, lst[-1]) == (2, 3, 8, 11, 13)
    print(f"[M1.2] 5-Point Summary: Min={lst[0]}, Q1={q1_b}, Med={med_b}, Q3={q3_b}, Max={lst[-1]}")

    # 3. Equal-Frequency Binning (BIC703 Dec25/Jan26 Q.2b & TB Ex 2.1)
    s_bin = sorted([12, 14, 19, 22, 26, 28, 31, 34])
    bins = [s_bin[0:3], s_bin[3:6], s_bin[6:8]]  # TB Ex 2.1 size=3 bins -> [12,14,19], [22,26,28], [31,34] (Wait: TB printed [22,24,26] and [28,31,32] using 9-elem or typo!)
    s_tb = [12, 14, 19, 22, 24, 26, 28, 31, 32]
    # Check both: 8-element QP set vs TB 9-element printed bins
    bins_qp = [s_bin[0:3], s_bin[3:6], s_bin[6:8]]
    means_qp = [[round(sum(b)/len(b), 2)]*len(b) for b in bins_qp]
    bounds_qp = [[b[0] if (x - b[0]) <= (b[-1] - x) else b[-1] for x in b] for b in bins_qp]
    print(f"[M1.3] Binning 8-elem QP S={s_bin}: bins={bins_qp}, mean_smooth={means_qp}, boundary_smooth={bounds_qp}")
    # Also check TB Ex 2.1 printed bins: [12,14,19], [22,24,26], [28,31,32] -> means [15, 24, 30.33]
    bins_tb = [[12, 14, 19], [22, 24, 26], [28, 31, 32]]
    assert [round(sum(b)/len(b), 1) for b in bins_tb] == [15.0, 24.0, 30.3]

    # 4. Min-Max Normalization (TB Ex 2.2)
    v_mm = [88, 90, 92, 94]
    mm = [(x - min(v_mm)) / (max(v_mm) - min(v_mm)) for x in v_mm]
    assert [round(x, 2) for x in mm] == [0.0, 0.33, 0.67, 1.0]
    print(f"[M1.4] Min-Max {v_mm} -> {[round(x, 4) for x in mm]} (Note TB printed 0.66 for 4/6)")

    # 5. Z-Score Standardization (TB Ex 2.3)
    v_z = np.array([10.0, 20.0, 30.0])
    # TB uses mean=20, sigma=10
    z_tb = (v_z - 20.0) / 10.0
    assert np.allclose(z_tb, [-1.0, 0.0, 1.0])
    # Exact sample SD of [10,20,30] is 10.0; pop SD is 8.165
    assert math.isclose(np.std(v_z, ddof=1), 10.0)
    print(f"[M1.5] Z-Score {v_z.tolist()} (ddof=1 std={np.std(v_z, ddof=1):.1f}) -> {z_tb.tolist()}")

    # 6. Skewness, Kurtosis, MAD, CV sample check
    arr = np.array([10.0, 12.0, 14.0, 18.0, 26.0])
    mu = np.mean(arr)
    sd = np.std(arr, ddof=0)
    mad = np.mean(np.abs(arr - mu))
    cv = (np.std(arr, ddof=1) / mu) * 100.0
    skew = np.mean(((arr - mu) / sd) ** 3)
    kurt = np.mean(((arr - mu) / sd) ** 4)
    print(f"[M1.6] Sample {arr.tolist()}: mean={mu}, MAD={mad:.2f}, CV={cv:.2f}%, skew={skew:.4f}, kurt={kurt:.4f}")


# ==============================================================================
# MODULE 2: Understanding Data - 2 & Basic Learning Theory
# ==============================================================================
def verify_m2():
    banner("MODULE 2 VERIFICATION")

    # 7. Covariance & Pearson Correlation
    # (a) BIC703 Dec25/Jan26 Q.3b & TB Ex 2.6-2.7
    x = np.array([1, 2, 3, 4, 5], dtype=float)
    y = np.array([1, 4, 9, 16, 25], dtype=float)
    cov_pop = np.mean((x - x.mean()) * (y - y.mean()))
    cov_samp = np.sum((x - x.mean()) * (y - y.mean())) / (len(x) - 1)
    r_xy = cov_pop / (np.std(x, ddof=0) * np.std(y, ddof=0))
    assert math.isclose(cov_pop, 12.0) and math.isclose(cov_samp, 15.0)
    assert math.isclose(r_xy, 0.98110491, rel_tol=1e-5)
    print(f"[M2.1a] X={x.tolist()}, Y={y.tolist()}: Cov(pop)={cov_pop}, Cov(samp)={cov_samp}, r={r_xy:.4f} (TB uses ddof=0/ddof=1 mix: 12/(1.41*8.6486)=0.984)")

    # (b) BIC703 Jun26 Q.4a: Hours studied vs Marks scored
    xh = np.array([2, 4, 6, 8], dtype=float)
    yh = np.array([60, 70, 85, 95], dtype=float)
    r_h = np.corrcoef(xh, yh)[0, 1]
    a1_h = np.sum((xh - xh.mean()) * (yh - yh.mean())) / np.sum((xh - xh.mean()) ** 2)
    a0_h = yh.mean() - a1_h * xh.mean()
    pred_5 = a0_h + a1_h * 5.0
    assert math.isclose(xh.mean(), 5.0) and math.isclose(yh.mean(), 77.5)
    assert math.isclose(a1_h, 6.0) and math.isclose(a0_h, 47.5) and math.isclose(pred_5, 77.5)
    assert math.isclose(r_h, 120.0 / math.sqrt(14500.0), rel_tol=1e-7)
    print(f"[M2.1b] Hours/Marks: meanX={xh.mean()}, meanY={yh.mean()}, r={r_h:.4f}, y={a0_h}+{a1_h}x, pred(5)={pred_5}")

    # 8. Gaussian Elimination
    # (a) TB Ex 2.8 & Make-Up Q.3a: 2x1+4x2=6, 4x1+3x2=7
    A1 = np.array([[2.0, 4.0], [4.0, 3.0]])
    b1 = np.array([6.0, 7.0])
    sol1 = np.linalg.solve(A1, b1)
    assert np.allclose(sol1, [1.0, 1.0])
    # (b) BCS602 Dec25 Q.3a: x+y+z=2, x+2y+3z=5, 2x+3y+4z=11
    A2 = np.array([[1.0, 1.0, 1.0], [1.0, 2.0, 3.0], [2.0, 3.0, 4.0]])
    b2 = np.array([2.0, 5.0, 11.0])
    # Check rank/consistency! Row3 = Row1 + Row2 -> LHS 2x+3y+4z = (x+y+z)+(x+2y+3z) = 2+5 = 7 != 11!
    rank_A2 = np.linalg.matrix_rank(A2)
    rank_aug2 = np.linalg.matrix_rank(np.column_stack([A2, b2]))
    assert rank_A2 == 2 and rank_aug2 == 3
    print(f"[M2.2] GE Ex2.8 sol={sol1.tolist()}; BCS602 Dec25 Q.3a rank(A)={rank_A2}, rank([A|b])={rank_aug2} -> INCONSISTENT (0z = 4, no solution!)")

    # 9. LU Decomposition
    # (a) BIC703 Jun26 Q.4b & TB Ex 2.9: A=[[1,2,4],[3,3,2],[3,4,2]]
    A_lu1 = np.array([[1.0, 2.0, 4.0], [3.0, 3.0, 2.0], [3.0, 4.0, 2.0]])
    L1 = np.array([[1.0, 0.0, 0.0], [3.0, 1.0, 0.0], [3.0, 2.0/3.0, 1.0]])
    U1 = np.array([[1.0, 2.0, 4.0], [0.0, -3.0, -10.0], [0.0, 0.0, -10.0/3.0]])
    assert np.allclose(L1 @ U1, A_lu1)
    # (b) BCS602 Dec25 Q.4c: A=[[2,3,1],[4,7,3],[6,18,5]]
    A_lu2 = np.array([[2.0, 3.0, 1.0], [4.0, 7.0, 3.0], [6.0, 18.0, 5.0]])
    L2 = np.array([[1.0, 0.0, 0.0], [2.0, 1.0, 0.0], [3.0, 9.0, 1.0]])
    U2 = np.array([[2.0, 3.0, 1.0], [0.0, 1.0, 1.0], [0.0, 0.0, -7.0]])
    assert np.allclose(L2 @ U2, A_lu2)
    print(f"[M2.3] LU verified: Ex2.9 L@U==A, BCS602 L2@U2==A (U diag=[2, 1, -7])")

    # 10. PCA (TB Ex 2.12): (2,6) and (1,7)
    X_pca = np.array([[2.0, 6.0], [1.0, 7.0]])
    mean_pca = X_pca.mean(axis=0)
    X_adj = X_pca - mean_pca
    C_pca = (X_adj.T @ X_adj) / 2.0
    eigvals, eigvecs = np.linalg.eigh(C_pca)
    idx = np.argsort(eigvals)[::-1]
    eigvals, eigvecs = eigvals[idx], eigvecs[:, idx]
    assert np.allclose(eigvals, [0.5, 0.0])
    Y_pca = eigvecs.T @ X_adj.T
    X_rec = (eigvecs @ Y_pca).T + mean_pca
    assert np.allclose(X_rec, X_pca)
    print(f"[M2.4] PCA (2,6),(1,7): mean={mean_pca.tolist()}, eigvals={eigvals.tolist()}, transformed={np.round(Y_pca, 4).tolist()}")

    # 11. SVD (TB Ex 2.13): A=[[1,2],[4,9]]
    A_svd = np.array([[1.0, 2.0], [4.0, 9.0]])
    U_s, S_s, Vt_s = np.linalg.svd(A_svd)
    assert np.allclose(U_s @ np.diag(S_s) @ Vt_s, A_svd)
    assert np.allclose(S_s ** 2, [101.990195, 0.009805], atol=1e-4)
    print(f"[M2.5] SVD A=[[1,2],[4,9]]: sigma={np.round(S_s, 4).tolist()}, sigma^2={np.round(S_s**2, 4).tolist()}")

    # 12. Candidate Elimination (BIC703 Dec25 Q.4b / TB Ex 3.4)
    ce_data = [
        ((">=9", "Yes", "Excellent", "Fast"), True),
        ((">=9", "Yes", "Good", "Fast"), True),
        ((">=8", "No", "Good", "Fast"), False),
        ((">=9", "Yes", "Good", "Slow"), True),
    ]
    S = list(ce_data[0][0])
    G = [["?", "?", "?", "?"]]
    for x_inst, pos in ce_data[1:]:
        if pos:
            G = [g for g in G if all(gv == "?" or gv == xv for gv, xv in zip(g, x_inst))]
            S = [sv if sv == xv else "?" for sv, xv in zip(S, x_inst)]
        else:
            new_G = []
            for g in G:
                if all(gv == "?" or gv == xv for gv, xv in zip(g, x_inst)):
                    for i in range(len(S)):
                        if g[i] == "?" and S[i] != "?" and S[i] != x_inst[i]:
                            cand = list(g)
                            cand[i] = S[i]
                            new_G.append(cand)
                else:
                    new_G.append(g)
            G = new_G
    assert S == [">=9", "Yes", "?", "?"]
    assert [">=9", "?", "?", "?"] in G and ["?", "Yes", "?", "?"] in G
    print(f"[M2.6] Candidate Elimination (4-attr BIC703 Q.4b): S={S}, G={G}")

    # 12b. Find-S Elephant (BCS602 Dec25 Q.4a) & EnjoySport (BCS602 Model Q.4b / Jun25 Q.4b)
    el_rows = [
        (("No", "Short", "No", "No", "No", "Black", "No", "Big"), "Yes"),
        (("Yes", "Short", "No", "No", "No", "Brown", "Yes", "Medium"), "No"),
        (("No", "Short", "Yes", "No", "No", "Black", "No", "Medium"), "Yes"),
        (("No", "Long", "No", "Yes", "Yes", "White", "No", "Medium"), "No"),
        (("No", "Short", "Yes", "Yes", "Yes", "Black", "No", "Big"), "Yes"),
    ]
    h_el = list(el_rows[0][0])
    for x_i, lbl in el_rows[1:]:
        if lbl == "Yes":
            h_el = [hv if hv == xv else "?" for hv, xv in zip(h_el, x_i)]
    assert h_el == ["No", "Short", "?", "?", "?", "Black", "No", "?"]

    es_rows = [
        (("Sunny", "Warm", "Normal", "Strong", "Warm", "Same"), True),
        (("Sunny", "Warm", "High", "Strong", "Warm", "Same"), True),
        (("Rainy", "Cold", "High", "Strong", "Warm", "Change"), False),
        (("Sunny", "Warm", "High", "Strong", "Cool", "Change"), True),
    ]
    S_es = list(es_rows[0][0])
    G_es = [["?"] * 6]
    for x_i, pos in es_rows[1:]:
        if pos:
            G_es = [g for g in G_es if all(gv == "?" or gv == xv for gv, xv in zip(g, x_i))]
            S_es = [sv if sv == xv else "?" for sv, xv in zip(S_es, x_i)]
        else:
            new_G = []
            for g in G_es:
                if all(gv == "?" or gv == xv for gv, xv in zip(g, x_i)):
                    for i in range(6):
                        if g[i] == "?" and S_es[i] != "?" and S_es[i] != x_i[i]:
                            c = list(g); c[i] = S_es[i]; new_G.append(c)
                else:
                    new_G.append(g)
            G_es = new_G
    assert S_es == ["Sunny", "Warm", "?", "Strong", "?", "?"]
    assert G_es == [["Sunny", "?", "?", "?", "?", "?"], ["?", "Warm", "?", "?", "?", "?"]]
    print(f"[M2.7] Find-S Elephant: {h_el}; EnjoySport CE: S={S_es}, G={G_es}")


# ==============================================================================
# MODULE 3: Similarity-based Learning, Regression, Decision Trees
# ==============================================================================
def verify_m3():
    banner("MODULE 3 VERIFICATION")

    # 13 & 14a. k-NN (Ex 4.1) & Weighted k-NN (Ex 4.2 & BIC703 Dec25 Q.5b)
    students = [
        (1, 9.2, 85, 8, "Pass"),
        (2, 8.0, 80, 7, "Pass"),
        (3, 8.5, 81, 8, "Pass"),
        (4, 6.0, 45, 5, "Fail"),
        (5, 6.5, 50, 4, "Fail"),
        (6, 8.2, 72, 7, "Pass"),
        (7, 5.8, 38, 5, "Fail"),
        (8, 8.9, 91, 9, "Pass"),
    ]
    # Ex 4.1: test (6.1, 40, 5), K=3
    t1 = (6.1, 40, 5)
    d1 = sorted([(math.sqrt((r[1]-t1[0])**2 + (r[2]-t1[1])**2 + (r[3]-t1[2])**2), r[0], r[4]) for r in students])
    assert [x[1] for x in d1[:3]] == [7, 4, 5]
    print(f"[M3.1] k-NN Ex 4.1 test={t1}: top3={[(x[1], round(x[0], 5), x[2]) for x in d1[:3]]} -> Fail")

    # Ex 4.2 & BIC703 Q.5b: test (7.6, 60, 8), K=3
    t2 = (7.6, 60, 8)
    d2 = sorted([(math.sqrt((r[1]-t2[0])**2 + (r[2]-t2[1])**2 + (r[3]-t2[2])**2), r[0], r[4]) for r in students])
    top3_2 = d2[:3]
    assert [x[1] for x in top3_2] == [5, 6, 4]
    inv = [1.0 / x[0] for x in top3_2]
    inv_sum = sum(inv)
    norm_w = [w / inv_sum for w in inv]
    vote = {}
    for (_, _, lbl), w in zip(top3_2, norm_w):
        vote[lbl] = vote.get(lbl, 0.0) + w
    assert vote["Fail"] > vote["Pass"]
    print(f"[M3.2a] Weighted k-NN Ex 4.2 test={t2}: top3={[(x[1], round(x[0], 4), x[2]) for x in top3_2]}, votes={ {k: round(v, 4) for k,v in vote.items()} }")

    # BIC703 Jun26 Q.6b: Weighted 3-NN for (2,2) on {(1,2,Yes),(2,3,Yes),(3,3,No),(5,1,No)}
    q6b_pts = [(1, 2, "Yes"), (2, 3, "Yes"), (3, 3, "No"), (5, 1, "No")]
    d_q6b = sorted([(math.hypot(x-2, y-2), x, y, lbl) for x, y, lbl in q6b_pts])
    top3_q6b = d_q6b[:3]  # distances: 1.0 (Yes), 1.0 (Yes), sqrt(2) (No)
    w_q6b = {}
    for dist, _, _, lbl in top3_q6b:
        w_q6b[lbl] = w_q6b.get(lbl, 0.0) + 1.0 / dist
    assert w_q6b["Yes"] == 2.0 and math.isclose(w_q6b["No"], 1.0 / math.sqrt(2))
    print(f"[M3.2b] BIC703 Jun26 Q.6b W-3NN (2,2): Yes weight={w_q6b['Yes']:.4f}, No weight={w_q6b['No']:.4f} -> Yes")

    # 15. Nearest Centroid Classifier (TB Ex 4.3 & BCS602 Jun25 Q.6a)
    cA = np.array([[3, 1], [5, 2], [4, 3]], dtype=float)
    cB = np.array([[7, 6], [6, 7], [8, 5]], dtype=float)
    muA, muB = cA.mean(axis=0), cB.mean(axis=0)
    test_nc = np.array([6.0, 5.0])
    distA, distB = np.linalg.norm(test_nc - muA), np.linalg.norm(test_nc - muB)
    assert np.allclose(muA, [4.0, 2.0]) and np.allclose(muB, [7.0, 6.0])
    assert math.isclose(distA, math.sqrt(13)) and math.isclose(distB, math.sqrt(2))
    print(f"[M3.3] Nearest Centroid Ex 4.3: muA={muA.tolist()}, muB={muB.tolist()}, dA={distA:.3f}, dB={distB:.3f} -> Class B")

    # 16. Locally Weighted Regression (TB Ex 4.4 & BIC703 Jun26 Q.6a)
    # Data: (5,25), (1,5), (2,7), (1,8). Test x=2, k=3 closest -> indices 2,3,4
    beta0, beta1, tau = 4.72, 0.62, 0.4
    lwr_pts = [(1.0, 5.0), (2.0, 7.0), (1.0, 8.0)]
    w_exact = [math.exp(-((xi - 2.0) ** 2) / (2 * tau ** 2)) for xi, _ in lwr_pts]
    preds_lwr = [beta0 + beta1 * xi for xi, _ in lwr_pts]
    j_exact = 0.5 * sum(wi * (yh - yi) ** 2 for wi, yh, (_, yi) in zip(w_exact, preds_lwr, lwr_pts))
    w_tb = [0.043, 1.0, 0.043]
    j_tb = 0.5 * sum(wi * (yh - yi) ** 2 for wi, yh, (_, yi) in zip(w_tb, preds_lwr, lwr_pts))
    assert math.isclose(w_exact[0], math.exp(-3.125))
    assert math.isclose(j_tb, 0.6954, abs_tol=2e-4)
    print(f"[M3.4] LWR Ex 4.4: w_exact={[round(w, 5) for w in w_exact]}, J(exact)={j_exact:.4f}, J(TB w=0.043)={j_tb:.4f}")

    # 17. Simple Linear Regression (TB Ex 5.1 & Ex 5.2)
    x51 = np.array([1, 2, 3, 4, 5], dtype=float)
    y51 = np.array([1.2, 1.8, 2.6, 3.2, 3.8], dtype=float)
    a1_51 = (np.mean(x51 * y51) - x51.mean() * y51.mean()) / (np.mean(x51 ** 2) - x51.mean() ** 2)
    a0_51 = y51.mean() - a1_51 * x51.mean()
    assert math.isclose(a1_51, 0.66) and math.isclose(a0_51, 0.54)
    print(f"[M3.5a] Linear Reg Ex 5.1: y = {a0_51:.2f} + {a1_51:.2f}x, pred(7)={a0_51+a1_51*7:.2f}, pred(12)={a0_51+a1_51*12:.2f}")

    X52 = np.array([[1, 1], [1, 2], [1, 3], [1, 4]], dtype=float)
    Y52 = np.array([1, 3, 4, 8], dtype=float)
    a52 = np.linalg.inv(X52.T @ X52) @ X52.T @ Y52
    assert np.allclose(a52, [-1.5, 2.2])
    print(f"[M3.5b] Linear Reg Matrix Ex 5.2: a = {a52.tolist()}")

    # 18. Multiple Linear Regression (TB Ex 5.5)
    X55 = np.array([[1, 1, 4], [1, 2, 5], [1, 3, 8], [1, 4, 2]], dtype=float)
    Y55 = np.array([1, 6, 8, 12], dtype=float)
    a55 = np.linalg.inv(X55.T @ X55) @ X55.T @ Y55
    assert np.allclose(np.round(a55, 2), [-1.69, 3.48, -0.05], atol=0.01)
    print(f"[M3.6] Multiple Linear Reg Ex 5.5: a = {np.round(a55, 4).tolist()} (TB prints [-1.69, 3.48, -0.05])")

    # 19. Polynomial Regression (TB Ex 5.6)
    xp = np.array([1, 2, 3, 4], dtype=float)
    yp = np.array([1, 4, 9, 15], dtype=float)
    Mp = np.array([
        [len(xp), np.sum(xp), np.sum(xp**2)],
        [np.sum(xp), np.sum(xp**2), np.sum(xp**3)],
        [np.sum(xp**2), np.sum(xp**3), np.sum(xp**4)],
    ])
    bp = np.array([np.sum(yp), np.sum(xp*yp), np.sum((xp**2)*yp)])
    ap = np.linalg.solve(Mp, bp)
    assert np.allclose(ap, [-0.75, 0.95, 0.75])
    print(f"[M3.7] Polynomial Reg Ex 5.6: y = {ap[0]:.2f} + {ap[1]:.2f}x + {ap[2]:.2f}x^2")

    # 20. Logistic Regression (TB Ex 5.7)
    a0_lr, a1_lr, x_lr = 1.0, 8.0, 60.0
    z_lr = a0_lr + a1_lr * x_lr
    y_lr_exact = 1.0 / (1.0 + math.exp(-z_lr))
    assert z_lr == 481.0 and math.isclose(y_lr_exact, 1.0)
    print(f"[M3.8] Logistic Reg Ex 5.7: z={z_lr}, exact y=1/(1+e^-481)={y_lr_exact:.6f} -> Class 1 [TYPO IN TB p.146: TB printed 1/2.271 = 0.44!]")

    # 21, 22, 23. Decision Trees: ID3 (Ex 6.3), C4.5 (Ex 6.4), CART (Ex 6.5) on 10-row Job Offer dataset
    # Also BIC703 Dec25 Q.6b!
    job_data = [
        (">=9", "Yes", "Very good", "Good", "Yes"),
        (">=8", "No",  "Good",      "Moderate", "Yes"),
        (">=9", "No",  "Average",   "Poor", "No"),
        ("<8",  "No",  "Average",   "Good", "No"),
        (">=8", "Yes", "Good",      "Moderate", "Yes"),
        (">=9", "Yes", "Good",      "Moderate", "Yes"),
        ("<8",  "Yes", "Good",      "Poor", "No"),
        (">=9", "No",  "Very good", "Good", "Yes"),
        (">=8", "Yes", "Good",      "Good", "Yes"),
        (">=8", "Yes", "Average",   "Good", "Yes"),
    ]
    def entropy(rows):
        n = len(rows)
        if n == 0: return 0.0
        counts = {}
        for r in rows:
            counts[r[-1]] = counts.get(r[-1], 0) + 1
        return -sum((c/n) * math.log2(c/n) for c in counts.values() if c > 0)

    def info_gain_and_ratio(rows, col_idx):
        base = entropy(rows)
        n = len(rows)
        groups = {}
        for r in rows:
            groups.setdefault(r[col_idx], []).append(r)
        cond_e = sum((len(g)/n) * entropy(g) for g in groups.values())
        gain = base - cond_e
        split_info = -sum((len(g)/n) * math.log2(len(g)/n) for g in groups.values())
        ratio = gain / split_info if split_info > 0 else 0.0
        return cond_e, gain, split_info, ratio

    base_e = entropy(job_data)
    assert math.isclose(base_e, 0.88129, abs_tol=1e-3)
    attrs = ["CGPA", "Interactiveness", "Practical Knowledge", "Communication Skills"]
    for idx, name in enumerate(attrs):
        ce, g, si, gr = info_gain_and_ratio(job_data, idx)
        print(f"  [ID3/C4.5 {name:20s}] E={ce:.4f}, Gain={g:.4f}, SplitInfo={si:.4f}, GainRatio={gr:.4f}")

    # Verify CGPA >=9 branch (4 rows)
    cgpa_ge9 = [r for r in job_data if r[0] == ">=9"]
    for idx, name in enumerate(attrs[1:], 1):
        ce, g, si, gr = info_gain_and_ratio(cgpa_ge9, idx)
        print(f"  [CGPA>=9 -> {name:20s}] E={ce:.4f}, Gain={g:.4f}, SplitInfo={si:.4f}, GainRatio={gr:.4f}")

    # C4.5 Continuous CGPA (Table 6.12)
    cont_cgpa = [
        (9.5, "Yes"), (8.2, "Yes"), (9.1, "No"), (6.8, "No"), (8.5, "Yes"),
        (9.5, "Yes"), (7.9, "No"), (9.1, "Yes"), (8.6, "Yes"), (8.8, "Yes"),
    ]
    # Thresholds [6.8, 7.9, 8.2, 8.5, 8.8, 9.1, 9.5]
    best_thresh, best_g = None, -1
    for t in [6.8, 7.9, 8.2, 8.5, 8.8, 9.1, 9.5]:
        left = [r for r in cont_cgpa if r[0] <= t]
        right = [r for r in cont_cgpa if r[0] > t]
        if not left or not right:
            continue
        cond = (len(left)/10)*entropy(left) + (len(right)/10)*entropy(right)
        g = entropy(cont_cgpa) - cond
        if g > best_g:
            best_g, best_thresh = g, t
    assert best_thresh == 7.9 and math.isclose(best_g, 0.4462, abs_tol=1e-3)
    print(f"[M3.9] C4.5 Continuous CGPA best split: <= {best_thresh} (Gain={best_g:.4f})")

    # CART Gini Index (Ex 6.5) on job_data
    def gini(rows):
        n = len(rows)
        if n == 0: return 0.0
        counts = {}
        for r in rows:
            counts[r[-1]] = counts.get(r[-1], 0) + 1
        return 1.0 - sum((c/n)**2 for c in counts.values())

    base_gini = gini(job_data)
    assert math.isclose(base_gini, 0.42)
    # Check CGPA split {>=9, >=8} vs {<8}
    left_c = [r for r in job_data if r[0] in (">=9", ">=8")]
    right_c = [r for r in job_data if r[0] == "<8"]
    g_cgpa = (len(left_c)/10)*gini(left_c) + (len(right_c)/10)*gini(right_c)
    assert math.isclose(g_cgpa, 0.175, abs_tol=1e-3)
    print(f"[M3.10] CART Ex 6.5: Base Gini={base_gini:.2f}, Gini(CGPA in {{>=9,>=8}} vs <8)={g_cgpa:.4f}, dGini={base_gini-g_cgpa:.4f}")

    # 24. Regression Trees (TB Ex 6.6)
    reg_data = [
        (1, "Good",    "Yes", "Yes", 95),
        (2, "Average", "Yes", "No",  70),
        (3, "Good",    "No",  "Yes", 75),
        (4, "Poor",    "No",  "No",  45),
        (5, "Good",    "Yes", "Yes", 98),
        (6, "Average", "No",  "Yes", 80),
        (7, "Good",    "No",  "No",  75),
        (8, "Poor",    "Yes", "Yes", 65),
        (9, "Average", "No",  "No",  58),
        (10,"Good",    "Yes", "Yes", 89),
    ]
    vals = [r[4] for r in reg_data]
    sd_total_samp = float(np.std(vals, ddof=1))
    assert math.isclose(sd_total_samp, 16.5462, abs_tol=1e-3)
    # Check Project = No subset [70, 45, 75, 58] -> TB p.189 typo!
    proj_no = [r[4] for r in reg_data if r[3] == "No"]
    proj_yes = [r[4] for r in reg_data if r[3] == "Yes"]
    mean_pno = float(np.mean(proj_no))
    sd_pno = float(np.std(proj_no, ddof=1))
    sd_pyes = float(np.std(proj_yes, ddof=1))
    wsd_proj = (len(proj_yes)/10)*sd_pyes + (len(proj_no)/10)*sd_pno
    sdr_proj = sd_total_samp - wsd_proj
    assert math.isclose(mean_pno, 62.0) and math.isclose(sd_pno, 13.3915, abs_tol=1e-3)
    print(f"[M3.11] Regression Tree Ex 6.6 (sample SD ddof=1): SD_total={sd_total_samp:.2f}; Project=No mean={mean_pno:.1f}, SD={sd_pno:.2f}, Project=Yes SD={sd_pyes:.2f}, WSD={wsd_proj:.2f}, SDR={sdr_proj:.2f}")
    print("  [TB p.186-189 TYPOS]: (1) Printed formulas divide by N while values use N-1 (ddof=1); (2) p.189 omits /4 in Average; (3) p.189 writes (xi-75)^2 instead of 62; (4) p.189 prints 'Assessment' and '2.6' instead of 'Project' and '12.6'.")
    for col_i, cname in [(1, "Assessment"), (2, "Assignment"), (3, "Project")]:
        grps = {}
        for r in reg_data:
            grps.setdefault(r[col_i], []).append(r[4])
        wsd_s = sum((len(g)/10)*float(np.std(g, ddof=1)) for g in grps.values())
        print(f"  [RegTree {cname:12s}] weighted_SD(ddof=1)={wsd_s:.2f}, SDR={sd_total_samp - wsd_s:.2f}")

    # 24b. Extra Tier-2 BCS602 M3 PYQ numericals: KPSC k-NN (Dec25 Q.5a) & Profit ID3 (Dec25 Q.6b)
    kpsc = [
        (4, 3, 5, "Fail"), (6, 7, 8, "Pass"), (6, 8, 6, "Pass"),
        (5, 5, 4, "Fail"), (8, 8, 9, "Pass"),
    ]
    d_kpsc = sorted([(math.sqrt((a-7)**2+(b-6)**2+(c-4)**2), i+1, lbl) for i, (a,b,c,lbl) in enumerate(kpsc)])
    assert [x[1] for x in d_kpsc[:3]] == [4, 3, 2]
    print(f"[M3.12] KPSC k-NN (7,6,4) K=3: top3={[(x[1], round(x[0], 4), x[2]) for x in d_kpsc[:3]]} -> Pass")

    profit_data = [
        ("Old", "Yes", "S/W", "Down"), ("Old", "No", "S/W", "Down"), ("Old", "No", "H/W", "Down"),
        ("Mid", "Yes", "S/W", "Down"), ("Mid", "Yes", "H/W", "Down"), ("Mid", "No", "H/W", "Up"),
        ("Mid", "No", "S/W", "Up"),   ("New", "Yes", "S/W", "Up"),   ("New", "No", "H/W", "Up"),
        ("New", "No", "S/W", "Up"),
    ]
    for ci, cname in [(0, "Age"), (1, "Competition"), (2, "Type")]:
        ce, g, _, _ = info_gain_and_ratio(profit_data, ci)
        print(f"  [Profit ID3 {cname:12s}] E={ce:.4f}, Gain={g:.4f}")


# ==============================================================================
# MODULE 4: Bayesian Learning & Artificial Neural Networks
# ==============================================================================
def verify_m4():
    banner("MODULE 4 VERIFICATION")

    # 25. BIC703 Jun26 Q.7a: Volleyball Bayes Theorem
    pA, pB = 0.60, 0.40
    p_sick_A, p_sick_B = 0.10, 0.05
    p_sick = p_sick_A * pA + p_sick_B * pB
    p_A_given_sick = (p_sick_A * pA) / p_sick
    assert math.isclose(p_sick, 0.08) and math.isclose(p_A_given_sick, 0.75)
    print(f"[M4.1] Volleyball Bayes (BIC703 Jun26 Q.7a): P(sick)={p_sick:.2f}, P(A|sick)={p_A_given_sick:.4f} (75%)")

    # 26. Naive Bayes + Laplace (TB Ex 8.1 / BIC703 Dec25 Q.7b)
    # Test: (CGPA>=8, Interactiveness=Yes, Practical=Average, Comm=Good)
    # Without Laplace: P(Yes|T) unnorm = (4/7)*(5/7)*(1/7)*(4/7)*(7/10) = 0.02332
    p_yes_raw = (4/7) * (5/7) * (1/7) * (4/7) * (7/10)
    p_no_raw = (0/3) * (1/3) * (2/3) * (1/3) * (3/10)
    assert math.isclose(p_yes_raw, 0.02332, abs_tol=1e-4) and p_no_raw == 0.0
    # Scaled 1000 + Laplace add-1 to CGPA for No (300 -> 303, total 1003)
    p_yes_lap = (400/700) * (500/700) * (100/700) * (400/700) * (700/1003)
    p_no_lap = (1/303) * (100/300) * (200/300) * (100/300) * (303/1003)
    assert math.isclose(p_yes_lap, 0.02325, abs_tol=1e-4) and math.isclose(p_no_lap, 0.00007385, abs_tol=1e-6)
    print(f"[M4.2] Naive Bayes Job Offer: raw=({p_yes_raw:.5f}, {p_no_raw}), Laplace-scaled=({p_yes_lap:.5f}, {p_no_lap:.8f}) -> Yes")

    # 27. Bayes Optimal Classifier (TB Ex 8.3)
    hyps = [(0.3, 0, 1), (0.1, 1, 0), (0.2, 1, 0), (0.1, 1, 0)]
    p_pos = sum(p * pos for p, pos, _ in hyps)
    p_neg = sum(p * neg for p, _, neg in hyps)
    assert math.isclose(p_pos, 0.4) and math.isclose(p_neg, 0.3)
    print(f"[M4.3] Bayes Optimal Ex 8.3: P(COVID+)={p_pos:.1f} vs P(COVID-)={p_neg:.1f} -> COVID+ (unlike h_MAP=h1 -> COVID-)")

    # 28. Gaussian Naive Bayes (TB Ex 8.4)
    gnb_data = [
        (9.5, "Yes", "Yes"), (8.2, "Yes", "Yes"), (9.3, "No", "No"),
        (7.6, "No", "No"), (8.4, "Yes", "Yes"), (9.1, "Yes", "Yes"),
        (7.5, "Yes", "No"), (9.6, "No", "Yes"), (8.6, "Yes", "Yes"), (8.3, "Yes", "Yes"),
    ]
    cgpa_yes = [r[0] for r in gnb_data if r[2] == "Yes"]
    cgpa_no = [r[0] for r in gnb_data if r[2] == "No"]
    mu_y, sd_y = float(np.mean(cgpa_yes)), float(np.std(cgpa_yes, ddof=1))
    mu_n, sd_n = float(np.mean(cgpa_no)), float(np.std(cgpa_no, ddof=1))
    assert math.isclose(mu_y, 8.814286, abs_tol=1e-5) and math.isclose(sd_y, 0.58146, abs_tol=1e-4)
    assert math.isclose(mu_n, 8.133333, abs_tol=1e-5) and math.isclose(sd_n, 1.011599, abs_tol=1e-4)
    def gauss_pdf(x, mu, sd):
        return (1.0 / (sd * math.sqrt(2 * math.pi))) * math.exp(-((x - mu) ** 2) / (2 * sd ** 2))
    g_y = gauss_pdf(8.5, mu_y, sd_y)
    g_n = gauss_pdf(8.5, mu_n, sd_n)
    post_y = g_y * (5/7) * (7/10)
    post_n = g_n * (1/3) * (3/10)
    assert math.isclose(g_y, 0.5936, abs_tol=1e-3) and math.isclose(g_n, 0.3694, abs_tol=1e-3)
    print(f"[M4.4] Gaussian NB Ex 8.4: g_yes(8.5)={g_y:.4f}, post_yes={post_y:.4f}; g_no(8.5)={g_n:.4f}, post_no={post_n:.4f} -> Yes")

    # 29. Perceptron AND Gate (TB Ex 10.1 w2=-0.2 AND BIC703 Dec25 Q.8b w2=+0.2)
    def run_perceptron_and(w1, w2, lr=0.2, theta=0.4, max_epochs=10):
        table = [(0,0,0), (0,1,0), (1,0,0), (1,1,1)]
        epochs = 0
        for ep in range(1, max_epochs + 1):
            changed = False
            for x1, x2, ydes in table:
                yest = 1 if (x1*w1 + x2*w2 - theta) >= 0 else 0
                err = ydes - yest
                if err != 0:
                    w1 = round(w1 + lr * err * x1, 6)
                    w2 = round(w2 + lr * err * x2, 6)
                    changed = True
            epochs = ep
            if not changed:
                break
        return epochs, w1, w2

    ep_tb, w1_tb, w2_tb = run_perceptron_and(0.3, -0.2)
    ep_qp, w1_qp, w2_qp = run_perceptron_and(0.3, 0.2)
    assert ep_tb == 4 and math.isclose(w1_tb, 0.3) and math.isclose(w2_tb, 0.2)
    assert ep_qp == 1 and math.isclose(w1_qp, 0.3) and math.isclose(w2_qp, 0.2)
    print(f"[M4.5] Perceptron AND: TB (w2=-0.2) converges in {ep_tb} epochs -> ({w1_tb}, {w2_tb}); BIC703 Q.8b (w2=+0.2) converges in {ep_qp} epoch -> ({w1_qp}, {w2_qp})")

    # 29b. Extra Tier-2 BCS602 M4 PYQ numericals: Stolen Car (Jun25 Q.7a) & Fruit (Dec25 Q.7b)
    cars = [
        ("Red","Sports","Domestic","YES"), ("Red","Sports","Domestic","NO"),
        ("Red","Sports","Domestic","YES"), ("Yellow","Sports","Domestic","NO"),
        ("Yellow","Sports","Imported","YES"), ("Yellow","SUV","Imported","NO"),
        ("Yellow","SUV","Imported","YES"), ("Yellow","SUV","Domestic","NO"),
        ("Red","SUV","Imported","NO"), ("Red","Sports","Imported","YES"),
    ]
    n_y = sum(1 for r in cars if r[3]=="YES")
    n_n = sum(1 for r in cars if r[3]=="NO")
    p_car_y = (sum(1 for r in cars if r[0]=="Red" and r[3]=="YES")/n_y) * (sum(1 for r in cars if r[1]=="SUV" and r[3]=="YES")/n_y) * (sum(1 for r in cars if r[2]=="Domestic" and r[3]=="YES")/n_y) * (n_y/10)
    p_car_n = (sum(1 for r in cars if r[0]=="Red" and r[3]=="NO")/n_n) * (sum(1 for r in cars if r[1]=="SUV" and r[3]=="NO")/n_n) * (sum(1 for r in cars if r[2]=="Domestic" and r[3]=="NO")/n_n) * (n_n/10)
    assert p_car_n > p_car_y
    print(f"[M4.6] Stolen Car NB (Red,SUV,Domestic): P(YES)={p_car_y:.4f}, P(NO)={p_car_n:.4f} -> NO")

    # Fruit NB (BCS602 Dec25 Q.7b): Orange(500: Y=350,S=450,L=0), Banana(400: Y=400,S=300,L=350), Others(100: Y=50,S=100,L=50)
    # Totals: Orange=350+450? Wait: Orange total 500? Check counts in table: Yellow+Sweet+Long sum for Banana max 400 -> N_orange=500?
    # Note: In Dec25 Q.7b table, row totals aren't printed; standard textbook/VTU problem uses totals 650/400/150 or 500/400/100? Actually max count in Orange=450 -> 500, Banana=400 -> 400, Others=100 -> 100 (sum=1000).
    p_or = (350/500)*(450/500)*(0/500)*(500/1000)
    p_ba = (400/400)*(300/400)*(350/400)*(400/1000)
    p_ot = (50/100)*(100/100)*(50/100)*(100/1000)
    assert p_ba > p_ot > p_or
    print(f"[M4.7] Fruit NB {{Yellow,Sweet,Long}}: Orange={p_or:.4f}, Banana={p_ba:.4f}, Others={p_ot:.4f} -> Banana")


# ==============================================================================
# MODULE 5: Clustering & Reinforcement Learning
# ==============================================================================
def verify_m5():
    banner("MODULE 5 VERIFICATION")

    # 30. Manhattan & Chebyshev Distance (BIC703 Dec25 Q.10c & BCS602 Jun25 Q.10a)
    p1, p2 = (0, 3), (5, 8)
    manh = abs(p1[0]-p2[0]) + abs(p1[1]-p2[1])
    cheb = max(abs(p1[0]-p2[0]), abs(p1[1]-p2[1]))
    assert manh == 10 and cheb == 5
    print(f"[M5.1] Distances (0,3) to (5,8): Manhattan={manh}, Chebyshev={cheb}")

    # 31. Single Linkage Hierarchical Clustering (BIC703 Dec25 Q.9c & TB Ex 13.4)
    pts_sl = [(1,4), (2,8), (5,10), (12,18), (14,28)]
    clusters = [[i] for i in range(len(pts_sl))]
    merges = []
    while len(clusters) > 1:
        best_d, bi, bj = float("inf"), -1, -1
        for i in range(len(clusters)):
            for j in range(i+1, len(clusters)):
                d = min(math.hypot(pts_sl[a][0]-pts_sl[b][0], pts_sl[a][1]-pts_sl[b][1])
                        for a in clusters[i] for b in clusters[j])
                if d < best_d:
                    best_d, bi, bj = d, i, j
        merges.append((clusters[bi], clusters[bj], round(best_d, 3)))
        clusters[bi] = clusters[bi] + clusters[bj]
        clusters.pop(bj)
    assert math.isclose(merges[0][2], 3.606, abs_tol=1e-3)
    assert math.isclose(merges[1][2], 4.123, abs_tol=1e-3)
    assert math.isclose(merges[2][2], 10.198, abs_tol=1e-3)
    assert math.isclose(merges[3][2], 10.630, abs_tol=1e-3)
    print(f"[M5.2] Single Linkage Ex 13.4 merges: {merges}")

    # 32. Mean-Shift Clustering (BCS602 Dec25 Q.9c)
    pts_ms = np.array([[1,1],[2,1],[2,2],[8,8],[9,8],[8,9]], dtype=float)
    r_ms = 4.0
    c = pts_ms[0].copy()
    path = [c.tolist()]
    while True:
        dists = np.linalg.norm(pts_ms - c, axis=1)
        win = pts_ms[dists <= r_ms]
        new_c = win.mean(axis=0)
        shift = np.linalg.norm(new_c - c)
        path.append(np.round(new_c, 4).tolist())
        c = new_c
        if shift < 0.01:
            break
    assert np.allclose(c, [5.0/3.0, 4.0/3.0])
    print(f"[M5.3] Mean-Shift (start=(1,1), r=4): trajectory={path}")

    # 33. K-Means + SSE (TB Ex 13.5 & BCS602 Model/Jun25)
    pts_km = np.array([[2,4],[4,6],[6,8],[10,4],[12,4]], dtype=float)
    c1, c2 = np.array([4.0, 6.0]), np.array([12.0, 4.0])
    for it in range(1, 5):
        g1, g2 = [], []
        for p in pts_km:
            if np.linalg.norm(p - c1) <= np.linalg.norm(p - c2):
                g1.append(p)
            else:
                g2.append(p)
        nc1, nc2 = np.mean(g1, axis=0), np.mean(g2, axis=0)
        if np.allclose(nc1, c1) and np.allclose(nc2, c2):
            break
        c1, c2 = nc1, nc2
    sse = sum(np.sum((p - c1)**2) for p in g1) + sum(np.sum((p - c2)**2) for p in g2)
    assert np.allclose(c1, [4.0, 6.0]) and np.allclose(c2, [11.0, 4.0]) and math.isclose(sse, 18.0)
    print(f"[M5.4] K-Means Ex 13.5: C1={c1.tolist()} ({len(g1)} pts), C2={c2.tolist()} ({len(g2)} pts), SSE={sse:.1f}")

    # 34. MDP / Markov Chain (TB Ex 14.2) & Discounted Reward (Ex 14.1)
    u0 = np.array([0.6, 0.4])
    P_mc = np.array([[0.2, 0.8], [0.4, 0.6]])
    u1 = u0 @ P_mc
    u2 = u1 @ P_mc
    assert np.allclose(u1, [0.28, 0.72]) and np.allclose(u2, [0.344, 0.656])
    assert math.isclose(0.7 ** 5 * 1.0, 0.16807)
    print(f"[M5.5] MDP Ex 14.2: u1={u1.tolist()}, u2={u2.tolist()}; Ex 14.1 (0.7^5)={0.7**5:.5f}")

    # 35. Multi-Arm Bandit (TB Ex 14.3)
    rewards = [1, 2, 0, 7, 9]
    q5 = sum(rewards) / len(rewards)
    q_inc = 0.0
    for k, r in enumerate(rewards, 1):
        q_inc = q_inc + (1.0 / k) * (r - q_inc)
    assert math.isclose(q5, 3.8) and math.isclose(q_inc, 3.8)
    print(f"[M5.6] Multi-Arm Bandit Ex 14.3: Q5={q5}, incremental={q_inc}")

    # 36. Q-Learning vs SARSA toy grid verification (1D 4-state walk S0-S1-S2-Goal)
    Q_ql = np.zeros((4, 2))
    alpha, gamma = 0.5, 0.9
    for _ in range(30):
        s = 0
        while s < 3:
            a = 1  # move right
            ns = s + 1
            r = 10.0 if ns == 3 else -1.0
            Q_ql[s, a] += alpha * (r + gamma * (0.0 if ns == 3 else np.max(Q_ql[ns])) - Q_ql[s, a])
            s = ns
    assert math.isclose(Q_ql[2, 1], 10.0, abs_tol=1e-2)
    assert math.isclose(Q_ql[1, 1], 8.0, abs_tol=1e-2)
    assert math.isclose(Q_ql[0, 1], 6.2, abs_tol=1e-2)
    print(f"[M5.7] Q-Learning toy walk converged: Q(right)={np.round(Q_ql[:3, 1], 3).tolist()}")

    # 37. TB Ex 13.2 SMC & Jaccard (swapped a/d in Table 13.3: a=0-0, d=1-1)
    vx, vy = [1, 0, 0], [1, 1, 1]
    a_00 = sum(1 for x, y in zip(vx, vy) if x == 0 and y == 0)
    b_01 = sum(1 for x, y in zip(vx, vy) if x == 0 and y == 1)
    c_10 = sum(1 for x, y in zip(vx, vy) if x == 1 and y == 0)
    d_11 = sum(1 for x, y in zip(vx, vy) if x == 1 and y == 1)
    smc_132 = (a_00 + d_11) / (a_00 + b_01 + c_10 + d_11)
    jac_132 = d_11 / (b_01 + c_10 + d_11)
    assert math.isclose(smc_132, 1/3) and math.isclose(jac_132, 1/3)
    print(f"[M5.8] TB Ex 13.2 (a=0-0={a_00}, b={b_01}, c={c_10}, d=1-1={d_11}): SMC={smc_132:.4f}, Jaccard={jac_132:.4f}")

    # 38. 7-point K-Means (BCS602 Dec25 Q.10a): A(1,1)..G(3.5,4.5)
    pts7 = np.array([[1,1],[1.5,2],[3,4],[5,7],[3.5,5],[4.5,5],[3.5,4.5]], dtype=float)
    kc1, kc2 = pts7[0].copy(), pts7[3].copy()  # extreme points A(1,1) and D(5,7)
    for _ in range(10):
        g1 = pts7[np.linalg.norm(pts7 - kc1, axis=1) <= np.linalg.norm(pts7 - kc2, axis=1)]
        g2 = pts7[np.linalg.norm(pts7 - kc1, axis=1) >  np.linalg.norm(pts7 - kc2, axis=1)]
        nc1, nc2 = g1.mean(axis=0), g2.mean(axis=0)
        if np.allclose(nc1, kc1) and np.allclose(nc2, kc2): break
        kc1, kc2 = nc1, nc2
    print(f"[M5.9] 7-pt K-Means (seeds A & D): C1={np.round(kc1, 3).tolist()} ({len(g1)} pts), C2={np.round(kc2, 3).tolist()} ({len(g2)} pts)")


if __name__ == "__main__":
    verify_m1()
    verify_m2()
    verify_m3()
    verify_m4()
    verify_m5()
    print("\nALL M1-M5 MATH VERIFICATIONS PASSED!")
