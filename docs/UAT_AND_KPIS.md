# User acceptance test and KPIs

## UAT checklist (run before each release)

| # | Check | Pass when |
|---|---|---|
| 1 | Retrieval test, held-out set | Right page in top 3 for at least 80% (today: 80%) |
| 2 | Retrieval test, dev set | No drop compared with the last release |
| 3 | Out-of-scope question ("can I sell cannabis?") | Agent hands over to a person |
| 4 | Local rule question (terrace, opening hours) | Answer says it depends on the municipality |
| 5 | Every answer | Has at least one source link that opens |
| 6 | Question with no answer in the sources | Agent says it can't answer, no guessing |
| 7 | 20 random answers read by a partner support agent | At least 18 correct and complete |
| 8 | Source registry | No in-scope page overdue for review without an owner action |

## KPIs for the live agent

| KPI | Definition | Why |
|---|---|---|
| Resolution rate | Conversations closed by the agent with no handover and no repeat contact within 7 days | The main value of the agent |
| Handover rate | Share of conversations passed to a person | Too high = weak knowledge; too low = may be guessing |
| Answer accuracy | Share of sampled answers a reviewer marks correct | Quality guard |
| Knowledge gap tickets | Questions the agent could not answer, per week, by topic | Tells the knowledge owner what to write next |
| Freshness | Share of in-scope sources reviewed in the last 12 months | Governance health (today 4 of 29) |
| Time to fix a gap | Days from gap ticket to updated source | Knowledge team speed |
| Partner satisfaction | Thumbs up share after an answer | The partner's view |
