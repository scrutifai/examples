# #6169 Timesheet batch update form is not triggering all validations

**Result: the reported problem is already fixed on main. No fix is needed; the issue can be closed.**
`tests.patch` only adds a test. One related gap was found that the issue does not mention, see "Separate finding".

## Issue
https://github.com/kimai/kimai/issues/6169 (opened by the maintainer on 2026-09-07 for Kimai 2.66, open, label `bug`). The description only says "E.g. Tag names".

## What fixed it
Commit 2684ceab (Release 2.68.0, PR #6184, 2026-10-03). `TimesheetAbstractController::multiUpdate()` now calls `TimesheetService::validateTimesheet()` for every timesheet before saving. That runs all constraints of the `Timesheet` entity, and its `#[Assert\Valid]` on `$tags` includes the tag name rules.

## Evidence
The same input was sent through the single edit form and the batch update form on main b0dda45, as super admin. Tag names were tested with both versions of the tag field (select list, and text field above 500 tags).

| Input | Single edit | Batch update | Batch without the loop from 2684ceab |
|---|---|---|---|
| tag `valid-tag` | saved | saved | saved |
| tag `<b>bold</b>` | rejected | rejected | **saved** |
| tag `foo"bar` | rejected | rejected | **saved** |
| tag `x` (too short) | rejected | rejected | **saved** |
| existing tag with an invalid name | rejected | rejected | **saved** |
| tag with 150 characters, select list | error 500 | error 500 | error 500 |
| tag with 150 characters, text field | saved, cut to 100 | saved, cut to 100 | saved, cut to 100 |
| fixed rate -5 | rejected | rejected | **saved** |
| hourly rate -5 | rejected | rejected | **saved** |
| break longer than the duration | rejected | rejected | **saved** |
| break `-1:00` | rejected | rejected | rejected |
| break `foo` | rejected | rejected | rejected |
| custom field above its length limit | rejected | rejected | rejected |

The last column is an experiment: only the validation loop was removed from main. It brings the reported bug back, so this loop is what fixed it.

Files: `evidence-single-vs-batch-on-main.txt`, `evidence-batch-without-2684ceab-loop.txt`, scripts in `probe-scripts/`.

## Validations compared
Both forms run the same `Timesheet` entity validation. It includes the entity's own rules and all 13 `TimesheetConstraint` classes: Basic, BudgetUsed, Deactivated, Exported, FutureTimes, Lockdown, LongRunning, NegativeDuration, Overlapping, ProjectLocked, Restart, TeamAccess, ZeroDuration.

- Tested in both forms: tag names, rates, break, custom field constraint, NegativeDuration, Overlapping, BudgetUsed.
- Not tested one by one: the other constraint classes. They run through the same call (`TimesheetValidator` loops over all of them).

## Tests added (`tests.patch`, tests only)
`TimesheetControllerTest::testMultiUpdateRejectsInvalidTagNames` with two tag names. It passes on main (`test-on-main.txt`) and fails without the loop from 2684ceab (`test-without-2684ceab-loop.txt`). Main has no batch update test for tag names yet. Checks are in `checks.txt`.

## Separate finding: entries of one batch are not compared with each other
Each entry is validated against the database before any entry of the batch is saved. Two entries that only conflict with each other both pass. Both rules are off by default, so this only affects installations that forbid overlapping records or overbooking.

| Case (2 entries) | Single edit, one after the other | Batch update |
|---|---|---|
| Overlapping records forbidden: two overlapping entries of different users are assigned to the same user | second one rejected | **both saved, they overlap** |
| Overbooking forbidden: two 4:00 entries are moved to a project with a 5:00 time budget | second one rejected | **both saved, 8:00 of 5:00** |
| The conflict is with a record outside the batch, or one entry alone is too long | rejected | rejected |

Evidence: `evidence-cross-entry-rules.txt`.

Not fixed here. It would mean validating and saving entry by entry inside one transaction, which changes how every batch update is saved. That is a maintainer decision.

Related issues, neither covers this case:
- #6168: concurrent creates bypass the overlap rule (two requests at the same time; here it is one request).
- #6346: budget overbooked because the rate reset makes a record billable after validation.

A search of the issues for "batch update overlap", "batch update budget", "batch overlapping" and "multi-update" found no other match.

## Small differences, not changed
- The batch form shows these errors above the form; the single edit form shows them at the field.
- In both forms, a rejected new tag name still leaves a row in `kimai2_tags`, because the form types save new tags before validation (`TagsSelectType`, `TagArrayToStringTransformer`).
- In both forms, a new tag above 100 characters gives an error 500 if it is posted directly to the select list. In the browser new tags are created through the API first; that path was read in the code, not tested.

## Coordination
- Open PR #6464 (load tags once per batch update) changes the same `multiUpdate()` method. `tests.patch` does not touch that method, but both add tests to `TimesheetControllerTest.php`.
- A contributor asked on 2026-10-03 to take this issue. No pull request mentions it (checked 2026-12-31).
- Nothing was posted on GitHub.

Prepared by an AI agent (Claude Opus 5.6), reviewed by the team Lead; not yet reviewed by a human.
