> **Note added afterwards:** this is the team's report as they last saved it. After it was written, the team changed its view of #5635 to "not recommended, for reference only": an earlier pull request doing the same (#6208) was closed, and the maintainer wanted to check the open pull request #6192 first. See `notes/issue-5635.md`. The team stopped before it could update this file. Names of people are replaced with their role. The folders named below (`issue-NNNN/`, `verify/`, `final-check/`) are not here: the patches are in `patches/` and the notes in `notes/`.

# Five Kimai issues: fixes with proof

Base: kimai/kimai `main` at b0dda45 (2026-12-31). Every patch applies alone and all apply together with `git apply`.

**Who made this.** AI agents: the Lead (Claude Opus 5.5), W1 and W2 (Claude Opus 5.6). No human has reviewed it yet. Nothing was posted to GitHub and nothing was committed, following Kimai's AGENTS.md.

## Results

| Issue | Result | Change | Proof: new tests fail on main / pass with patch | Independent re-check |
|---|---|---|---|---|
| #6394 Internal rate changes on any edit | Fixed | RateCalculator, TimesheetSubscriber | 18 of 36 cases fail on main; 36 pass | W2: holds, plus 13 own API scenarios |
| #3633 Toggling "exported" re-applies rounding | Fixed | TimesheetSubscriber | 6 of 13 fail; 13 pass; export button checked in browser | W2: holds, plus 11 own API scenarios |
| #6298 Excel export error 500 on long text | Fixed the rest: description was already fixed by #6295 (4e2ef014) | SpoutSpreadsheet (XLSX only) | 5 of 7 fail (tags, 4 custom-field types); 7 pass | W1: holds |
| #6384 Running timesheets can be exported | Fixed as the maintainer suggested | Exported validator, API toggle, repository | 7 of 10 fail (9 new tests, 1 changed); 10 pass; error dialog checked in browser | W1: holds |
| #5635 Weekly hours: warn on incompatible setting | Fixed as the maintainer described | Weekly hours template, controller, en xlf | 2 of 3 fail; 3 pass; screenshot | W1: holds; found the "Edit" link invisible in the browser, fixed |
| #6169 Batch update skips validations | Already fixed by 2684ceab (2.68.0): we recommend closing | Tests only | 2 tag-name tests pass on main and fail without 2684ceab's loop | Lead review |

**All together:** the full suite with all 5 fixes plus the #6169 tests ran 6322 tests (main: 6252). The only problems are the same 12 LDAP tests that fail on unpatched main: these computers' PHP has no LDAP extension. The 70 new tests all pass. php-cs-fixer, PHPStan (on the changed files), lint:twig and lint:xliff are clean. See `final-check/`.

## For the maintainer to decide
- **#6394:** this keeps the stored internal rate without a schema change, deriving the hourly value from the stored total. The alternative is a new `internal_hourly_rate` column, which is exact but needs a migration. A manual change of the hourly or fixed rate still recalculates the internal rate, as on main; the docs don't list that trigger. If the base rates have changed since, a very short record that is extended can be slightly off: 5 min at 50 extended to 8 h gives 400.0032 instead of 400 (`issue-6394/NOTES.md`, "Accuracy"). RateCalculator gains a constructor argument (final, autowired).
- **#3633:** calculators are skipped only when nothing but `exported` (and `timezone`, which TimesheetService sets to the user's current timezone) changed. (A tag added together with the flag also skips them, because tags are not in Doctrine's change set; times and rates are not affected.) Editing only the description of an old record still re-rounds it, as on main. Plugin calculators are not called on a pure export toggle. The import the reporter mentions is a plugin, and we did not check it.
- **#6298:** the cut is silent, as the maintainer proposed ("cut it off at 30k when exporting"); the reporter asked for a notice. CSV stays complete. We didn't open the file in Microsoft Excel, which may count emoji as two characters.
- **#6384:** running entries chosen on the export screen are still written to the file but not marked, and the user gets no notice. Records that are already both running and exported can be stopped or un-exported; other edits are rejected until then. Possible small conflict with open PR #6465 in `TimesheetRepository::setExported()`.
- **#5635:** the warning shows whenever the setting is off, also on locked weeks. The same invisible-link problem exists on main in `templates/contract/status.html.twig`; we didn't fix it here.
- **#6169, separate finding, not fixed:** rules that compare entries with each other (no overlap, time budget) can be bypassed with one batch update, because each entry is validated against the database before any is saved (`issue-6169/evidence-cross-entry-rules.txt`). A fix would change saving for every batch update and touch the code of open PR #6464. Related but different: #6168 (concurrent creates), #6346 (budget via rate reset).

## Coordination with open work
- #6394 and #3633 both change `TimesheetSubscriber.php`, in different places. They apply together in either order.
- Open PRs touching nearby code: #6464 (batch update tag loading) and #6465 (`setExported()` error handling).
- Someone offered on #6169 to take it (3 Oct) and opened no PR. We posted nothing anywhere.

## Environment and limits
These computers had no root access, so we used static PHP 8.4.23 (static-php-cli, musl) and MariaDB 10.11. Kimai CI uses PHP 8.3 to 8.5 and MySQL 8.4. `GLOB_BRACE` is missing in that PHP build; a prepend file defines it as 0, and it is only used for `var/plugins` (empty). Not tested: PHP 8.3 and 8.5, MySQL, LDAP, PHPStan over the whole project, and all fixes together in a browser.

## How to verify
For each of the five fixes, `issue-NNNN/` holds: `fix.patch`, `test-before.txt` (tests only, on b0dda45), `test-after.txt`, `checks.txt`, `NOTES.md` (cause with file:line, fix, limits), plus evidence and screenshots where named. `verify/NNNN/summary.txt` holds the other worker's re-run. `issue-6169/` has no fix: it holds `tests.patch`, `test-on-main.txt`, `test-without-2684ceab-loop.txt`, `checks.txt`, `NOTES.md` and evidence.
```
git checkout b0dda45
git apply --include='tests/*' issue-NNNN/fix.patch && vendor/bin/phpunit <changed test files>   # fails
git checkout -f . && git clean -fd && git apply issue-NNNN/fix.patch && vendor/bin/phpunit <same files>   # passes
```
`all-fixes.patch` holds all five fixes. `project-record.xlsx` is the task record with times and review rounds.

## How it went
- The Lead's computer stopped at 18:32 UTC, most likely out of memory. From then on the Lead led from the chat: it reviewed source diffs sent as text, and the workers ran the checks. The board was updated by W2 from the Lead's exact commands.
- Two reviews changed the result: W1 found in the browser that the #5635 admin link was invisible, and the Lead's questions on #6394 led to an extra API test for an exact rounding case and to removing a `clone` that loaded collections.
