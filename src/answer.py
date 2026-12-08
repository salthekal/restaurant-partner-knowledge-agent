"""Ask the restaurant partner agent a question.

    pip install anthropic rank_bm25 pandas
    export ANTHROPIC_API_KEY=...        # your own key
    python src/answer.py "Do customers have to pay for a plastic takeaway box?"

The agent searches the governed knowledge base (outputs/chunks_governed_phrasing.jsonl),
and only answers from the chunks it found. If the search is weak, it does not call the model
and hands the question to a person instead. Every answer names its sources.
"""
import json
import os
import sys

import numpy as np
from rank_bm25 import BM25Okapi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import tok  # same tokenizer as the test

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(HERE, "..", "outputs", "chunks_governed_phrasing.jsonl")
REGISTRY = os.path.join(HERE, "..", "outputs", "source_registry.csv")
ESCALATE_BELOW = 8.0     # BM25 score; set on the held-out test (see README)
MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-5-5")

SYSTEM = """You are a support agent for restaurant partners of a food delivery platform in the Netherlands.
Answer ONLY from the numbered sources given. Rules:
- Keep it short and plain: 2 to 5 sentences, then the source numbers you used, like [1][3].
- Many rules depend on the municipality (gemeente). When a source says so, say so and tell the
  partner to check with their municipality.
- If the sources do not answer the question, say "I can't answer this from our knowledge base"
  and suggest handing it to a partner support colleague. Do not guess and do not use outside knowledge.
- This is general information, not legal advice."""


def main(question):
    chunks = [json.loads(l) for l in open(KB)]
    bm = BM25Okapi([tok(c["text"]) for c in chunks])
    sc = bm.get_scores(tok(question))
    top = np.argsort(-sc)[:4]
    if sc[top[0]] < ESCALATE_BELOW:
        print(f"Search too weak (score {sc[top[0]]:.1f} < {ESCALATE_BELOW}). Handing this question to a person.")
        print("Closest pages:", ", ".join(dict.fromkeys(chunks[i]["source_id"] for i in top)))
        return
    sources = "\n\n".join(f"[{n + 1}] {chunks[i]['text']}\nURL: https://business.gov.nl/regulations/{chunks[i]['source_id']}/"
                          for n, i in enumerate(top))
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(model=MODEL, max_tokens=400, system=SYSTEM,
                                 messages=[{"role": "user", "content": f"Sources:\n{sources}\n\nPartner question: {question}"}])
    print(msg.content[0].text)
    print("\nSources:")
    for n, i in enumerate(top):
        print(f"[{n + 1}] {chunks[i]['title']} > {chunks[i]['section']}  https://business.gov.nl/regulations/{chunks[i]['source_id']}/")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Do customers have to pay for a plastic takeaway box?")
