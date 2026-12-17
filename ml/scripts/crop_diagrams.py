"""
Extract clean textbook figures from TB_M1..TB_M5 and Textbook_compressed.pdf
using pymupdf, and generate crisp matplotlib plots where scan cropping is noisy
or for clean mathematical charts (Skewness, ROC, Elbow Curve, OLS residuals,
Activation Functions, Dendrogram).
"""

import os
import math
import numpy as np
import pymupdf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ASSETS = "/mnt/extra-maal/notes-generation/assets"
TB_DIR = "/mnt/extra-maal/notes-generation/textbook"


def crop_pdf_region(pdf_name, page_1based, frac_bbox, out_name, dpi=200):
    """Crop normalized (x0, y0, x1, y1) box in [0,1]^4 from a textbook page."""
    path = os.path.join(TB_DIR, pdf_name)
    doc = pymupdf.open(path)
    page = doc[page_1based - 1]
    r = page.rect
    x0, y0, x1, y1 = frac_bbox
    clip = pymupdf.Rect(r.width * x0, r.height * y0, r.width * x1, r.height * y1)
    pix = page.get_pixmap(dpi=dpi, clip=clip)
    out_path = os.path.join(ASSETS, out_name)
    pix.save(out_path)
    print(f"Cropped {out_name} ({pix.width}x{pix.height}) from {pdf_name} p.{page_1based}")


def generate_matplotlib_charts():
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#444", "axes.linewidth": 0.8})

    # 1. M3 Fig 5.1: Correlation types (Positive, Negative, Zero)
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 2.8), dpi=220)
    rng = np.random.default_rng(42)
    x = np.linspace(1, 5, 20)
    titles = ["(a) Positive Correlation (r > 0)", "(b) Negative Correlation (r < 0)", "(c) Random / No Correlation (r ~ 0)"]
    ys = [2.5 * x + 1 + rng.normal(0, 1.2, 20), -2.5 * x + 16 + rng.normal(0, 1.2, 20), rng.uniform(2, 15, 20)]
    for ax, t, y in zip(axes, titles, ys):
        ax.scatter(x, y, color="#1d4ed8", s=24, alpha=0.85)
        ax.set_title(t, fontsize=9, fontweight="bold")
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.grid(alpha=0.25, linestyle="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m3_corr_types.png"))
    plt.close(fig)

    # 2. M3 Fig 5.4: OLS Residuals + Fitted Ex 5.1 Line
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.3), dpi=220)
    # Left: conceptual OLS residuals
    pts_x = np.array([1.0, 2.0, 3.0, 4.0])
    pts_y = np.array([1.2, 3.1, 2.5, 4.4])
    m, c = np.polyfit(pts_x, pts_y, 1)
    x_line = np.linspace(0.5, 4.5, 50)
    ax1.plot(x_line, m * x_line + c, color="#dc2626", lw=1.8, label="OLS Best-Fit Line")
    ax1.scatter(pts_x, pts_y, color="#1d4ed8", s=38, zorder=5, label="Observed $(x_i, y_i)$")
    for i, (xi, yi) in enumerate(zip(pts_x, pts_y), 1):
        yh = m * xi + c
        ax1.plot([xi, xi], [yi, yh], color="#059669", ls="--", lw=1.4)
        ax1.text(xi + 0.08, (yi + yh) / 2, f"$e_{i}$", color="#059669", fontsize=9)
    ax1.set_title("Ordinary Least Squares (OLS) Residuals", fontsize=9.5, fontweight="bold")
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$y$")
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.25, ls="--")

    # Right: Ex 5.1 fit y = 0.54 + 0.66x
    xw = np.array([1, 2, 3, 4, 5], dtype=float)
    ys51 = np.array([1.2, 1.8, 2.6, 3.2, 3.8], dtype=float)
    xl = np.linspace(0.5, 7.2, 50)
    ax2.plot(xl, 0.54 + 0.66 * xl, color="#dc2626", lw=1.8, label="$\\hat{y} = 0.54 + 0.66x$")
    ax2.scatter(xw, ys51, color="#1d4ed8", s=36, zorder=5, label="Weekly Sales Data")
    ax2.scatter([7.0], [5.16], color="#d97706", marker="D", s=44, zorder=6, label="7th Week Pred (5.16)")
    ax2.set_title("Example 5.1: Linear Regression Fit", fontsize=9.5, fontweight="bold")
    ax2.set_xlabel("Week ($x$)")
    ax2.set_ylabel("Sales (Thousands)")
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.25, ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m3_ols_fit.png"))
    plt.close(fig)

    # 3. M3 Logistic Sigmoid
    fig, ax = plt.subplots(figsize=(5.5, 2.8), dpi=220)
    z = np.linspace(-6, 6, 200)
    sig = 1.0 / (1.0 + np.exp(-z))
    ax.plot(z, sig, color="#1d4ed8", lw=2.2, label="$p(z) = 1 / (1 + e^{-z})$")
    ax.axhline(0.5, color="#dc2626", ls="--", lw=1.1, label="Threshold $p = 0.5$ ($z=0$)")
    ax.axvline(0.0, color="#6b7280", ls=":", lw=1.0)
    ax.scatter([0], [0.5], color="#dc2626", zorder=5)
    ax.set_title("Logistic (Sigmoid) Mapping Function", fontsize=10, fontweight="bold")
    ax.set_xlabel("$z = a_0 + a_1 x$")
    ax.set_ylabel("$p(x)$")
    ax.set_ylim(-0.05, 1.08)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.25, ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m3_sigmoid.png"))
    plt.close(fig)

    # 4. M1 Skewness + Boxplot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 2.8), dpi=220)
    xx = np.linspace(0.01, 10, 300)
    pos_sk = (xx ** 1.5) * np.exp(-xx * 0.7)
    neg_sk = ((10.01 - xx) ** 1.5) * np.exp(-(10.01 - xx) * 0.7)
    ax1.plot(xx, pos_sk / pos_sk.max(), color="#1d4ed8", lw=2, label="Positive Skew (Mean > Med > Mode)")
    ax1.plot(xx, neg_sk / neg_sk.max(), color="#dc2626", lw=2, ls="--", label="Negative Skew (Mean < Med < Mode)")
    ax1.set_title("Skewness: Symmetry & Tail Direction", fontsize=9.5, fontweight="bold")
    ax1.set_yticks([])
    ax1.legend(fontsize=7.5)
    ax1.grid(alpha=0.2, ls="--")

    lst = [2, 3, 4, 8, 9, 11, 13]
    ax2.boxplot(lst, orientation="horizontal", widths=0.45, patch_artist=True,
                boxprops=dict(facecolor="#dbeafe", color="#1d4ed8"),
                medianprops=dict(color="#dc2626", lw=2))
    for val, lbl in [(2, "Min=2"), (3, "Q1=3"), (8, "Med=8"), (11, "Q3=11"), (13, "Max=13")]:
        ax2.text(val, 1.32, lbl, ha="center", fontsize=8, color="#111")
    ax2.set_title("5-Point Summary Box Plot (Ex. 2.5)", fontsize=9.5, fontweight="bold")
    ax2.set_yticks([])
    ax2.set_xlim(0, 15)
    ax2.grid(alpha=0.25, axis="x", ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m1_skew_box.png"))
    plt.close(fig)

    # 5. M2 ROC Curve
    fig, ax = plt.subplots(figsize=(4.8, 3.6), dpi=220)
    fpr = np.linspace(0, 1, 100)
    ax.plot(fpr, fpr, "k--", lw=1.2, label="Random Classifier (AUC = 0.5)")
    ax.plot(fpr, fpr ** 0.35, color="#1d4ed8", lw=2, label="Good Classifier (B/C)")
    ax.plot(fpr, fpr ** 0.15, color="#059669", lw=2, label="Better Classifier (D)")
    ax.plot([0, 0, 1], [0, 1, 1], color="#dc2626", lw=1.8, ls=":", label="Ideal Classifier (E, AUC = 1.0)")
    ax.set_title("Sample ROC Curve (TPR vs FPR)", fontsize=10, fontweight="bold")
    ax.set_xlabel("1 - Specificity (False Positive Rate)")
    ax.set_ylabel("Sensitivity (True Positive Rate)")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(alpha=0.25, ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m2_roc.png"))
    plt.close(fig)

    # 6. M4 Activation Functions
    fig, axes = plt.subplots(2, 3, figsize=(9.2, 4.6), dpi=220)
    z = np.linspace(-4, 4, 200)
    acts = [
        ("Binary Step ($\\theta=0$)", np.where(z >= 0, 1.0, 0.0)),
        ("Bipolar Step ($\\theta=0$)", np.where(z >= 0, 1.0, -1.0)),
        ("Sigmoid $\\sigma(z)$", 1.0 / (1.0 + np.exp(-z))),
        ("Tanh $\\tanh(z)$", np.tanh(z)),
        ("ReLU $\\max(0, z)$", np.maximum(0.0, z)),
        ("Ramp Function", np.clip(z, 0.0, 1.0)),
    ]
    for ax, (title, vals) in zip(axes.flat, acts):
        ax.plot(z, vals, color="#1d4ed8", lw=2)
        ax.axhline(0, color="#9ca3af", lw=0.7)
        ax.axvline(0, color="#9ca3af", lw=0.7)
        ax.set_title(title, fontsize=9, fontweight="bold")
        ax.grid(alpha=0.25, ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m4_activations.png"))
    plt.close(fig)

    # 7. M5 Elbow Curve & Ex 13.4 Dendrogram
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.2), dpi=220)
    ks = [1, 2, 3, 4, 5, 6]
    sse = [142, 68, 24, 15, 10, 7]
    ax1.plot(ks, sse, "o-", color="#1d4ed8", lw=2)
    ax1.scatter([3], [24], color="#dc2626", s=80, zorder=6, label="Optimal $k=3$ (Elbow)")
    ax1.set_title("Elbow Method (SSE vs Number of Clusters $k$)", fontsize=9.5, fontweight="bold")
    ax1.set_xlabel("Number of Clusters ($k$)")
    ax1.set_ylabel("Within-Cluster SSE")
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.25, ls="--")

    # Dendrogram using scipy for Ex 13.4 exact points
    from scipy.cluster.hierarchy import linkage, dendrogram
    pts = np.array([[1, 4], [2, 8], [5, 10], [12, 18], [14, 28]], dtype=float)
    Z = linkage(pts, method="single")
    dendrogram(Z, labels=["0 (1,4)", "1 (2,8)", "2 (5,10)", "3 (12,18)", "4 (14,28)"], ax=ax2, color_threshold=0)
    ax2.set_title("Single-Linkage Dendrogram (Ex. 13.4)", fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Euclidean Distance")
    ax2.grid(alpha=0.25, axis="y", ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m5_elbow_dendro.png"))
    plt.close(fig)

    # 8. M2 Scree Plot (crisp matplotlib)
    fig, ax = plt.subplots(figsize=(5.0, 2.8), dpi=220)
    comps = [1, 2, 3, 4, 5, 6]
    eigs = [2.6, 1.9, 1.85, 1.8, 1.75, 1.7]
    ax.plot(comps, eigs, "o-", color="#1d4ed8", lw=2)
    ax.set_title("Scree Plot: Eigenvalue vs Principal Component", fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Component Number")
    ax.set_ylabel("Eigenvalue ($\\lambda_i$)")
    ax.set_xticks(comps)
    ax.grid(alpha=0.25, ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "m2_scree.png"))
    plt.close(fig)
    print("Generated all crisp matplotlib charts!")


def crop_all_tb_diagrams():
    # M3 textbook crops
    crop_pdf_region("TB_M3.pdf", 1,  (0.54, 0.62, 0.90, 0.91), "m3_fig4_1_knn.png")
    crop_pdf_region("TB_M3.pdf", 14, (0.10, 0.14, 0.86, 0.35), "m3_fig5_3_reg_types.png")
    crop_pdf_region("TB_M3.pdf", 29, (0.36, 0.74, 0.84, 0.91), "m3_fig6_1_dt_symbols.png")
    crop_pdf_region("TB_M3.pdf", 32, (0.12, 0.08, 0.72, 0.34), "m3_fig6_2_dt_example.png")
    crop_pdf_region("TB_M3.pdf", 42, (0.18, 0.44, 0.76, 0.78), "m3_fig6_4_id3_tree.png")
    crop_pdf_region("TB_M3.pdf", 48, (0.16, 0.07, 0.76, 0.40), "m3_fig6_6_c45_tree.png")
    crop_pdf_region("TB_M3.pdf", 60, (0.48, 0.56, 0.90, 0.78), "m3_fig6_8_cart_tree.png")
    crop_pdf_region("Textbook_compressed.pdf", 209, (0.10, 0.08, 0.92, 0.34), "m3_fig6_9_reg_tree.png")

    # M1 textbook crops
    crop_pdf_region("TB_M1.pdf", 2,  (0.24, 0.32, 0.76, 0.57), "m1_knowledge_pyramid.png")
    crop_pdf_region("TB_M1.pdf", 5,  (0.30, 0.38, 0.68, 0.56), "m1_ai_ml_dl.png")
    crop_pdf_region("TB_M1.pdf", 6,  (0.26, 0.59, 0.68, 0.80), "m1_ml_relations.png")
    crop_pdf_region("TB_M1.pdf", 7,  (0.10, 0.43, 0.89, 0.72), "m1_ml_types.png")
    crop_pdf_region("TB_M1.pdf", 14, (0.32, 0.55, 0.80, 0.88), "m1_ml_process.png")
    crop_pdf_region("TB_M1.pdf", 39, (0.18, 0.09, 0.83, 0.48), "m1_qq_plot.png")

    # M2 textbook crops
    crop_pdf_region("TB_M2.pdf", 5,  (0.08, 0.08, 0.90, 0.43), "m2_heatmap.png")
    crop_pdf_region("TB_M2.pdf", 5,  (0.12, 0.67, 0.86, 0.94), "m2_pairplot.png")
    crop_pdf_region("TB_M2.pdf", 36, (0.08, 0.07, 0.95, 0.52), "m2_version_space.png")
    crop_pdf_region("TB_M2.pdf", 40, (0.14, 0.08, 0.88, 0.48), "m2_kfold.png")

    # M4 textbook crops
    crop_pdf_region("TB_M4.pdf", 17, (0.12, 0.64, 0.74, 0.89), "m4_bio_neuron.png")
    crop_pdf_region("TB_M4.pdf", 18, (0.24, 0.75, 0.72, 0.93), "m4_mp_neuron.png")
    crop_pdf_region("TB_M4.pdf", 19, (0.24, 0.55, 0.72, 0.78), "m4_ann_arch.png")
    crop_pdf_region("TB_M4.pdf", 21, (0.20, 0.73, 0.76, 0.94), "m4_perceptron.png")
    crop_pdf_region("TB_M4.pdf", 26, (0.18, 0.21, 0.78, 0.42), "m4_ffnn.png")
    crop_pdf_region("TB_M4.pdf", 27, (0.12, 0.14, 0.76, 0.35), "m4_mlp.png")
    crop_pdf_region("TB_M4.pdf", 27, (0.16, 0.56, 0.78, 0.81), "m4_feedback_nn.png")

    # M5 textbook crops
    crop_pdf_region("TB_M5.pdf", 23, (0.60, 0.26, 0.94, 0.47), "m5_rl_components.png")
    crop_pdf_region("TB_M5.pdf", 26, (0.58, 0.69, 0.95, 0.86), "m5_markov_chain.png")


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    generate_matplotlib_charts()
    crop_all_tb_diagrams()
    print("All assets ready in assets/")
