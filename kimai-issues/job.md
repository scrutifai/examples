Work through 5 real open issues of the open-source project Kimai (https://github.com/kimai/kimai) and deliver the fixes with proof. This is a demonstration for the Kimai team, so quality and honesty matter more than speed.

Rules:
- Work only on your own clone. Do NOT push to GitHub, open pull requests, comment on issues or contact anyone. Nothing leaves the computers except the files in /home/agent/output.
- Report honestly: if an issue can't be reproduced or fixed, say so.

Steps:
1. Lead: clone the repo into /home/agent/team/kimai, get the dev setup running (their README / docker compose), and run the existing test suite once to get a baseline.
2. Lead: pick 5 open issues that are labelled as bugs (or clearly are bugs), are small to medium, have no linked open pull request, and can be checked in a browser or by a test. Prefer recent ones. Write the list with links and one line each to /home/agent/team/PLAN.md.
3. Propose 3 workers: two Software engineers (each fixes issues on its own branch, with its own database and browser, adds or updates a test, and records a short screen clip showing the bug before and fixed after), and one Reviewer/QA tester (reviews every diff, reruns the tests, click-tests each fix in the browser and notes anything wrong).
4. Combine into /home/agent/output:
   - REPORT.md: for each issue: link, what was wrong, what changed, test result, review verdict, and the clip file name. Then the total time, the full test-suite result after all fixes, and anything left open.
   - patches/<issue-number>.patch for each fix (git format-patch against the default branch).
   - clips/ with the before/after recordings.
Keep the plan and progress in #team so the owner can follow along.
