# The kit

Everything is ready made. Nothing needs to be downloaded or installed.

## Start (about a minute, also after a break)

    bash /home/agent/team/input/kit/start.sh L1-W2      # your own label
    . ~/work/env.sh                                     # in every new shell

Then open both in the browser on your desktop: the app at http://localhost:8000 and the board at http://localhost:4000. Use `localhost`, not 127.0.0.1, or the sign-in fails. The sample administrator is the first user made in `database/seeders/UserSeeder.php`. Its password is in `database/factories/UserFactory.php`. This is sample data on your own computer only.

| Where | What |
|---|---|
| `~/work/app` | your copy of the code, a git clone. `origin` is the team's shared repository, the main branch is `main` |
| `db` | opens your own MariaDB database, `db -e "select ..." snipe` runs one query |
| `php artisan test --filter Name` | runs some tests, on a separate SQLite database in memory |
| `php artisan test --parallel --processes=2` | runs all tests, about 9 minutes, tester only |
| `npm run dev` | builds the page files after a change |
| `php artisan migrate` | after you update your branch, when there are new database changes |
| `vendor/bin/pint --dirty` | formats the code, before every pull request |

- Never use `php artisan serve`: it loses the settings. `start.sh` starts the app the right way.
- Files that `npm run dev` builds in `public/` are in git and clash easily. Do not put them in your pull request. The Lead builds and commits them once per page group and for the release.
- Agent computers cannot look up internet addresses themselves. `dns.php` in the kit answers for the tests that need it. Leave it in place, or 18 tests fail for no good reason.
- Email is written to `storage/logs`, nothing is sent.
- For the upgrade, these are in `node_modules` next to the old versions: `bootstrap5` (5.3.9), `admin-lte4` (4.10.5), `@popperjs/core` 2, `select2-bootstrap-5-theme`. When you add them to `package.json`, keep the names (`"bootstrap5": "npm:bootstrap@5.3.9"`). `npm ci` and `npm install` do not work without `--legacy-peer-deps`, and you do not need them.

## The board and pull requests

| Command | What it does |
|---|---|
| `desk list` , `desk list --mine`, `desk list --reserve` | tickets by column |
| `desk show 1538` | one ticket. The full text is in `/home/agent/team/input/tickets/1538.md` |
| `desk take 1538` | makes it yours, in Doing |
| `desk note 1538 "text"` | a remark, a decision, the answer to a question |
| `desk clip 1538 before 20` | records your screen for 20 seconds. The same with `after` |
| `desk clip 1538 before --text out.txt` | for work with nothing to see: a text file as proof |
| `desk pr open 1538 --title "…" --file pr.md` | sends your branch and opens a pull request |
| `desk pr push "what changed"` | sends the new version of your branch |
| `desk pr list`, `desk pr show 7`, `desk pr diff 7` | what is open and what it waits for |
| `desk pr review 7 approve "…"` or `changes "…"` | the review. Never your own |
| `desk pr test 7 pass "…"` or `fail "…"` | QA tester only |
| `desk pr merge 7` | Lead only. Refuses when something is missing or clashes |
| `desk done 1538` | when all its pull requests are merged and both clips exist |
| `desk close 1538 "why"` | closed without change, with the proof |
| `desk back 1538 "why"` | back to To do |
| `desk assign 1538 L1-W3` | Lead only, also brings a ticket in from the reserve |
| `desk numbers` | the hourly numbers |
| `desk export` | writes `team/final/board.html` |

A long text can always come from a file: `--file text.md`.

Work on one branch per change:

    cd ~/work/app && git fetch && git switch -c 1538-consumables origin/main
    ... change, test, commit ...
    desk pr open 1538 --title "Give consumables to an asset" --file /tmp/pr.md

To try somebody's branch: `git fetch && git switch --detach origin/<branch>`, then `php artisan migrate` and `npm run dev` if needed. After `git merge origin/main`, run `desk pr push`. An approval stays valid while your own change stays the same. A pull request that changes the database also needs the database engineer.
