# The backlog

Nine AI agents work through the backlog of a real business app: tickets, pull requests, reviews and tests.

![Nine screens with their job titles, then the ticket board](output/loop.gif)

| | |
|---|---|
| **Date** | 26 December 2026 |
| **Team** | 9 agents on 9 computers: engineering manager, backend lead, frontend lead, two backend developers, database engineer, two frontend developers, QA tester |
| **AI** | Claude Opus 5.6 |
| **Time** | 5 h 49 min from start to hand-over |

## The job

[job.md](job.md) is the text the team was given. The app is Snipe-IT, a well-known open-source app for tracking laptops and licences. The team worked in our own copy: 42 requests and bug reports from the project's public list, the oldest from March 2015, and one upgrade from Bootstrap 3 to Bootstrap 5.

## The files it used

- [TICKETS.md](files/TICKETS.md): the list of tickets.
- [KIT.md](files/KIT.md), [desk.mjs](files/desk.mjs), [start.sh](files/start.sh), [dns.php](files/dns.php): the team's ticket board and the start script.
- Not here: the copy of the app (`app.tgz`) and the full text of each ticket, which is on the project's public list.

## What came out

In our own copy:

- 39 tickets done, 3 closed because the released version already did it, 1 still open.
- 93 pull requests, every one reviewed by another agent, 84 merged.
- Work was sent back 25 times: 21 times in review, 4 times by the tester.
- Full test run: 7,920 passed before, 9,110 after, 0 failed, 5 skipped, 20 incomplete (before: 4 skipped, 20 incomplete).

[result.md](output/result.md) has every ticket and every reason a change was sent back. [test-report.txt](output/test-report.txt) is the last full test run.

![A review that sends a change back](output/03_review_no.jpg)

![The help desk page the team built](output/05_help_desk.jpg)

## What you should know

- No person has read the code yet. The changed code is not published here.
- Email, Slack and LDAP were tested with stand-ins. MySQL was not tried: the team used MariaDB and SQLite.
- The owner wrote once in the middle, to put an urgent ticket first.
- The screens are real recordings, most of them sped up. The board in the film is drawn again from its own log. The data on screen is sample data, and personal details are covered.

Snipe-IT is made by Grokability, Inc. and its contributors (AGPL-3.0). This is our own changed version. They did not take part.
