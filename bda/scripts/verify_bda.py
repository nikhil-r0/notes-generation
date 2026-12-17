"""
Deterministic verification suite for VTU BDA (BCS714D) M1-M5 quantitative traces,
code outputs, and TB2 Ch 9.4 PageRank iterations.
"""

import math


def pagerank_tb2(
    adj: dict[str, list[str]],
    alpha: float = 0.15,
    e_vec: dict[str, float] | None = None,
    margin: float = 0.001,
    max_iter: int = 50,
):
    """
    Raj Kamal (TB2 Section 9.4.3, Eq. 9.25-9.26) PageRank formulation:
        R_raw(v) = (1 - alpha) * sum_{u in PA(v)} (R(u) / ch(u)) + alpha * E(v)
        R_new(v) = nc * R_raw(v), where nc = 1 / sum_v R_raw(v)
    Stops when max_v |R_new(v) - R(v)| <= margin (default 0.001).
    """
    nodes = sorted(adj.keys())
    n = len(nodes)
    parents = {v: [] for v in nodes}
    out_deg = {u: len(adj[u]) for u in nodes}
    for u, nbrs in adj.items():
        for v in nbrs:
            parents[v].append(u)

    if e_vec is None:
        e_vec = {v: 1.0 / n for v in nodes}

    r = {v: 1.0 / n for v in nodes}
    history = [(0, 1.0, dict(r), 0.0)]

    for it in range(1, max_iter + 1):
        raw = {}
        for v in nodes:
            in_sum = sum(r[u] / out_deg[u] for u in parents[v] if out_deg[u] > 0)
            raw[v] = (1.0 - alpha) * in_sum + alpha * e_vec[v]
        total_raw = sum(raw.values())
        nc = 1.0 / total_raw
        r_new = {v: nc * raw[v] for v in nodes}
        delta = max(abs(r_new[v] - r[v]) for v in nodes)
        history.append((it, nc, dict(r_new), delta))
        r = r_new
        if delta <= margin:
            break
    return history


def verify_m2_mapreduce():
    # WordCount trace from BIS701/BCS714D example
    lines = ["Hadoop is big data", "Big data is Hadoop"]
    mapped = []
    for line in lines:
        for w in line.split():
            mapped.append((w, 1))
    # Case-sensitive vs case-folded verification
    grouped = {}
    for k, v in mapped:
        grouped.setdefault(k, []).append(v)
    reduced = {k: sum(vs) for k, vs in sorted(grouped.items())}
    assert reduced == {"Big": 1, "Hadoop": 2, "big": 1, "data": 2, "is": 2}
    print("[M2] MapReduce WordCount exact trace verified:", reduced)


def verify_m5_pagerank_smoke():
    # Smoke test on 4-node directed graph matching m5_pagerank_graph.png
    g = {
        "A": ["B", "C"],
        "B": ["C"],
        "C": ["A"],
        "D": ["C"],
    }
    hist = pagerank_tb2(g, alpha=0.15, margin=0.001)
    for it, nc, ranks, delta in hist:
        print(f"  iter {it}: nc={nc:.4f}, delta={delta:.6f}, ranks=" +
              str({k: round(v, 4) for k, v in ranks.items()}))
    last_it, nc, ranks, delta = hist[-1]
    assert math.isclose(sum(ranks.values()), 1.0, rel_tol=1e-9)
    assert delta <= 0.001
    print(f"[M5] TB2 PageRank converged in {last_it} iters (nc={nc:.4f}, delta={delta:.6f})")


def verify_m5_naive_bayes():
    # Multinomial Naive Bayes spam classification numerical example (TB2 Eq. 9.15-9.17)
    # Priors: P(Spam)=0.4, P(Ham)=0.6
    # Word likelihoods (Laplace-smoothed):
    #   "free": P(free|Spam)=0.20, P(free|Ham)=0.02
    #   "offer": P(offer|Spam)=0.15, P(offer|Ham)=0.03
    #   "meeting": P(meeting|Spam)=0.01, P(meeting|Ham)=0.12
    # Classify doc d = ("free", "offer")
    score_spam = 0.4 * 0.20 * 0.15
    score_ham = 0.6 * 0.02 * 0.03
    log_spam = math.log10(0.4) + math.log10(0.20) + math.log10(0.15)
    log_ham = math.log10(0.6) + math.log10(0.02) + math.log10(0.03)
    assert math.isclose(score_spam, 0.012, rel_tol=1e-9)
    assert math.isclose(score_ham, 0.00036, rel_tol=1e-9)
    assert score_spam > score_ham and log_spam > log_ham
    print(f"[M5] Naive Bayes MAP verified: P_unnorm(Spam)={score_spam:.5f} (log10={log_spam:.4f}) > "
          f"P_unnorm(Ham)={score_ham:.5f} (log10={log_ham:.4f}) -> Spam")


if __name__ == "__main__":
    verify_m2_mapreduce()
    verify_m5_pagerank_smoke()
    verify_m5_naive_bayes()
