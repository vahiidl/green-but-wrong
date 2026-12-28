# Which answers get a second reading?

27 December 2026 · fixed before selecting items. The two earlier studies
and their aggregate results were already public. The packet builder
worked on both. This is practice.

## Reproduce the packet by hand

Use the public answers and votes at `8e50238`. The sampling rule was
committed in `3fe9873` before opening the individual votes for this task. One item is one input,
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

This proposal concerned predictions. The [current plan](../advice/PLAN.md) scores test files.

For a later comparison, fix the groups, cases, equal number of answers
per case and group, and minimum gain in whole answers before collecting
data. Assign file names and IDs before reading answers. Judges read every
entry for practice. The proposal limited review to predictions that
rejected the affected result and accepted the repair.

**Clarified on 27 December after making the packet.** For this later
study only, take plain first, then advice groups by ASCII label. Start
all counts at zero. Use step 2 above, but take a rejection first to
avoid using up its answer. Use the first reader’s votes. Take one
does not follow, one follows and one cannot settle per group.
For a missing category fill from cannot settle, does not follow,
follows, in that order. Leave a slot empty if none remains and flag
any group with no rejections available.

Compare each kind of advice to plain. An answer earns one point if at
least one entry rejects the old result for the intended error, accepts
the repair and has a reason and prediction that follow. Count each answer once. Have a second
reader judge the sample independently with the group and first
votes hidden. Then write down two totals for each group.

- **Low** counts definite points only. A single unopposed follows vote
  is definite, as are two follows votes. Two rejections or a lone
  rejection give no point. Different votes or any cannot settle
  vote leave that entry doubtful.
- **High** adds each remaining answer that could earn a point if its
  doubtful entries passed. An entry that failed the program check
  cannot earn a point.

Subtract plain high from advice low, then plain low from advice high.
Classify each endpoint as gain (at least the preset positive minimum),
loss (at least that much in reverse), or neither. If the labels differ,
send **every** answer contributing to the gap between low and high on
either side for independent review, including all its doubtful entries.
This covers joint changes too. Take the union across comparisons and
the fixed sample. Skip entries already read twice. Preserve the
independent votes. After both votes, readers can settle a dispute only
by agreeing on a calculation or rule in the supplied text. Record that
decision separately. Recheck the bounds with any agreed revisions.
If the labels still
differ, report that comparison as inconclusive.

For example, with a minimum of two, advice at 5–6 and plain at 4–4
gives gains of one or two. Review the uncertain answer. At 7–8 against
4–4 either outcome clears two. Only the fixed sample is needed there.
The practice packet uses the earlier votes but no program outcomes.

**Limit of this rule (28 December 2026).** These totals work for a cutoff
in whole answers. The [later simulation](../power/PLAN.md#what-counts)
uses an interval across cases. Where the gains occur matters too.
Two totals can both clear the cutoff while only one interval excludes
zero. The totals alone cannot tell us which disputes need review there.
