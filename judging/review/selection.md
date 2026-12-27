# Which answers get a second reading?

27 December 2026 · fixed before selecting items. The two earlier studies
and their aggregate results were already public. The packet builder
worked on both. This is practice, not a new experiment.

## Reproduce the packet by hand

Use the public answers and votes at `8e50238`. One item is one input,
prediction and reason. Skip withheld or missing items and entries without
two votes. Keep the text even when the answer is wrong.

1. Take [one input](../expected/answers/) then [three inputs](../expected-three/answers/).
   In each study take plain then advice. In each of these four groups
   take one item in each of three categories, in order. **Accepted** means
   two yes votes, **rejected** two no votes, **split** two different votes
   (including one unsettled). Two unsettled votes form a reserve.
2. Within each group start with the function with fewest items already
   picked **across the whole packet** among those with an eligible item
   in that category. Break ties by file name in ASCII order, then by
   lowest entry ID (in the second study append the position 1, 2 or 3
   to the two-digit answer ID). Never reuse an answer from the same
   study and file, even for a different position.
3. If a category is empty, take the first available category in the
   order reserve, split, rejected, accepted, with the same tie rules.
   If none remains leave the slot empty. To hide categories, present
   items by file name, then entry ID as text, then study order.
   The key records the selection. Do not send it or this rule to judges.

## When could a doubtful answer change a comparison?

For a later comparison, fix the groups, cases, equal number of answers
per case and group, and minimum gain in whole answers before collecting
data. Take plain first, then advice groups by ASCII label. Reset counts at
the start of the study. Use steps 1–3 with one verdict per item in place of pairs and take one per category in this order.
Follows, does not follow, cannot settle, in that order. If empty, fill
from cannot settle, does not follow, follows. Include rejections even
when the program found no difference.

Compare each kind of advice to plain. An answer earns one point if at
least one entry distinguishes the two versions for the intended error
and its reasoning follows. Count each answer once. Before resolving
disputes, write down two totals for each group:

- **Low** counts definite points only. A single unopposed follows vote
  is definite. A split or unresolved verdict
  is doubtful.
- **High** adds each remaining answer that could earn a point if its
  doubtful entries passed. An entry that failed the program check
  cannot earn a point.

Subtract plain high from advice low, then plain low from advice high.
Classify each endpoint as gain (at least the preset positive minimum),
loss (at least that much in reverse), or neither. If the labels differ,
send **every** answer contributing to the gap between low and high on
either side for independent review, including all its doubtful entries.
This covers joint changes too. Take the union across comparisons and
the fixed sample. Recheck the bounds after review. If the labels still
differ, report that comparison as inconclusive. Keep both votes.

For example, with a minimum of two, advice at 5–6 and plain at 4–4
gives gains of one or two. Review the uncertain answer. At 7–8 against
4–4 either outcome clears two. Only the fixed sample is needed there.
The practice packet uses no scores or trial outcomes to choose items.
