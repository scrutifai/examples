# #3633 Export marking with different rounding settings

## Issue
https://github.com/kimai/kimai/issues/3633 (open, label `bug`, no open PR found, checked 2026-12-31).
Marking a record as exported or not exported applies the current rounding rules again. If the rounding settings were changed since the record was saved, its times, duration and rates change. The maintainer: "I agree that toggling the export flag should not change the times."

## Reproduction on main (b0dda45)
A record is saved as 10:03 - 11:17 with the default rounding (1 minute). Then the rounding of begin, end and duration is set to 15 minutes and only the exported flag is changed. See `evidence-ways.txt`:

| how the flag is changed | result on main |
|---|---|
| export button (`PATCH /api/timesheets/{id}/export`) | **10:00 - 11:30**, rate changed too |
| API `PATCH /api/timesheets/{id}` with `{"exported": true}` | **10:00 - 11:30** |
| batch update, only "exported" | **10:00 - 11:30** |
| edit form, only "exported" | **10:00 - 11:30** |
| "mark as exported" when creating an export or invoice | 10:03 - 11:17, not affected |

The last one is not affected because `TimesheetRepository::setExported()` runs an update query on this one column, without the Doctrine listeners.

## Root cause
`src/Doctrine/TimesheetSubscriber.php:61`: for every changed record all calculators run, no matter which field was changed. `DurationCalculator` calculates the duration from begin and end and applies the current rounding rules (`src/Timesheet/Calculator/DurationCalculator.php:33`), `RateCalculator` then calculates the rates from the new duration.

## Fix and why this approach
`TimesheetSubscriber` does not run the calculators if the exported flag is the only change. All ways listed above save through this listener, so there is one place to change and no controller, API or repository code is touched.

- If anything else is changed together with the flag (times, description, rates, billable, custom-fields), the calculators run as before, so rounding still applies when times change.
- A changed `timezone` is ignored in this check. `TimesheetService` adjusts the timezone of the record to the current timezone of its user on every update. Without this, the bug would still happen for users who changed their timezone. Begin and end stay the same point in time.
- The changes of the record are still re-computed, otherwise the modified date (set by `ModifiedSubscriber` right before) would not be saved.

## Tests added
- `tests/Doctrine/TimesheetSubscriberTest.php`: 8 changesets which must or must not run the calculators, and a new record that is created as exported.
- `tests/API/TimesheetControllerTest.php`: export button on and off, the same after a timezone change, `PATCH` with only `exported`, and `PATCH` with `exported` and `end`, which must still be rounded.

`test-before.txt`: 6 of the 13 new cases fail on b0dda45, the other 7 describe behaviour that must not change. `test-after.txt`: all 13 pass.

## What is not covered, risks, BC impact
- **Import:** the reporter says the same happens "by importing a timesheet". Kimai core has no import (it is a plugin), so this could not be checked. An import creates new records, and rounding rules are applied to new records on purpose. This fix does not change that.
- **Other edits:** changing e.g. only the description of an old record still applies the current rounding rules, as before. The issue and the maintainer's answer are only about the exported flag.
- **Records that were already changed** by toggling the flag cannot be restored.
- **BC:** no schema, API or translation change. Calculators from plugins are no longer called if only the exported flag was changed. A plugin that relies on that would need an event listener instead.
- **Related:** #6394 (internal rate) is a separate patch that touches another method of the same class. Both patches apply alone and together, in any order.
- **Environment:** static PHP 8.4.23 with MariaDB 10.11 (Kimai CI uses MySQL 8.4). The full test suite is run separately with all patches.

Prepared by an AI agent (Claude Opus 5.6). Review by the team is pending; not yet reviewed by a human.
