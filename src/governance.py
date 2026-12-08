"""Knowledge governance checks on the governed knowledge base.

1. Freshness: which pages have a recent review date, an old one, or none (from the source registry).
2. Overlap: chunks on different pages that say nearly the same thing. When one changes the
   other must change too, or the agent may give two different answers.
3. Noise: how much of the raw website text is navigation and link lists.
"""
import json
import os

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "outputs")

reg = pd.read_csv(os.path.join(OUT, "source_registry.csv"))
gov = pd.read_json(os.path.join(OUT, "chunks_governed.jsonl"), lines=True)
raw = pd.read_json(os.path.join(OUT, "chunks_raw.jsonl"), lines=True)

# 2. overlap between pages
body = gov.text.str.split("\n", n=1).str[1]           # leave out the title line
X = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1).fit_transform(body)
S = cosine_similarity(X)
pairs = []
for i in range(len(gov)):
    for j in range(i + 1, len(gov)):
        if gov.source_id[i] != gov.source_id[j] and S[i, j] >= 0.35:
            pairs.append(dict(similarity=round(S[i, j], 2), chunk_a=gov.chunk_id[i], section_a=gov.section[i],
                              chunk_b=gov.chunk_id[j], section_b=gov.section[j]))
ov = pd.DataFrame(pairs).sort_values("similarity", ascending=False)
ov.to_csv(os.path.join(OUT, "governance_overlaps.csv"), index=False)

# 3. noise share
raw_chars = raw.text.str.len().sum()
kept_in = gov.text.str.split("\n", n=1).str[1].str.len().sum()
in_scope_raw = raw[raw.source_id.isin(reg[reg.in_scope].source_id)].text.str.len().sum()

summary = {
    "Pages scraped": len(reg),
    "Pages in scope for restaurant partners": int(reg.in_scope.sum()),
    "In-scope pages with a review date in the last 12 months": int(((reg.review_status == "OK") & reg.in_scope).sum()),
    "In-scope pages with a review date older than 12 months": int(((reg.review_status == "Review overdue") & reg.in_scope).sum()),
    "In-scope pages with no review date in the page data": int(((reg.review_status == "No review date found") & reg.in_scope).sum()),
    "Governed chunks": len(gov),
    "Chunk pairs on different pages that overlap (cosine >= 0.35)": len(ov),
    "Share of in-scope raw text removed as navigation or link lists (%)": round((1 - kept_in / in_scope_raw) * 100, 1),
}
pd.Series(summary).to_csv(os.path.join(OUT, "governance_summary.csv"), header=["value"])
for k, v in summary.items():
    print(f"{k}: {v}")
print(ov.head(12).to_string(index=False))
