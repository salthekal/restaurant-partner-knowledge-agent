"""Chart of the retrieval test."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")
os.makedirs(os.path.join(OUT, "charts"), exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
cols = ["#9aa5b1", "#c3cfd9", "#7da7e8", "#2a6fdb"]
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, (qs, title) in zip(axes, [("questions", "Dev set: 68 questions I wrote from the pages"),
                                  ("questions_holdout", "Held-out set: 30 questions in partner words")]):
    r = pd.read_csv(os.path.join(OUT, f"retrieval_results_{qs}.csv"))
    x = np.arange(2)
    for i, (_, row) in enumerate(r.iterrows()):
        vals = [row["hit@1 %"], row["hit@3 %"]]
        b = ax.bar(x + (i - 1.5) * 0.2, vals, 0.2, color=cols[i], label=row["knowledge base"])
        for bb, v in zip(b, vals):
            ax.text(bb.get_x() + bb.get_width() / 2, v + 1, f"{v:.0f}", ha="center", fontsize=8)
    ax.set_xticks(x, ["Right page first", "Right page in top 3"])
    ax.set_title(title, loc="left", fontsize=10)
    ax.set_ylim(0, 110)
axes[0].set_ylabel("% of questions")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, frameon=False, fontsize=8, loc="lower center", ncol=4)
fig.suptitle("Same search engine, four versions of the knowledge base", x=0.01, ha="left")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(os.path.join(OUT, "charts", "retrieval_test.png"), dpi=150)
