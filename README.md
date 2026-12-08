# Restaurant partner knowledge agent: does knowledge governance make an AI support agent better?

An AI support agent for restaurant partners of a food delivery platform in the Netherlands. Partners ask things like "do I need a permit for tables outside?" or "can I deliver beer with pizza orders?". The agent answers only from approved knowledge, names its sources, and hands the question to a person when it is not sure.

The knowledge is real: **37 English pages from business.gov.nl** (the Dutch government's site for businesses), scraped on 9 Dec 2026 from its three hospitality categories. The project is less about the model and more about the knowledge behind it: which pages go in, who owns them, how fresh they are, how they are cut, and how we test that the agent finds the right one.

## What I found

| | Number |
|---|---|
| Pages scraped / in scope for restaurant partners | 37 / 29 |
| In-scope pages with a "last checked" date in the last 12 months | 4 of 29 |
| In-scope pages with no "last checked" date in the page data | 19 of 29 |
| Raw page text that is navigation or link lists | 32.6% |
| Chunk pairs on different pages that say nearly the same thing | 10 |

![Retrieval test](outputs/charts/retrieval_test.png)

**Retrieval test.** The same search engine (BM25) on four versions of the knowledge base:

| Knowledge base | Dev set (68 questions): right page first / in top 3 | Held-out set (30 questions): right page first / in top 3 |
|---|---|---|
| A raw website text | 79% / 91% | 43% / 67% |
| B cut at headings, navigation removed | 85% / 90% | 30% / 63% |
| C as B, out-of-scope pages removed | 84% / 90% | 33% / 63% |
| D as C, plus the words partners use | 94% / 99% | 57% / 80% |

What this says, honestly:

- **Clean structure alone did not help on real-sounding questions.** On my dev set, cutting at headings lifted "right page first" from 79% to 85%. On the held-out set, written in the loose way partners type ("we want to put 6 small tables in front of the shop"), it dropped from 43% to 30%. Smaller chunks have fewer words to match.
- **Partner words made the biggest difference.** Adding a short list of the words partners use for each page (the KCS idea of writing in the requester's words) lifted the held-out set from 43% to 57% (first) and from 67% to 80% (top 3).
- **The held-out number is the one to trust.** I wrote the partner words after the first dev run, so the dev score of 94% is inflated. I then wrote the 30 held-out questions in new words and ran them once. Even there it is a small set written by me, not real tickets.
- **One in five held-out questions still misses the top 3.** Examples: "customer is allergic to sesame" and "advertising sign next to the door". Keyword search cannot bridge these gaps. The next step is meaning-based (embedding) search plus real ticket wording.

**Handing over to a person.** On the held-out set, a simple rule "hand over when the search score is below 8" sent 12 of 30 questions to a person. It caught 9 of the 13 questions where the first page was wrong, and wrongly handed over 3 that were right. Four wrong ones still got through, so the model's own rule ("say you can't answer if the sources don't answer") is the second safety net.

## How it works

```
business.gov.nl pages (37)
   -> source registry: owner, contact organisation, created, last checked, review status, scope
   -> governed chunks: cut at headings, navigation removed, "Title > Section" label, partner words
   -> BM25 search -> weak score? hand to a person
                  -> strong score: Claude answers only from the top 4 chunks, with source links
```

| File | What it does |
|---|---|
| `data/business_gov_nl_pages.json` | The scraped pages with the site's own metadata |
| `data/partner_phrasing.csv` | Words partners use for each page |
| `src/build_kb.py` | Source registry and the four knowledge bases |
| `src/governance.py` | Freshness, overlap and noise checks |
| `src/evaluate.py` | Retrieval test (`questions` or `questions_holdout`) |
| `src/answer.py` | The agent; runs with your own Anthropic API key |
| `docs/KNOWLEDGE_RULES.md` | Scope, ownership, review cycle, structure, change process |
| `docs/UAT_AND_KPIS.md` | Release checklist and KPIs for the live agent |
| `outputs/source_registry.csv` | One row per page with review status |

## How I built this with AI

- **Scoping.** I used Claude to turn the job description of an AI agent operations role into a small but real project: a support agent whose quality depends on knowledge management.
- **Collecting the data.** Claude, working in my browser, collected the hospitality pages from business.gov.nl and read the site's own page metadata (created date, last checked date). I checked several pages by hand to confirm the empty "last checked" values are really empty on the site and not a scraping error.
- **Scope decisions.** I read each page title and summary and decided which 8 pages a restaurant partner does not need. The AI drafted the list; I made the call.
- **Test questions.** The AI drafted the 68 dev questions from the page headings; I checked that every answer is really on its gold page. I then wrote the 30 held-out questions in partner language before running them.
- **Code.** The AI wrote the first version of each script. I reviewed the results and changed course when they were weak: the first test showed that clean chunks alone did not help, which is why version D and the held-out set exist.
- **The agent itself** uses Claude to write the final answer, limited to the sources found, with a fixed rule to say "I can't answer" instead of guessing.

## Limits

- Government pages, not a platform's own partner help centre. A real setup would add the platform's own policies (payouts, menu changes, ratings), which are not public.
- The questions are written by me, not taken from real partner tickets. Real tickets would be messier and in Dutch as well as English.
- BM25 is keyword search. It is easy to explain and test, but it misses meaning. Embedding search is the obvious next step.
- I did not run the answer step at scale. `answer.py` works, but answer quality was not scored by human reviewers here (that is step 7 of the UAT checklist).
- "No last checked date" is a fact about the page data, not proof the content is out of date.

## Run it

```bash
pip install pandas numpy scikit-learn rank_bm25 matplotlib
python src/build_kb.py
python src/governance.py
python src/evaluate.py questions
python src/evaluate.py questions_holdout
python src/charts.py
# the agent (needs your own key)
pip install anthropic
export ANTHROPIC_API_KEY=...
python src/answer.py "Do customers have to pay for a plastic takeaway box?"
```

Source: [business.gov.nl](https://business.gov.nl/regulations/hospitality/), the Dutch government information site for entrepreneurs. Content used for a non-commercial portfolio project; all rights stay with the publisher.
