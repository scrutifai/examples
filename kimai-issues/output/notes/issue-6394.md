# #6394 Internal rate of an existing timesheet changes on any edit

## Issue
https://github.com/kimai/kimai/issues/6394 (open, label `bug`, no comments, no open PR found, checked 2026-12-31).
A record loses its historical internal rate as soon as anyone edits it after the user's internal rate was changed, while the hourly rate is kept. The [rates documentation](https://www.kimai.org/documentation/rates.html) says "Existing records will never be changed retrospectively by changing a base rate" and lists customer, project, activity and user as the fields that lead to a re-calculation.

## Reproduction on main (b0dda45)
A 2 hour record is created with the user rates 1000 / 500 (internal), then the user rates are changed to 1100 / 550, then the record is edited with `PATCH /api/timesheets/{id}`. Expected internal rate 1000, result on main:

| edit | hourly rate | internal rate on main | expected |
|---|---|---|---|
| description only | 1000 | 1100 | 1000 |
| billable only | 1000 | 1100 | 1000 |
| begin and end moved, same duration | 1000 | 1100 | 1000 |
| 3 hours | 1000 | 1650 | 1500 |
| 30 minutes | 1000 | 275 | 250 |

A second effect with the same cause: if a rate factor applied (e.g. weekend 1.5), the hourly rate is stored including the factor, but the internal rate loses the factor on the next edit, even if no base rate was changed (`testInternalRateOfExistingRecordKeepsFactor`).

## Root cause
- `src/Timesheet/RateService.php:35`: `$hourlyRate = $record->getHourlyRate()` re-uses the hourly rate stored with the record.
- For the internal rate only the total is stored (`internal_rate`), there is no stored hourly value. So `RateService::calculate()` always takes the current rate rule or the current user preference, and `src/Timesheet/Calculator/RateCalculator.php:30` writes that result on every save.
- `RateResetCalculator` implements the documented rule, but it only clears stored values. That has no effect on a value which is re-calculated anyway.

## Fix and why this approach
`RateCalculator` keeps the internal rate of existing records:
- Duration unchanged: the stored internal rate is kept.
- Duration changed: the internal hourly rate is derived from the stored total and the previous duration, and applied to the new duration.
- If the current rates still give exactly the stored total for the previous duration, nothing was changed in between and the normal calculation is used. This step is needed because the stored total is rounded: 5 minutes at 50 per hour are stored as 4.1667, and extrapolating that to 8 hours gives 400.0032 instead of 400 (classic rounding), or 379.00 instead of 378.80 for 47.35 per hour with decimal rounding. Both cases are in the tests and fail without this step.
- Fixed internal rates (from a rule with a fixed price) do not depend on the duration and are kept as they are.

Calculated from the current rates, as before: new records, running records that are stopped, records without internal rate or previous duration, changes of project / activity / user, and "Recalculate prices" in the batch update.

`TimesheetSubscriber` now adds the previous duration to the changeset if the duration was changed by a calculator. Changing only begin, end or break does not change the duration before the `DurationCalculator` runs, so the previous duration was unknown to the calculators that run after it. Without this the two duration cases of the API test fail.

Alternative, not implemented: store the internal hourly rate in its own column, as suggested first by the reporter. That would be exact in all cases, but needs a migration of the timesheet table, and existing records would still need a derived value. This is a design decision for the maintainer, who has not commented on the issue yet.

## Tests added
- `tests/Timesheet/Calculator/RateCalculatorTest.php`: 29 cases for every condition above.
- `tests/API/TimesheetControllerTest.php`: the scenario of the issue with 5 different edits, plus a changed activity, which must still re-calculate all rates.

`test-before.txt`: 18 of the 35 new cases fail on b0dda45, the other 17 describe behaviour that must not change. `test-after.txt`: all 35 pass.

The conditions were also checked by removing them one by one: each removal makes at least one test fail, except for the "same duration" shortcut, which only saves a second calculation.

## Edit form and batch update (see evidence-forms.txt)
Both use the same subscriber as the API, so the same fix applies. Checked with a scratch test that is not part of the patch. "Recalculate prices" still re-calculates everything.

## What is not covered, risks, BC impact
- **Manual price changes:** if the hourly or fixed rate itself is edited, the internal rate is still re-calculated from the current rates, as on main. The batch update asks for exactly that (it sets the internal rate to null), and without an internal rate preference the internal rate follows the hourly or fixed rate. Whether a manual hourly rate should leave the internal rate alone is a question for the maintainer.
- **Edit form with more than 2 decimals:** the form shows the hourly rate with 2 decimals. If the stored rate has more (e.g. 133.3333), saving the form already changes the hourly rate on main (to 133.33). That counts as a manual price change, so the internal rate is re-calculated in this case.
- **Accuracy:** if the base rates did change and the duration is edited, the internal rate is derived from a rounded total. For very short records the result can differ slightly from the original hourly rate.
- **Fixed price records with a duration based internal rate:** if the user's internal rate is 0 now, a changed duration keeps the stored total instead of scaling it.
- **Records that already lost their internal rate** cannot be restored.
- **Duplicated and restarted records** are new records and use the current internal rate, as before.
- **BC:** no schema, API or translation change. The constructor of the final class `RateCalculator` has a second argument (autowired). Calculators from plugins may now see `duration` in the changeset where it was missing before. One additional rate lookup is done if the duration was changed.
- **Environment:** static PHP 8.4.23 with MariaDB 10.11 (Kimai CI uses MySQL 8.4). The full test suite is run separately with all patches.

Prepared by an AI agent (Claude Opus 5.6). Review by the team is pending; not yet reviewed by a human.
