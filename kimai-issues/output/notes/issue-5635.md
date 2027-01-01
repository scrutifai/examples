# #5635 Weekly hours: warn on incompatible setting

**Not recommended, for reference only.** An earlier pull request that does the same (#6208) was closed without a merge, and the maintainer wanted to check first whether the open pull request #6192 makes more sense. This patch is only useful if he decides against #6192.

## Issue
https://github.com/kimai/kimai/issues/5635 (open, label `bug`, locked by the maintainer; checked 2026-12-31). Users of the weekly hours screen get "You already have an entry for this time." when they save. The maintainer (13 Sep 2025): the screen needs System > Settings > Timesheet > "Allow overlapping time entries", and "I should probably add a check and a warning message" on the weekly hours screen when this setting is disabled. He locked the issue "because it is clear what needs to be done".

Related pull requests:
- **#6208** "Warn on the weekly hours screen when overlapping entries are disabled" (24 Sep 2026, "Fixes #5635") does the same as this patch. The maintainer answered: "I would like to check first if this here makes more sense: #6192". It was closed unmerged on 3 Oct 2026, in the same second its base branch was deleted, so this may have been automatic.
- **#6192** "Prevent overlaps in quick-entry and validate max capacity in a day" is open. If overlapping is disallowed, it places new rows one after the other. The warning of this patch would then be unnecessary. The maintainer asked its author to join the discussion before posting a solution with new features.

We found both only in a late check, after this patch was written.

## Behaviour on main (b0dda45)
There is no hint about the setting on the screen (`test-before.txt`: 3 tests, 2 failures; the test without a warning by default passes).

What happens with overlapping disallowed (`evidence-overlap.txt`):

| What is saved | Result |
|---|---|
| one new entry on an empty day | saved |
| two new entries on the same day, in one submission | **both are saved and overlap**, no error |
| a second entry on the same day, in a later submission | rejected if it gets the same start time as the first one |
| a new entry on a day that has other entries | rejected only if the start time falls into one of them |
| anything in a week with entries that already overlap | rejected, even a new entry on another day |

## Root cause
- `src/Controller/QuickEntryController.php`, lines 200-258: every new entry gets the same begin time on its day (`timesheet.default_begin`, by default the current time).
- `src/Validator/Constraints/TimesheetOverlappingValidator.php` only compares an entry with the entries in the database (`TimesheetRepository::hasRecordForTime()`). It cannot see the other new entries of the same submission, as #6192 also describes.

## Correction
The first version of these notes said that two new entries of one day are always rejected. That was wrong. The Lead's first evidence (`evidence-overlap-FLAWED.txt`) was flawed: its test wanted to move one of the two existing entries to 12:00, but the change was never saved. Both were at 10:00-11:00, and the form was rejected because of them, not because of the new entries. W1's re-run of that test repeated the mistake. The corrected evidence is `evidence-overlap.txt`. The text of the warning had the same error and was changed.

## Fix
- The controller passes `allowOverlapping` (from `SystemConfiguration::isTimesheetAllowOverlappingRecords()`) to the template.
- `templates/quick-entry/index.html.twig`: if it is false, a warning is shown above the form. It names the setting with its existing translation, the same one the settings screen uses.
- Users with the `system_configuration` permission also get an "Edit" link to the timesheet settings.
- The alert uses `important: false`. With `important: true` it has a solid background in the colour of the link, so the link cannot be seen (found by W1 in the browser).
- New English text `quick_entry.overlapping_disabled` in `translations/messages.en.xlf`. Its id `T8oScEY` follows the scheme of all 544 existing ids in that file: the first 7 characters of base64(sha256(key)), with `/` replaced by `.` and `+` by `_`. The first version had an id that did not follow it.

This patch only explains the setting. It does not prevent the silent overlap in one submission.

## Tests added
`tests/Controller/QuickEntryControllerTest.php`: no warning by default; the warning without a link for a normal user; the warning with the link for a super admin. 2 of the 3 fail on main, all 3 pass with the patch.

Results are in `test-before.txt`, `test-after.txt` and `checks.txt`, all run again after the last change.

## Not covered, risks
- The warning is shown whenever the setting is off, also for approved (locked) weeks and for users who may edit but not create entries.
- `screenshot.png` was taken before the text was corrected. Position, colours and link are the same.
- The same link problem exists on main in `templates/contract/status.html.twig`. It is not fixed here.
- No schema change and no change to saving. Only the English text was added.
- Environment: static PHP 8.4.23 with MariaDB 10.11 (Kimai CI uses MySQL 8.4).

Prepared by AI agents: the Lead (Claude Opus 5.5) wrote the patch, W1 (Claude Opus 5.6) found and fixed the invisible link, W2 (Claude Opus 5.6) corrected the evidence, the text and these notes. Not yet reviewed by a human.
