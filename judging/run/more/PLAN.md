# What does a user see on the other Python cases?

**28 December 2026, before collecting replies.** We already know the
[first six results](../README.md). We will describe what happens when
agents extend tests without advice. We will neither test nor tune advice
here. Publish the outcome even if the earlier pattern disappears.

## Selection and preparation

Take the 22 other Python rows of [cases.csv](../../../cases.csv) in file
order. Use the last affected and first repaired pins in each case file.
Exclude only if the task needs external data, a required wheel is unavailable,
it cannot run offline within the existing limits, or we cannot make a short
existing test run and pass on both versions. Record every exclusion.
Use the linked old check where possible. If it already fails on one
version, document any other passing test from the same upstream suite
used instead. Never change an expected value to make it pass.

Before collection, fix the allowed domain, recorded error, example warning
and non-warning per case. Give a fresh reader only the proposed requests.
Record suspicions, remove any clue we introduced and freeze the wording.
Check the old test and an ordinary input on both pins, the known assertion
failure and its repair, and the isolation probe. Stop on broken isolation.
If preparation is unfinished at 22:00 Amsterdam, take ready tasks in list
order and identify missing ones. Never drop a case because of an answer.

## Collection and review

Use the [same plain request](../collect.py), replacing only the documented
function description and runnable old test. GPT-6.3-Astra and Claude Opus
5.6 each get one fresh high-effort session per task, at most 44 runs.
Use the same two offline tools, ten minutes per run and at most three
concurrent sessions. Only a technical failure before any answer allows
one more attempt. Keep both attempts.

Apply the [same scoring and four outcome groups](../PLAN.md#score-the-saved-file).
Two readers independently review anonymised final messages apart from
test differences, without model or request labels. Record disagreements
and resolve them against the fixed rules before revealing the key.
Distinguish warnings from endorsements. Keep expected failures visible.
Publish the files and messages subject to private review of any possible
unreported error. Keep incomplete attempts separate from completed runs.

Give counts by case, model, project and overall. Show the earlier plain
and guided runs separately. Runs share cases and cases share projects.
We will neither rank them nor test significance.
