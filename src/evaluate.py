"""Retrieval test: does the agent find the right source page for each partner question?

Three knowledge bases, same BM25 search, same 68 questions (eval/questions.csv):
  A raw       whole pages cut every 800 characters, navigation included, all 37 pages
  B sections  cut at headings, navigation removed, titles added, all 37 pages
  C governed  B, but only the 29 pages in scope for restaurant partners
  D governed + partner words   C, plus a short list of the words partners use for each page
               (written after the first run, so its gain is likely optimistic; see README)

A question counts as a hit at k when one of its gold pages is among the top k chunks.
"""
import json
import os
import re

import numpy as np
import pandas as pd
from rank_bm25 import BM25Okapi

from textutil import tok

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "outputs")
def load(name):
    return [json.loads(l) for l in open(os.path.join(OUT, name))]


import sys
QSET = sys.argv[1] if len(sys.argv) > 1 else "questions"
q = pd.read_csv(os.path.join(ROOT, "eval", f"{QSET}.csv"))
q["gold"] = q.gold_sources.str.split(";")

kbs = {"A raw": load("chunks_raw.jsonl"), "B sections": load("chunks_sections_all_pages.jsonl"),
       "C governed": load("chunks_governed.jsonl"), "D governed + partner words": load("chunks_governed_phrasing.jsonl")}
rows, per_q = [], []
for name, chunks in kbs.items():
    bm = BM25Okapi([tok(c["text"]) for c in chunks])
    ranks = []
    for _, r in q.iterrows():
        sc = bm.get_scores(tok(r.question))
        order = np.argsort(-sc)
        srcs = [chunks[i]["source_id"] for i in order[:10]]
        rank = next((k + 1 for k, s in enumerate(srcs) if s in r.gold), None)
        ranks.append(rank)
        per_q.append(dict(kb=name, id=r.id, question=r.question, gold=r.gold_sources, rank=rank,
                          top1=srcs[0], top1_score=round(sc[order[0]], 2)))
    ranks = pd.Series(ranks, dtype="float")
    rows.append({"question set": QSET, "knowledge base": name, "chunks": len(chunks),
                 "hit@1 %": round((ranks == 1).mean() * 100, 1),
                 "hit@3 %": round((ranks <= 3).mean() * 100, 1),
                 "hit@5 %": round((ranks <= 5).mean() * 100, 1),
                 "MRR@10": round((1 / ranks).fillna(0).mean(), 3)})
res = pd.DataFrame(rows)
res.to_csv(os.path.join(OUT, f"retrieval_results_{QSET}.csv"), index=False)
pq = pd.DataFrame(per_q)
pq.to_csv(os.path.join(OUT, f"retrieval_per_question_{QSET}.csv"), index=False)
print(res.to_string(index=False))
w = pq[pq.kb == "D governed + partner words"]
print("\nD misses at top 3:")
print(w[(w["rank"].isna()) | (w["rank"] > 3)][["id", "question", "gold", "top1", "rank"]].to_string(index=False))
