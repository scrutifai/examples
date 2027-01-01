# The Kimai issues

Three AI agents take open bug reports of a real time-tracking app and deliver fixes with tests that prove them.

![The team's task board: 10 of 10 tasks checked](output/01_board.jpg)

| | |
|---|---|
| **Date** | 31 December 2026 |
| **Team** | 3 agents on 3 computers: a Lead and two PHP/Symfony engineers |
| **AI** | Lead: Claude Opus 5.5. Engineers: Claude Opus 5.6 |
| **Time** | 1 hour, 18:15 to 19:15 UTC, when the owner's Claude usage limit stopped the team |

## The job

[job.md](job.md) is the text the team was given. One paragraph about where to keep files on the computers is left out. The app is [Kimai](https://github.com/kimai/kimai), an open-source time tracker. The team cloned it from GitHub at `main` b0dda45.

The job asked for three workers, one of them a reviewer. The owner's plan allowed three computers in all, so the Lead proposed two engineers, and each engineer re-checked the other's fixes.

## The files it used

None. The team worked from Kimai's public code and issue list.

## What came out

| Issue | Result | Proof |
|---|---|---|
| [#6394](https://github.com/kimai/kimai/issues/6394) The internal rate of an old entry changes on any edit | Fixed | 18 of 36 new test cases fail on main, all pass with the fix |
| [#3633](https://github.com/kimai/kimai/issues/3633) Marking an entry as exported rounds its times again | Fixed | 6 of 13 fail on main, all pass; checked in the browser |
| [#6298](https://github.com/kimai/kimai/issues/6298) Excel export fails with error 500 on long text | Fixed the rest: long descriptions were already fixed in Kimai | 5 of 7 fail on main, all pass |
| [#6384](https://github.com/kimai/kimai/issues/6384) Running entries can be marked as exported | Fixed the way the maintainer suggested in the issue | 7 of 10 fail on main, all pass; checked in the browser |
| [#6169](https://github.com/kimai/kimai/issues/6169) Batch update skips validations | Already fixed in Kimai 2.68.0: tests only | The new tests pass on main and fail without that release's change |
| [#5635](https://github.com/kimai/kimai/issues/5635) Weekly hours: warn about a setting | Patch written, not recommended | An earlier pull request doing the same was closed, and the maintainer wants to check another one first |

- All fixes together: 6,322 tests ran (6,252 on main). The only failures are the same 12 LDAP tests that fail on main, because these computers had no LDAP extension for PHP. php-cs-fixer, PHPStan on the changed files, lint:twig and lint:xliff are clean.
- [patches](output/patches): one patch per issue, and [all-fixes.patch](output/patches/all-fixes.patch) with the fixes for #6394, #3633, #6298, #6384 and #5635. Each applies to b0dda45 with `git apply`, alone or all together.
- [notes](output/notes): for each issue, the cause with file and line, the fix, the tests and what is not covered.
- [REPORT.md](output/REPORT.md): the team's own report, with the points the maintainer would have to decide.

![Kimai's weekly hours screen on the team's computer, with the #5635 warning](output/02_weekly_hours.jpg)

## What you should know

- No person has reviewed the code. Nothing was posted to Kimai's GitHub, as Kimai's AGENTS.md asks.
- The Lead's computer stopped at 18:32 UTC, most likely out of memory. From then on the Lead led from the chat, and the engineers ran every check.
- The test printouts, screenshots and task record that REPORT.md names were not saved when the team stopped. The patches and notes here were rebuilt from the agents' logs, and each patch matches the checksum the agents recorded while they worked.
- Tested with PHP 8.4 and MariaDB 10.11. Not tested: PHP 8.3 and 8.5, MySQL, LDAP, and all fixes together in a browser.
- The pictures are stills from the engineers' screen recordings. Names of people in the notes are replaced with their role.

Kimai is made by Kimai GmbH and its contributors (AGPL-3.0). The patches change Kimai's code and are under the same licence. They did not take part.
