# #6384 Running timesheets can be marked as exported

## Issue
https://github.com/kimai/kimai/issues/6384 "Teamlead can stop running but already exported timesheets" (open, no pull request mentions it, checked 2026-12-31).

A running timesheet can be marked as exported. When it is stopped later, its duration and rate change although it was already exported.

The maintainer answered in the issue (12 Dec) that stopping such a record is "purposely possible" and that "we should prevent running timesheets from being exported". This patch does that. The stop permission is not changed.

## Reproduction on main (b0dda45)
Every way of marking a running timesheet as exported that we tested works on main:

| Way | main b0dda45 | with this patch |
|---|---|---|
| API `PATCH /api/timesheets/{id}/export` (also the toggle buttons on the export screen) | exported | 400 with a message |
| API `PATCH /api/timesheets/{id}` with `exported` | exported | 400 with a message |
| Edit form | exported | form error |
| Batch update | exported | form error |
| Export screen with "mark as exported" | exported | running entries are skipped |

## Root cause
Nothing compares the exported flag with the running state:
- `src/Validator/Constraints/TimesheetExportedValidator.php` only checks whether a user may edit a record that is already exported.
- `src/API/TimesheetController.php`, `exportAction()`: changes the flag and saves without validation.
- `src/Repository/TimesheetRepository.php`, `setExported()`: a direct database update, so validators never run.

## Fix
- `TimesheetExportedValidator`: a timesheet that is running and exported is invalid ("A running timesheet cannot be exported."). This covers the edit form, the batch update and the normal API endpoints.
- `exportAction()`: runs this one constraint before saving. Other rules, such as lockdown or budget, are deliberately not added to the toggle.
- `setExported()`: only updates records that have an end.
- One new English text in `translations/validators.en.xlf`.

## Tests added
- `TimesheetExportedValidatorTest`: the new rule.
- `TimesheetRepositoryTest`: `setExported()` marks the stopped entry and skips the running one.
- `API/TimesheetControllerTest`: the toggle and the normal PATCH are rejected for a running entry. A running entry that is already exported can still be un-exported and can still be stopped.
- `ExportControllerTest`: an export with "mark as exported" leaves a running entry unmarked.
- `TimesheetTeamControllerTest`: batch update and edit form reject it.

Of the 10 tests run for the before/after comparison, 7 fail on main and all 10 pass with the patch. The 3 that also pass on main are the un-export test, the stop test and one existing validator test.

**One existing test was changed:** `TimesheetExportedValidatorTest::testDoesNotTriggerWithPermission` used an exported entry without an end, which is now invalid. It now sets an end. What it checks is the same.

Results are in `test-before.txt`, `test-after.txt` and `checks.txt`.

## Checked by reading the code, not by a test
- Invoices and the command `export:create --set-exported` only load stopped entries (`STATE_STOPPED`, and neither offers a way to change it). Both also use `setExported()`.
- Restarting or duplicating an exported entry is not affected, because the copy is never exported.
- Creating a running entry with `exported` set, or removing the end of an exported entry, should now be rejected by the same validator.

## Behaviour to know about
- The export screen can include running entries if the user selects that state (the default is stopped only). They are still written to the file, but not marked, so they can be exported again after they are stopped. The user gets no notice about this.
- Records that are already running and exported stay as they are. They can be stopped, or un-exported by a user with the permission. Any other edit should be rejected until then (read from the code, not tested).
- An API client that marks running entries as exported now gets a 400.
- The export screen still shows the toggle button for running entries. "Mark all" sends one request per entry, so only the running ones are refused.

## Not covered
- How the browser displays the new error was not checked.
- Plugins that write the flag directly to the database.
- The open pull request #6465 changes the `catch` block of the same `setExported()` method, so a small merge conflict is possible.
- Only the English text was added.

Prepared by an AI agent (Claude Opus 5.6), reviewed by the team Lead; not yet reviewed by a human.
