"""
Generate ultra-clean, overlapping-text-free diagrams via matplotlib for any
textbook figures whose scan crops overlapped adjacent paragraphs, plus extra
illustrative plots (LWR local curves, Polynomial fit) for learn-from-scratch notes.
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ASSETS = "/mnt/extra-maal/notes-generation/assets"
plt.rcParams.update({"font.size": 9.5, "font.family": "sans-serif"})


def box(ax, x, y, w, h, text, fc="#eff6ff", ec="#1d4ed8", fontsize=8.5, bold=True):
    r = patches.FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.06",
                               fc=fc, ec=ec, lw=1.4, zorder=3)
    ax.add_patch(r)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize,
            fontweight="bold" if bold else "normal", zorder=4)


def arrow(ax, x1, y1, x2, y2, label="", lx=0, ly=0, rad=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color="#334155", lw=1.3,
                                connectionstyle=f"arc3,rad={rad}"), zorder=2)
    if label:
        ax.text((x1+x2)/2 + lx, (y1+y2)/2 + ly, label, ha="center", va="center",
                fontsize=8, bbox=dict(fc="white", ec="none", pad=1), zorder=5)


def make_m3_clean():
    # 1. Regression Types Taxonomy (Fig 5.3)
    fig, ax = plt.subplots(figsize=(7.6, 3.2), dpi=220)
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
    box(ax, 5.0, 4.4, 2.4, 0.7, "Regression\nMethods", "#dbeafe", "#1e3a8a", 9.5)
    box(ax, 2.0, 2.7, 2.2, 0.7, "Linear Regression\nMethods", "#eff6ff")
    box(ax, 5.2, 2.7, 2.0, 0.7, "Non-Linear\nRegression", "#eff6ff")
    box(ax, 8.2, 2.7, 2.0, 0.7, "Logistic\nRegression", "#fef3c7", "#b45309")
    box(ax, 1.1, 0.9, 1.9, 0.75, "Simple Linear\nRegression", "#f8fafc", "#475569", 8)
    box(ax, 3.3, 0.9, 2.0, 0.75, "Multiple Linear\nRegression", "#f8fafc", "#475569", 8)
    box(ax, 5.6, 0.9, 2.0, 0.75, "Polynomial\nRegression", "#f8fafc", "#475569", 8)
    arrow(ax, 4.2, 4.0, 2.2, 3.1)
    arrow(ax, 5.0, 4.0, 5.2, 3.1)
    arrow(ax, 5.8, 4.0, 8.0, 3.1)
    arrow(ax, 1.6, 2.3, 1.1, 1.35)
    arrow(ax, 2.4, 2.3, 3.2, 1.35)
    arrow(ax, 5.2, 2.3, 5.6, 1.35)
    ax.set_title("Classification of Regression Methods (TB Fig. 5.3)", fontsize=10, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m3_fig5_3_reg_types.png")); plt.close(fig)

    # 2. DT Node Symbols (Fig 6.1)
    fig, ax = plt.subplots(figsize=(4.4, 2.8), dpi=220)
    ax.set_xlim(0, 6); ax.set_ylim(0, 4.5); ax.axis("off")
    ax.add_patch(patches.Circle((1.3, 3.5), 0.42, fc="#eff6ff", ec="#1d4ed8", lw=1.6))
    ax.text(3.7, 3.5, "Root Node (Topmost Test)", va="center", fontsize=9, fontweight="bold")
    pts = [[1.3, 2.6], [1.9, 2.1], [1.3, 1.6], [0.7, 2.1]]
    ax.add_patch(patches.Polygon(pts, fc="#fef3c7", ec="#b45309", lw=1.6))
    ax.text(3.7, 2.1, "Decision / Internal Node", va="center", fontsize=9, fontweight="bold")
    ax.add_patch(patches.FancyBboxPatch((0.8, 0.45), 1.0, 0.55, boxstyle="round,pad=0.04", fc="#dcfce7", ec="#15803d", lw=1.5))
    ax.text(3.7, 0.72, "Leaf / Terminal Node (Class)", va="center", fontsize=9, fontweight="bold")
    ax.set_title("Decision Tree Node Symbols (TB Fig. 6.1)", fontsize=9.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m3_fig6_1_dt_symbols.png")); plt.close(fig)

    # 3. Simple DT Example (Fig 6.2)
    fig, ax = plt.subplots(figsize=(5.6, 3.2), dpi=220)
    ax.set_xlim(0, 8); ax.set_ylim(0, 4.8); ax.axis("off")
    ax.add_patch(patches.Circle((4.0, 3.9), 0.52, fc="#eff6ff", ec="#1d4ed8", lw=1.6))
    ax.text(4.0, 3.9, "Assessment", ha="center", va="center", fontsize=8.5, fontweight="bold")
    box(ax, 1.8, 2.2, 1.4, 0.58, "Pass", "#dcfce7", "#15803d", 9)
    pts = [[5.8, 2.75], [6.8, 2.2], [5.8, 1.65], [4.8, 2.2]]
    ax.add_patch(patches.Polygon(pts, fc="#fef3c7", ec="#b45309", lw=1.5))
    ax.text(5.8, 2.2, "Assignment", ha="center", va="center", fontsize=8, fontweight="bold")
    box(ax, 4.4, 0.65, 1.3, 0.55, "Pass", "#dcfce7", "#15803d", 9)
    box(ax, 7.1, 0.65, 1.3, 0.55, "Fail", "#fee2e2", "#b91c1c", 9)
    arrow(ax, 3.55, 3.55, 2.1, 2.55, r"$\geq 50$", -0.25, 0.1)
    arrow(ax, 4.45, 3.55, 5.5, 2.65, r"$< 50$", 0.25, 0.1)
    arrow(ax, 5.35, 1.85, 4.55, 1.0, "Yes", -0.25, 0.05)
    arrow(ax, 6.25, 1.85, 6.95, 1.0, "No", 0.25, 0.05)
    ax.set_title("Illustration of a Decision Tree (TB Fig. 6.2)", fontsize=9.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m3_fig6_2_dt_example.png")); plt.close(fig)

    # 4. LWR vs Global OLS & Polynomial Fit (Extra intuitive plots for M3)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.1), dpi=220)
    x_d = np.array([1, 2, 3, 4, 5, 6, 7], dtype=float)
    y_d = np.array([2.1, 4.2, 5.6, 5.9, 4.8, 3.1, 1.8])
    m, b = np.polyfit(x_d, y_d, 1)
    xs = np.linspace(0.8, 7.2, 120)
    # LWR curve using Gaussian kernel tau=1.0
    tau = 1.1
    y_lwr = []
    for xq in xs:
        w = np.exp(-((x_d - xq) ** 2) / (2 * tau ** 2))
        Xmat = np.column_stack([np.ones_like(x_d), x_d])
        W = np.diag(w)
        beta = np.linalg.solve(Xmat.T @ W @ Xmat, Xmat.T @ W @ y_d)
        y_lwr.append(beta[0] + beta[1] * xq)
    ax1.scatter(x_d, y_d, color="#1d4ed8", s=34, label="Data")
    ax1.plot(xs, m*xs + b, "--", color="#64748b", lw=1.5, label="Global Linear Fit")
    ax1.plot(xs, y_lwr, color="#dc2626", lw=2.1, label="LWR Curve ($\\tau=1.1$)")
    ax1.set_title("Global OLS vs. Locally Weighted Regression", fontsize=9.2, fontweight="bold")
    ax1.set_xlabel("$x$"); ax1.set_ylabel("$y$"); ax1.legend(fontsize=7.8); ax1.grid(alpha=0.25, ls="--")

    xp = np.array([1, 2, 3, 4], dtype=float)
    yp = np.array([1, 4, 9, 15], dtype=float)
    xp_line = np.linspace(0.7, 4.3, 80)
    ax2.scatter(xp, yp, color="#1d4ed8", s=40, zorder=5, label="Sample Data (Ex. 5.6)")
    ax2.plot(xp_line, -0.75 + 0.95*xp_line + 0.75*(xp_line**2), color="#059669", lw=2.1,
             label="$\\hat{y}=-0.75+0.95x+0.75x^2$")
    ax2.set_title("Example 5.6: 2nd-Degree Polynomial Fit", fontsize=9.2, fontweight="bold")
    ax2.set_xlabel("$x$"); ax2.set_ylabel("$y$"); ax2.legend(fontsize=7.8); ax2.grid(alpha=0.25, ls="--")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m3_lwr_poly.png")); plt.close(fig)


def make_m4_clean():
    # 1. Biological vs Artificial Neuron (Clean side-by-side)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.2), dpi=220)
    ax1.set_xlim(0, 10); ax1.set_ylim(0, 6); ax1.axis("off")
    ax1.add_patch(patches.Circle((3.8, 3.0), 1.0, fc="#eff6ff", ec="#1d4ed8", lw=1.8))
    ax1.text(3.8, 3.0, "Soma\n(Cell Body)", ha="center", va="center", fontsize=8.5, fontweight="bold")
    for yy in [4.5, 3.6, 2.4, 1.5]:
        ax1.plot([1.2, 2.9], [yy, 3.0 + (yy-3.0)*0.45], color="#334155", lw=1.8)
    ax1.text(1.0, 5.1, "Dendrites\n(Inputs)", fontsize=8.5, fontweight="bold")
    ax1.plot([4.8, 7.6], [3.0, 3.0], color="#b45309", lw=2.4)
    ax1.text(6.2, 3.45, "Axon", ha="center", fontsize=8.5, fontweight="bold")
    ax1.add_patch(patches.Circle((8.1, 3.0), 0.35, fc="#fef3c7", ec="#b45309", lw=1.4))
    ax1.text(8.1, 2.1, "Synapse\n(Output)", ha="center", fontsize=8.5, fontweight="bold")
    ax1.set_title("Biological Neuron (TB Fig. 10.1)", fontsize=9.5, fontweight="bold")

    ax2.set_xlim(0, 10); ax2.set_ylim(0, 6); ax2.axis("off")
    for idx, (yy, lbl, wlbl) in enumerate([(4.7, "$x_1$", "$w_1$"), (3.5, "$x_2$", "$w_2$"), (1.5, "$x_n$", "$w_n$")]):
        ax2.text(0.8, yy, lbl, ha="center", va="center", fontsize=10, fontweight="bold")
        arrow(ax2, 1.2, yy, 3.3, 3.0, wlbl, 0.0, 0.25)
    ax2.text(0.8, 2.5, "...", ha="center", fontsize=12)
    ax2.add_patch(patches.Circle((4.1, 3.0), 0.85, fc="#eff6ff", ec="#1d4ed8", lw=1.8))
    ax2.text(4.1, 3.0, "$\\Sigma x_i w_i$", ha="center", va="center", fontsize=9.5, fontweight="bold")
    box(ax2, 6.7, 3.0, 1.6, 1.1, "Activation\n$f(x)$", "#dcfce7", "#15803d", 8.5)
    arrow(ax2, 4.95, 3.0, 5.85, 3.0, "Net", 0, 0.3)
    arrow(ax2, 6.7, 4.8, 6.7, 3.6, "", 0, 0)
    ax2.text(6.7, 5.1, "Threshold $\\theta$ / Bias", ha="center", fontsize=8.5, fontweight="bold")
    arrow(ax2, 7.55, 3.0, 9.0, 3.0, "$Y$", 0, 0.3)
    ax2.set_title("McCulloch-Pitts & Perceptron Neuron (Figs. 10.3/10.5)", fontsize=9.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m4_neurons_clean.png")); plt.close(fig)

    # 2. FFNN, MLP, Feedback NN (3 clean panels)
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.3), dpi=220)
    def draw_net(ax, layers, title, feedback=False):
        ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
        xs = np.linspace(1.8, 8.2, len(layers))
        coords = []
        for lx, n in zip(xs, layers):
            ys = np.linspace(4.7, 1.3, n) if n > 1 else [3.0]
            coords.append([(lx, ly) for ly in ys])
        for l_idx in range(len(coords) - 1):
            for (x1, y1) in coords[l_idx]:
                for (x2, y2) in coords[l_idx + 1]:
                    ax.annotate("", xy=(x2-0.38, y2), xytext=(x1+0.38, y1),
                                arrowprops=dict(arrowstyle="->", color="#64748b", lw=1.0), zorder=2)
        if feedback and len(coords) >= 3:
            for (hx, hy) in coords[1]:
                for (ox, oy) in coords[2]:
                    ax.annotate("", xy=(hx, hy+0.38), xytext=(ox, oy+0.38),
                                arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.1, ls="--",
                                                connectionstyle="arc3,rad=0.35"), zorder=2)
            ax.text(6.6, 5.4, "Feedback", color="#dc2626", fontsize=8, fontweight="bold", ha="center")
        colors = ["#dbeafe", "#fef3c7", "#dcfce7"]
        for li, pts in enumerate(coords):
            col = colors[0] if li == 0 else (colors[2] if li == len(coords)-1 else colors[1])
            for ni, (px, py) in enumerate(pts):
                ax.add_patch(patches.Circle((px, py), 0.36, fc=col, ec="#1e293b", lw=1.3, zorder=3))
                lbl = f"$x_{ni+1}$" if li == 0 else (f"$y_{ni+1}$" if li == len(coords)-1 else f"$h_{ni+1}$")
                ax.text(px, py, lbl, ha="center", va="center", fontsize=7.5, fontweight="bold", zorder=4)
        ax.text(xs[0], 0.45, "Input", ha="center", fontsize=8)
        if len(xs) > 2: ax.text(xs[1], 0.45, "Hidden", ha="center", fontsize=8)
        ax.text(xs[-1], 0.45, "Output", ha="center", fontsize=8)
        ax.set_title(title, fontsize=9, fontweight="bold")

    draw_net(axes[0], [3, 1], "Feed-Forward NN (Single Layer)")
    draw_net(axes[1], [3, 4, 2], "Multi-Layer Perceptron (MLP)")
    draw_net(axes[2], [3, 3, 2], "Feedback / Recurrent NN", feedback=True)
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m4_ann_types_clean.png")); plt.close(fig)


def make_m1_m5_clean():
    # M1: Knowledge Pyramid + AI/ML/DL + ML Types
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.3), dpi=220)
    ax1.set_xlim(0, 10); ax1.set_ylim(0, 6); ax1.axis("off")
    levels = [
        (5.1, 1.8, "Wisdom", "#fef3c7"),
        (4.1, 3.4, "Intelligence (Applied)", "#fde68a"),
        (3.1, 5.0, "Knowledge (Condensed)", "#dbeafe"),
        (2.1, 6.6, "Information (Processed)", "#bfdbfe"),
        (1.1, 8.2, "Data (Raw Facts & Symbols)", "#e2e8f0"),
    ]
    for y, w, txt, fc in levels:
        box(ax1, 5.0, y, w, 0.72, txt, fc, "#1e3a8a", 8.2)
    ax1.set_title("Knowledge Pyramid (TB Fig. 1.1)", fontsize=9.5, fontweight="bold")

    ax2.set_xlim(0, 10); ax2.set_ylim(0, 6); ax2.axis("off")
    ax2.add_patch(patches.Circle((5.0, 3.0), 2.5, fc="#eff6ff", ec="#1d4ed8", lw=1.6))
    ax2.text(5.0, 4.9, "Artificial Intelligence", ha="center", fontsize=9, fontweight="bold", color="#1e3a8a")
    ax2.add_patch(patches.Circle((5.0, 2.55), 1.65, fc="#dbeafe", ec="#2563eb", lw=1.6))
    ax2.text(5.0, 3.65, "Machine Learning", ha="center", fontsize=8.8, fontweight="bold", color="#1d4ed8")
    ax2.add_patch(patches.Circle((5.0, 2.05), 0.9, fc="#93c5fd", ec="#1e40af", lw=1.6))
    ax2.text(5.0, 2.05, "Deep\nLearning", ha="center", va="center", fontsize=8.5, fontweight="bold")
    ax2.set_title("AI vs. ML vs. Deep Learning (TB Fig. 1.3)", fontsize=9.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m1_pyramid_aiml.png")); plt.close(fig)

    # M1 Types of ML (Clean Fig 1.5)
    fig, ax = plt.subplots(figsize=(8.8, 3.3), dpi=220)
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.2); ax.axis("off")
    box(ax, 6.0, 4.4, 2.6, 0.65, "Machine Learning", "#dbeafe", "#1e3a8a", 9.5)
    cats = [(1.7, "Supervised\nLearning"), (5.3, "Unsupervised\nLearning"), (8.3, "Semi-Supervised\nLearning"), (10.7, "Reinforcement\nLearning")]
    for cx, lbl in cats:
        box(ax, cx, 2.7, 2.1, 0.72, lbl, "#eff6ff", "#1d4ed8", 8.2)
        arrow(ax, 6.0, 4.05, cx, 3.12)
    subs = [(0.9, "Classification"), (2.5, "Regression"), (4.2, "Clustering"), (5.7, "Assoc.\nMining"), (7.2, "Dim.\nReduction")]
    for sx, lbl in subs:
        box(ax, sx, 0.9, 1.35, 0.68, lbl, "#f8fafc", "#475569", 7.5)
    arrow(ax, 1.4, 2.3, 0.9, 1.3)
    arrow(ax, 2.0, 2.3, 2.5, 1.3)
    arrow(ax, 4.9, 2.3, 4.2, 1.3)
    arrow(ax, 5.3, 2.3, 5.7, 1.3)
    arrow(ax, 5.8, 2.3, 7.2, 1.3)
    ax.set_title("Types of Machine Learning (TB Fig. 1.5)", fontsize=10, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m1_ml_types.png")); plt.close(fig)

    # M1 CRISP-DM Process (Clean Fig 1.11)
    fig, ax = plt.subplots(figsize=(9.5, 2.3), dpi=220)
    ax.set_xlim(0, 12); ax.set_ylim(0, 3); ax.axis("off")
    steps = ["1. Understand\nBusiness", "2. Understand\nData", "3. Data\nPreprocessing", "4. Modelling", "5. Model\nEvaluation", "6. Model\nDeployment"]
    xs = np.linspace(1.0, 11.0, 6)
    for i, (sx, st) in enumerate(zip(xs, steps)):
        box(ax, sx, 1.5, 1.6, 0.9, st, "#eff6ff" if i != 2 else "#fef3c7", "#1d4ed8", 8)
        if i < 5: arrow(ax, sx+0.85, 1.5, xs[i+1]-0.85, 1.5)
    ax.set_title("CRISP-DM Machine Learning Process (TB Fig. 1.11)", fontsize=9.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m1_ml_process.png")); plt.close(fig)

    # M5 Clean RL Loop & Markov Chain
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.2), dpi=220)
    ax1.set_xlim(0, 10); ax1.set_ylim(0, 6); ax1.axis("off")
    box(ax1, 5.0, 4.7, 2.8, 0.9, "Environment", "#dcfce7", "#15803d", 9.5)
    box(ax1, 5.0, 1.3, 2.8, 0.9, "Agent", "#dbeafe", "#1d4ed8", 9.5)
    arrow(ax1, 6.4, 1.7, 6.4, 4.2, "Action $a_t$", 0.85, 0.0, rad=-0.35)
    arrow(ax1, 3.6, 4.2, 3.6, 1.7, "State $s_{t+1}$\nReward $r_{t+1}$", -1.1, 0.0, rad=-0.35)
    ax1.set_title("Components of RL (TB Fig. 14.4)", fontsize=9.5, fontweight="bold")

    ax2.set_xlim(0, 10); ax2.set_ylim(0, 6); ax2.axis("off")
    ax2.add_patch(patches.Circle((3.0, 3.0), 0.75, fc="#eff6ff", ec="#1d4ed8", lw=1.8))
    ax2.text(3.0, 3.0, "Univ.\nA", ha="center", va="center", fontsize=9, fontweight="bold")
    ax2.add_patch(patches.Circle((7.0, 3.0), 0.75, fc="#fef3c7", ec="#b45309", lw=1.8))
    ax2.text(7.0, 3.0, "Univ.\nB", ha="center", va="center", fontsize=9, fontweight="bold")
    arrow(ax2, 3.65, 3.45, 6.35, 3.45, "0.8", 0, 0.55, rad=-0.35)
    arrow(ax2, 6.35, 2.55, 3.65, 2.55, "0.4", 0, -0.55, rad=-0.35)
    ax2.annotate("", xy=(2.4, 3.55), xytext=(2.4, 2.45), arrowprops=dict(arrowstyle="->", color="#1d4ed8", lw=1.4, connectionstyle="arc3,rad=1.5"))
    ax2.text(1.15, 3.0, "0.2", fontsize=8.5, fontweight="bold")
    ax2.annotate("", xy=(7.6, 2.45), xytext=(7.6, 3.55), arrowprops=dict(arrowstyle="->", color="#b45309", lw=1.4, connectionstyle="arc3,rad=1.5"))
    ax2.text(8.65, 3.0, "0.6", fontsize=8.5, fontweight="bold")
    ax2.set_title("Markov Chain Transition Graph (Ex. 14.2, Fig. 14.6)", fontsize=9.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(ASSETS, "m5_rl_markov_clean.png")); plt.close(fig)


if __name__ == "__main__":
    make_m3_clean()
    make_m4_clean()
    make_m1_m5_clean()
    print("Generated all clean overlapping-text-free diagrams!")
