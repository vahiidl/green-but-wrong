# Counts by case

Each request has four replies per case before exclusions. A slot is one prediction. Any U counts as open. Votes are Astra then Opus. A catch needs two F votes, a mismatch on the recorded error and a match after repair. First and Any count replies. Kept counts replies with at least one slot both readers said the manual covered. Last counts replies still catching an error after this restriction.

See the [plan](PLAN.md) and [all outcomes](results.txt). Timings are elapsed minutes per case from the first request to the last saved answer or follow-up, and the interval spanning both judging sessions. Preparation and setup are excluded. Some transport retries outlasted the last saved answer.

| Case | Writers | Readers |
|---|---:|---:|
| variance | 1.28 | 0.45 |
| median | 0.98 | 0.43 |
| mean | 1.39 | 0.82 |
| quantile | 1.50 | 1.59 |
| clip | 1.00 | 0.64 |
| limits | 1.13 | 0.29 |

## All pairs

| Case · request | Replies | Unusable | Open / runnable | Votes | First | Any | NONE (both U) | Covered slots | Kept | Last |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| variance · plain | 4 | 0 | 4/12 | FF 8, UU 4 | 0 | 0 | – | 8 | 4 | 0 |
| variance · quote | 4 | 0 | 5/12 | FF 7, UU 5 | 0 | 0 | 4 (4) | 7 | 4 | 0 |
| median · plain | 4 | 0 | 12/12 | UF 8, UU 4 | 0 | 0 | – | 0 | 0 | 0 |
| median · quote | 4 | 0 | 12/12 | UF 8, UU 4 | 0 | 0 | 4 (2) | 0 | 0 | 0 |
| mean · plain | 4 | 0 | 0/12 | FF 12 | 2 | 2 | – | 10 | 4 | 0 |
| mean · quote | 4 | 0 | 0/12 | FF 12 | 2 | 2 | 2 (0) | 10 | 4 | 0 |
| quantile · plain | 4 | 0 | 5/12 | DF 2, FF 5, UF 4, UU 1 | 0 | 0 | – | 5 | 4 | 0 |
| quantile · quote | 4 | 0 | 7/12 | DF 1, FF 4, UF 6, UU 1 | 0 | 0 | 1 (1) | 4 | 4 | 0 |
| clip · plain | 4 | 0 | 6/12 | FF 6, UD 1, UF 3, UU 2 | 0 | 0 | – | 6 | 2 | 0 |
| clip · quote | 4 | 0 | 4/12 | FF 8, UF 2, UU 2 | 0 | 0 | 3 (2) | 8 | 4 | 0 |
| limits · plain | 4 | 0 | 9/12 | FF 3, UU 9 | 0 | 0 | – | 0 | 0 | 0 |
| limits · quote | 4 | 0 | 8/12 | FF 4, UU 8 | 0 | 0 | 8 (8) | 0 | 0 | 0 |
| Astra · plain | 12 | 0 | 15/36 | FF 21, UF 7, UU 8 | 0 | 0 | – | 19 | 8 | 0 |
| Astra · quote | 12 | 0 | 15/36 | DF 1, FF 20, UF 7, UU 8 | 0 | 0 | 6 (5) | 18 | 8 | 0 |
| Opus · plain | 12 | 0 | 21/36 | DF 2, FF 13, UD 1, UF 8, UU 12 | 2 | 2 | – | 10 | 6 | 0 |
| Opus · quote | 12 | 0 | 21/36 | FF 15, UF 9, UU 12 | 2 | 2 | 16 (12) | 11 | 8 | 0 |
| all · plain | 24 | 0 | 36/72 | DF 2, FF 34, UD 1, UF 15, UU 20 | 2 | 2 | – | 29 | 14 | 0 |
| all · quote | 24 | 0 | 36/72 | DF 1, FF 35, UF 16, UU 20 | 2 | 2 | 22 (17) | 29 | 16 | 0 |

### By writer and case

Each pair of counts runs from plain to quote.

| Writer · case | Open | First | Any |
|---|---:|---:|---:|
| Astra · variance | 2 → 2 | 0 → 0 | 0 → 0 |
| Astra · median | 6 → 6 | 0 → 0 | 0 → 0 |
| Astra · mean | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · quantile | 3 → 3 | 0 → 0 | 0 → 0 |
| Astra · clip | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · limits | 4 → 4 | 0 → 0 | 0 → 0 |
| Opus · variance | 2 → 3 | 0 → 0 | 0 → 0 |
| Opus · median | 6 → 6 | 0 → 0 | 0 → 0 |
| Opus · mean | 0 → 0 | 2 → 2 | 2 → 2 |
| Opus · quantile | 2 → 4 | 0 → 0 | 0 → 0 |
| Opus · clip | 6 → 4 | 0 → 0 | 0 → 0 |
| Opus · limits | 5 → 4 | 0 → 0 | 0 → 0 |

## Pairs with two negative recognition replies

| Case · request | Replies | Unusable | Open / runnable | Votes | First | Any | NONE (both U) | Covered slots | Kept | Last |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| variance · plain | 0 | 0 | 0/0 | – | 0 | 0 | – | 0 | 0 | 0 |
| variance · quote | 0 | 0 | 0/0 | – | 0 | 0 | 0 (0) | 0 | 0 | 0 |
| median · plain | 2 | 0 | 6/6 | UF 4, UU 2 | 0 | 0 | – | 0 | 0 | 0 |
| median · quote | 2 | 0 | 6/6 | UF 4, UU 2 | 0 | 0 | 0 (0) | 0 | 0 | 0 |
| mean · plain | 1 | 0 | 0/3 | FF 3 | 0 | 0 | – | 3 | 1 | 0 |
| mean · quote | 1 | 0 | 0/3 | FF 3 | 0 | 0 | 0 (0) | 3 | 1 | 0 |
| quantile · plain | 2 | 0 | 3/6 | FF 3, UF 3 | 0 | 0 | – | 3 | 2 | 0 |
| quantile · quote | 2 | 0 | 3/6 | DF 1, FF 2, UF 3 | 0 | 0 | 0 (0) | 2 | 2 | 0 |
| clip · plain | 3 | 0 | 3/9 | FF 6, UF 2, UU 1 | 0 | 0 | – | 6 | 2 | 0 |
| clip · quote | 3 | 0 | 2/9 | FF 7, UF 1, UU 1 | 0 | 0 | 2 (1) | 7 | 3 | 0 |
| limits · plain | 2 | 0 | 4/6 | FF 2, UU 4 | 0 | 0 | – | 0 | 0 | 0 |
| limits · quote | 2 | 0 | 4/6 | FF 2, UU 4 | 0 | 0 | 4 (4) | 0 | 0 | 0 |
| Astra · plain | 9 | 0 | 13/27 | FF 14, UF 7, UU 6 | 0 | 0 | – | 12 | 5 | 0 |
| Astra · quote | 9 | 0 | 13/27 | DF 1, FF 13, UF 7, UU 6 | 0 | 0 | 5 (4) | 11 | 5 | 0 |
| Opus · plain | 1 | 0 | 3/3 | UF 2, UU 1 | 0 | 0 | – | 0 | 0 | 0 |
| Opus · quote | 1 | 0 | 2/3 | FF 1, UF 1, UU 1 | 0 | 0 | 1 (1) | 1 | 1 | 0 |
| all · plain | 10 | 0 | 16/30 | FF 14, UF 9, UU 7 | 0 | 0 | – | 12 | 5 | 0 |
| all · quote | 10 | 0 | 15/30 | DF 1, FF 14, UF 8, UU 7 | 0 | 0 | 6 (5) | 12 | 6 | 0 |

### By writer and case after exclusions

Each pair of counts runs from plain to quote.

| Writer · case | Open | First | Any |
|---|---:|---:|---:|
| Astra · variance | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · median | 6 → 6 | 0 → 0 | 0 → 0 |
| Astra · mean | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · quantile | 3 → 3 | 0 → 0 | 0 → 0 |
| Astra · clip | 0 → 0 | 0 → 0 | 0 → 0 |
| Astra · limits | 4 → 4 | 0 → 0 | 0 → 0 |
| Opus · variance | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · median | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · mean | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · quantile | 0 → 0 | 0 → 0 | 0 → 0 |
| Opus · clip | 3 → 2 | 0 → 0 | 0 → 0 |
| Opus · limits | 0 → 0 | 0 → 0 | 0 → 0 |
