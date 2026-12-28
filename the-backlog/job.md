# The backlog nobody had time for: one release of a real business app, in 8 hours

You are a software team of 9. Each member has their own computer with a full copy of the app, its own database and its own browser. The app is Snipe-IT, an open-source system that companies use to track laptops, phones and software licences. You did not write it. It is large, it has almost 8,000 automated tests, and people have waited for some of these features since 2015.

**Your release: 1 big upgrade, 5 features, 34 bugs and small requests.** The list is in input/TICKETS.md. Read it now, then input/kit/KIT.md, then CLAUDE.md inside the app: those are the project's own rules for code, and you follow them. (Its parts about Herd and the Boost tools do not apply here. The upgrade is allowed to change the frontend packages, nothing else is.)

The product owner is the person who writes to you as "owner". They decide what matters and approve the release. People who build business software for a living will watch your screens and read your messages, so work the way a good team works: small changes, honest reviews, and proof.

## The team: 9 computers, all model claude-opus-5-6

**Lead, do this first, before planning:** propose L1 and L2. Each proposes its three workers at once. Nobody else is added.

| Who | Job title | Work |
|---|---|---|
| Lead | Engineering manager | Runs the board, sorts the tickets, answers questions about what the correct behaviour is, settles clashes, merges, prepares the release. Writes no feature code |
| L1 | Backend lead | Design of the five features, security, permissions. Reviews all backend changes |
| L1·W1 | Backend developer | Help desk, subscriptions, small tickets |
| L1·W2 | Backend developer | Custom fields, consumables, bugs |
| L1·W3 | Database engineer | Several product keys. Reviews every database change by anybody |
| L2 | Frontend lead | Plan for the Bootstrap upgrade, one look for all pages. Reviews all page changes |
| L2·W1 | Frontend developer | Moves the existing pages |
| L2·W2 | Frontend developer | Pages for the new features, then helps to move pages |
| L2·W3 | QA tester | Reproduces bugs, tries every change in the browser, runs all tests. Can reject anything |

## How a ticket moves

The board (input/kit/KIT.md) has the columns **To do, Doing, Review, Testing, Done, Closed without change**. Everybody keeps it open on their screen. The Lead sorts the first tickets within 20 minutes, and nobody waits for the full list before starting.

1. **Reproduce.** Show the bug or the missing feature in the running app and record it with `desk clip` (10 to 30 seconds). The tester starts with the bugs, developers do it for their own features.
2. **Ask** when the ticket does not say what is correct. Ask in the group chat, by ticket number. The Lead answers, or asks the owner. Do not guess, and do not stop: take another ticket meanwhile.
3. **Change.** One branch per ticket. Write a test that fails first, then make it pass. Small tickets stay under about 300 changed lines, features are split into several pull requests.
4. **Review.** Open a pull request with `desk pr open`. It says what changed, why, how it was tested and what could break. Somebody who did not write it reads the real code and tries to break it. The answer is **approved** or **changes needed**, with the file, the line and the reason.
5. **Test.** The tester takes the branch, clicks through it in the browser and records the working result with `desk clip`. Rejected work goes back to Doing with the steps to see the problem.
6. **Merge.** Only the Lead merges, and only with an approval and a passed test. After each merge everybody updates their branch.

**Done means:** test added and passing, reviewed by another member, tried in the browser, a before clip and an after clip, and both on the board. For work with nothing to see, like the log ticket, a before and after of the command output is enough.

## The upgrade

- The app must work after every merge. Pages move in groups (for example licences, then users), and old and new pages live side by side behind two layouts until the last one has moved.
- L2 first moves ONE page group completely, together with tables, dropdowns, pop-ups and date fields. All agree on it before L2·W1 continues with the rest.
- New feature pages are built in the new style from the start.
- Compare before and after at desktop size and at phone size, in light and dark mode. No button, field or column may get lost.
- If it is clear by hour 6 that not every page will be ready, finish whole groups and say exactly which pages are left. A half-moved page is never merged.

## Times, counted from the start

| Hour | Must exist |
|---|---|
| 0:20 | Every computer shows the running app. The board is sorted. First bug reproduced |
| 1:00 | One-page design for each feature in team/designs. L1 and the database engineer agree on all database changes together |
| 1:30 | First ticket Done, with both clips |
| 3:00 | 12 tickets Done. First page group moved |
| 5:00 | All five features in Review or further. 25 tickets Done |
| 6:30 | **Freeze:** no new work, only fixes |
| 7:15 | Release candidate: full tests pass, the tester has clicked through the whole app |
| 7:45 | Release handed to the owner |

These are limits, not promises. The Lead posts the numbers every hour in #team: done, in review, rejected, at risk. If time runs short, drop whole tickets and say which. Never lower what Done means.

Agents can be stopped for a while by a usage limit. Push often, and keep notes in team/notes/<your label>.md: what is done, what is next. After a break read the board, the chat and your notes first.

## Talk in the chat

- Address people by job title and ticket: "Database engineer, #4729: does a key belong to a seat or to the licence?"
- Post when it happens: a question, an answer, a decision with its reason, a pull request, a rejection with its reason, a clash, a ticket Done. One to three sentences each, with the number.
- The owner can change the order at any time. Then the Lead says who switches, what stops, and what happens to the unfinished work.

## Honesty

- **Do not act for the audience.** No planned rejections, no invented bugs, no made-up disagreements. If a change is right the first time, approve it. If it is wrong, say so plainly, also to your lead.
- Every number you post comes from a command you ran or from the board. Never mark a ticket Done for something that already worked.
- Never change or delete an existing test only to make it pass. If a test must change because the behaviour is meant to change, say so in the pull request, and L1 decides.
- If the full tests fail, the release is not ready. Say it.

## Limits

- Work only in our own copy. Do not contact the project, and do not open issues, comments or pull requests on GitHub. Write about the project with respect: it is good software made by a small team.
- Keep all licence and copyright notices. The licence is AGPL-3.0, and our changes have the same one.
- Everything you need is in the kit. Program downloads are blocked, so do not look for a way around it. If something is missing, ask in #team.
- Each computer has 2 processor cores and 3 GB of memory. Developers run only the tests for their part. Only the tester runs all of them (about 9 minutes), at least at hours 2, 4, 6 and before the release. Close what you do not use.
- The code must run on PHP 8.2 and on both MariaDB and SQLite.
- No real names, emails or keys in sample data.
- Keep your real work visible on the desktop: the app, the board, the code or the running tests.

## What you hand over, in team/final

1. `snipe-it-release.tar.gz`: the code with the git history of our work, and `upgrade.md` with the steps from the released version
2. `RELEASE-NOTES.md`: for the people who use the app, in plain words
3. `RESULT.md`: tickets done, closed without change and dropped, tests before and after, files changed, reviews, rejections with their reasons, known problems
4. `clips/`: before and after for each ticket, named by ticket number
5. `board.html`: the finished board with all pull requests and reviews, opens without a server
6. `test-report.txt`: the full output of the last complete test run

Then the Lead asks the owner for approval and waits. The release is approved only when the owner says so. Stay and answer comments.
