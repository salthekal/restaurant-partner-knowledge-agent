# Knowledge rules for the partner support agent

These are the rules the knowledge base follows. The code in `src/` applies the parts that can be automated; the rest is the job of a knowledge owner.

## 1. What goes in (scope)

- Only content a restaurant or food delivery partner in the Netherlands needs: food safety, labelling and allergens, packaging, alcohol, permits, opening hours, terrace, noise, staff rules.
- Out of scope pages stay out of the index, even when they come from the same trusted site (8 of 37 pages here: gambling, coffeeshops, circus, sex business, road closures and others).
- Each page has one entry in the source registry (`outputs/source_registry.csv`).

## 2. Who owns it

- Every source has an owner role. The owner reviews it on schedule and approves changes.
- The publisher (business.gov.nl) and the contact organisation on the page (often RVO) are recorded, so we know who to ask when something looks wrong.

## 3. How fresh it must be

- Review every 12 months, or sooner when the law changes (business.gov.nl publishes amendments).
- A page without a review date goes into the review queue. It is not removed, because no date does not mean wrong content. It only means the agent cannot prove the content is current.
- Status today: 4 in-scope pages checked in the last 12 months, 6 older, 19 with no date in the page data.

## 4. How it is written and cut (structure)

- One chunk per section of the source page, cut at the page's own headings.
- Each chunk starts with "Page title > Section", so the agent and the reader know where it comes from.
- Navigation, "related articles", "external links" and contact boxes are removed (32.6% of the raw text).
- Following KCS (Knowledge-Centered Service): each page also carries the words partners use for it ("tables outside" for terrace permit, "coupon" for voucher). These come from real tickets in a live setup. Here I wrote them myself, which is a limit.

## 5. Overlap and conflicts

- Chunks on different pages that say nearly the same thing are listed in `outputs/governance_overlaps.csv` (10 pairs). When one changes, the owner checks the other.
- The lexical check misses paraphrases. Example found by reading: the terrace permit page says a smoking terrace must be "completely open on 1 side". The smoking ban page says the same but adds that the top counts as a side, that vapes are included, and that indoor terraces are not allowed. Not a conflict, but the agent should prefer the more complete page. A meaning-based (embedding) check would catch more of these.

## 6. When the agent must not answer

- When the search is weak (score below the threshold), the agent hands the question to a person instead of answering.
- When the sources found do not answer the question, the model must say so.
- The agent never gives legal advice and points to the municipality when the rule is local.

## 7. Change process

1. A partner question the agent could not answer, or a wrong answer, becomes a ticket for the knowledge owner.
2. The owner fixes the source, the section cut, or the partner words.
3. The test set is run again (`python src/evaluate.py questions_holdout`). A change that lowers the score is not released.
4. The question is added to the test set so the gap stays closed.
