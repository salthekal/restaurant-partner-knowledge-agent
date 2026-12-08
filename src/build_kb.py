"""Turn the scraped business.gov.nl pages into two knowledge bases and a source registry.

raw      : what you get if you dump the website into a vector store as it is. Every page, the
           whole text including navigation and link lists, cut every 800 characters.
governed : the same pages after the knowledge rules in docs/KNOWLEDGE_RULES.md: only pages in
           scope for restaurant partners, cut at the page's own headings, navigation and link
           lists removed, each chunk labelled with its page title and section.

Also writes the source registry (one row per page with owner, dates and review status).
"""
import json
import os
import re
from datetime import datetime, timezone

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)

SCRAPE_DATE = pd.Timestamp("2026-12-09", tz="UTC")
REVIEW_EVERY_MONTHS = 12

# pages a restaurant or food delivery partner would not need (decided by reading each page)
OUT_OF_SCOPE = {
    "betting-lottery-tax": "gambling operators",
    "games-chance": "gambling operators",
    "licence-organise-circus-funfair": "circus and funfair organisers",
    "playground-and-amusement-equipment": "playground equipment makers",
    "cannabis-sale-coffeeshop": "coffeeshops",
    "sex-business-permit": "sex businesses",
    "permit-activities-recreational-areas": "recreation areas",
    "permit-closing-public-road": "road closures",
}

# section headings that are navigation or link lists, not knowledge
NAV = {"On this page", "Find out more or arrange now", "at your municipality, province, or water authority",
       "Questions relating to this article?", "Related articles", "This article is related to:", "External links",
       "Online application procedure via Message Box", "Applying for a terrace permit using Message Box",
       "Digital applications with Message Box", "Online application or notification procedure via Message Box",
       "Amendments"}
NAV_LINES = re.compile(r"^(Please contact the Netherlands Enterprise Agency, RVO|This webpage is part of an EU quality network)$")


def slug(url):
    return url.rstrip("/").split("/")[-1]


pages = json.load(open(os.path.join(DATA, "business_gov_nl_pages.json")))

# ------------------------------------------------------------------ source registry
reg = []
for p in pages:
    s = slug(p["url"])
    contact = re.findall(r"Please contact (?:the )?([^\n]+)", p["text"])
    last = pd.Timestamp(p["lastChecked"]) if p.get("lastChecked") else None
    if last is not None:
        age_m = (SCRAPE_DATE - last.tz_convert("UTC")).days / 30.4
        status = "OK" if age_m <= REVIEW_EVERY_MONTHS else "Review overdue"
    else:
        age_m, status = None, "No review date found"
    reg.append(dict(source_id=s, title=p["title"], url=p["url"], categories=";".join(p["categories"]),
                    publisher="business.gov.nl", contact_org=contact[0] if contact else "",
                    in_scope=s not in OUT_OF_SCOPE, out_of_scope_reason=OUT_OF_SCOPE.get(s, ""),
                    created=(p.get("creationDate") or "")[:10], last_checked=(p.get("lastChecked") or "")[:10],
                    months_since_check=round(age_m, 1) if age_m is not None else None,
                    review_status=status, owner_role="Partner knowledge owner (to assign)",
                    next_review=(last + pd.DateOffset(months=REVIEW_EVERY_MONTHS)).strftime("%Y-%m-%d") if last is not None else "now",
                    chars=len(p["text"]), outlinks=len(p["outlinks"]), scraped=SCRAPE_DATE.strftime("%Y-%m-%d")))
reg = pd.DataFrame(reg)
reg.to_csv(os.path.join(OUT, "source_registry.csv"), index=False)

# ------------------------------------------------------------------ raw chunks
raw = []
for p in pages:
    t = p["text"]
    for i in range(0, len(t), 800):
        raw.append(dict(chunk_id=f"{slug(p['url'])}#raw{i // 800}", source_id=slug(p["url"]), text=t[i:i + 800]))

# ------------------------------------------------------------------ governed chunks
gov = []
for p in pages:
    s = slug(p["url"])
    section, buf, n = "Introduction", [], 0
    sections = []
    for line in p["text"].split("\n"):
        if line.startswith("## "):
            sections.append((section, buf))
            section, buf = line[3:].strip(), []
        elif not NAV_LINES.match(line):
            buf.append(line)
    sections.append((section, buf))
    for sec, lines in sections:
        if sec in NAV:
            continue
        body = "\n".join(lines).strip()
        if len(body) < 80:          # headings with no real content
            continue
        gov.append(dict(chunk_id=f"{s}#{n}", source_id=s, title=p["title"], section=sec,
                        text=f"{p['title']} > {sec}\n{body}"))
        n += 1

sections_all = gov                                         # cleaned sections, all pages (used to test scope on its own)
gov = [c for c in gov if c["source_id"] not in OUT_OF_SCOPE]
# D: governed plus the words partners actually use (KCS: write in the requester's words)
phr = pd.read_csv(os.path.join(DATA, "partner_phrasing.csv")).set_index("source_id").partner_phrasing.to_dict()
gov_phr = [dict(c, text=c["text"] + "\nPartner words: " + phr.get(c["source_id"], "")) for c in gov]
for name, rows in [("chunks_raw.jsonl", raw), ("chunks_sections_all_pages.jsonl", sections_all),
                   ("chunks_governed.jsonl", gov), ("chunks_governed_phrasing.jsonl", gov_phr)]:
    with open(os.path.join(OUT, name), "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

print(f"pages {len(pages)}, in scope {int(reg.in_scope.sum())}")
print(f"raw chunks {len(raw)}, governed chunks {len(gov)}")
print(reg.review_status.value_counts().to_string())
