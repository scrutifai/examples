# Result

From the team's own result file. We left out its lists of known problems and of checks in the browser. Some of those problems are in the released Snipe-IT, and its makers should hear about them first.

## In numbers
- Tickets done: 39
- Closed without change: 3
- Not done: 1
- Pull requests: 93 opened, 84 merged, 9 closed (their commits came in with a later one), 0 open
- Reviews: 217 (196 approved, 21 asked for changes)
- Tests by the QA tester: 107 (103 passed, 4 failed)
- Code: 812 files changed, 31075 insertions(+), 6253 deletions(-)
- Commits: 252 without merges
- New database migrations: 18

## Tests
| | Passed | Failed | Skipped | Incomplete | Checks |
|---|---|---|---|---|---|
| Before our work (4e27ccee) | 7,920 | 0 | 4 | 20 | 24,517 |
| Hour 2 (main baaaeff55) | 8,347 | 0 | 4 | 20 | 26,039 |
| Hour 4 (main e7252007c) | 8,902 | 0 | 5 | 20 | 28,480 |
| Release (a854cd40f, with later changes in upgrade.md only) | 9,110 | 0 | 5 | 20 | 29,675 |

All full runs used SQLite. Since hour 4 a full run is two commands, because the whole suite needs more than the 1 GB that phpunit.xml allows. The two commands cover all test files, each once. The full output of the last run is in test-report.txt. The Backend lead ran the whole suite a second time on the same code, with the same result.

New test files: 86. Existing test files changed: 31, in 23 of them lines were only added. In 8 of them existing lines were changed, each because the behaviour was changed on purpose:
- ImportLicenseTest, CreateLicenseToolTest, UpdateLicenseToolTest (#4729): the product key is now in its own table, the tests look for it there.
- CheckoutTargetPanelTest, CheckoutableContractTest (#1538): consumables can now go to an asset. The old tests said they cannot.
- ImportAccessoriesTest (#4261, PR 75): an import row that is refused is now reported as an error. The old test expected "OK".
- TwoFactorResetTest (T-1): data-target is called data-bs-target in Bootstrap 5.
- LicensesImportFileBuilder, sample data (#20351): the random end date is no longer before the purchase date.

## Done
Some small repairs that we found on the way are filed under a ticket of the same author or area, because the board has no place for them: PR 50, 53, 64 (#5248), 68, 75, 76, 89, 91, 92 (#4261) and 78 (#7225).

| Ticket | What | Who | Pull requests |
|---|---|---|---|
| T-1 | Move all pages from Bootstrap 3 to Bootstrap 5 | Frontend lead | 17, 39, 41, 55, 63, 66, 67, 69, 71, 72, 73, 77, 79, 80, 82, 83, 84, 85, 86, 87, 88, 90, 93 |
| #663 | Help desk: a user reports a problem with an asset, staff answer, assign and close it | Backend developer 1 | 7, 11, 21, 25, 32 |
| #5673 | Subscriptions for licences | Backend developer 1 | 36, 47, 49, 54, 57, 60 |
| #4261 | Custom fields for everything, not only assets | Backend developer 2 | 19, 38, 43, 46, 52, 61, 68, 75, 76, 81, 89, 91, 92 |
| #1538 | Give consumables to an asset | Backend developer 2 | 9, 23 |
| #4729 | Several product keys under one licence | Database engineer | 10, 27, 33, 44, 58 |
| #20195 | Usernames and email addresses are written to the log | Backend developer 2 | 13 |
| #20352 | An asset can be checked out with a return date before the checkout date | Backend developer 2 | 2 |
| #20351 | A licence can end before it was bought | Backend developer 1 | 4 |
| #17289 | A person's page shows assets attached to their assets | Backend developer 2 | 6 |
| #20335 | API: a licence seat cannot be moved from an asset to a user | Database engineer | 1 |
| #20234 | Command line import stops when an asset changes hands | Backend developer 2 | 14, 22 |
| #20270 | A user with the right permissions cannot enter a product key | Database engineer | 5 |
| #20277 | The custom favicon is missing when a document is opened | Frontend developer 2 | 45 |
| #17354 | The create form shows the wrong currency for the chosen location | Frontend developer 2 | 3 |
| #17332 | The current location does not follow a changed default location | Backend developer 2 | 15 |
| #17294 | Old custom field values stay behind and block an import | Database engineer | 20 |
| #16563 | Unique custom fields are not checked when creating many assets at once | Backend developer 2 | 26, 31 |
| #15997 | An asset given to a person without a location keeps its default location | Backend developer 2 | 28 |
| #15617 | An asset inside an asset inside an asset keeps the old location | Database engineer | 24 |
| #11346 | The warranty end column cannot be sorted | Database engineer | 37 |
| #13825 | The self-checkout permission exists, but nothing uses it | Backend developer 1 | 65 |
| #17266 | Put status labels in your own order | Frontend developer 2 | 40 |
| #17145 | Total component cost in the custom asset report | Backend developer 2 | 30 |
| #17824 | A version field for licences | Database engineer | 42 |
| #15542 | Import CSV files that use semicolons | Backend developer 1 | 18 |
| #13594 | Low stock alerts in Slack | Backend developer 2 | 56 |
| #12343 | Accept all assigned items at once | Frontend developer 2 | 12 |
| #11757 | A report of user permissions | Frontend developer 2 | 16 |
| #11455 | Give a kit to an asset or a location, not only to a user | Backend developer 2 | 51 |
| #11015 | Audit interval per model | Database engineer | 48 |
| #10120 | Map coordinates on a location | Frontend developer 2 | 8 |
| #8607 | Names, serial numbers and other details inside agreement texts | Backend developer 2 | 34 |
| #5925 | Warranty can start at the first checkout | Database engineer | 29 |
| #5248 | Option to count a checkout as an audit | Database engineer | 50, 53, 59, 64 |
| #4546 | Totals of a location include the locations inside it | Database engineer | 62 |
| #12300 | Export all signed acceptances as PDF | Frontend developer 2 | 35 |
| #16528 | Total quantity of a consumable ever bought | Database engineer | 70 |
| #7225 | Search for several values of the same field | Backend developer 1 | 74, 78 |

## Closed without change
- #17214 Setting an audit date leaves no line in the activity log: Does not reproduce on our main 5447d3fd (the released code and PR 1, which does not touch audits). Every manual change of an audit date already gives exactly one history line with the old and new date, and a real audit gives exactly one line. The special case in AssetObserver that the ticket names is no longer there. The clip shows it in the browser (asset 1, tab History, column Changed).
- #11570 The activity report cannot be searched by who received the item: Already works in the released code (4e27ccee). The QA tester compared the search with the database: people by name and username, assets by tag and locations by name are all found. I read the code: advancedTextSearch() in app/Models/Actionlog.php searches the target, added upstream on 2026-09-29. Not counted as done by us.
- #15454 Report of assets checked out to other assets and to locations: Already exists in the released code (4e27ccee). The checkout page lists what is currently checked out to the chosen user, asset or location. The QA tester compared the rows with the database: 6, 1 and 9. The ticket does not ask for a print page. Not counted as done by us.

## Not done
#4157: the cost per seat is there, delivered with #5673 in PR 36, 54 and 60. Costs by department and by person and an "add seats" button, asked for in its comments, are not. The board marks a ticket Done only with a pull request of its own, so it stays open there. No ticket was dropped.

- #4157 Cost per seat for licences (To do)

## Rejections, with the reason
Every one was repaired and approved before the merge.

| | Pull request | Rejected by | Reason |
|---|---|---|---|
| 1 | PR 4, Refuse a licence that ends before it was bought (#20351) | QA tester, test | A test failed by chance, about 1 run in 13, because of a random purchase date. |
| 2 | PR 7, Help desk 1 of 5: tables, models, permission and setting (#663) | Database engineer, review | The history lines of removed tickets stayed in the database. |
| 3 | PR 7, Help desk 1 of 5: tables, models, permission and setting (#663) | Backend lead, review | A ticket had no name in the activity report. |
| 4 | PR 8, Exact map coordinates for locations (#10120) | Backend lead, review | Very small coordinates were printed as 5.0E-5, so the map link was wrong. |
| 5 | PR 7, Help desk 1 of 5: tables, models, permission and setting (#663) | Database engineer, review | After a rollback the ticket lines in the history broke the activity report. |
| 6 | PR 7, Help desk 1 of 5: tables, models, permission and setting (#663) | QA tester, test | Nobody could be given the help desk permission on the pages. |
| 7 | PR 13, Log user ids instead of names, emails and import rows (#20195) | Engineering manager, review | When a person was skipped, the log no longer said which row of the file it was. |
| 8 | PR 12, Accept several items with one signature (#12343) | Frontend lead, review | On a phone the Accept button covered a line of text. |
| 9 | PR 19, Custom fields for all item types, part A: tables, columns, commands (#4261) | Database engineer, review | After a rollback in which a field was renamed, its values could stay hidden for good. |
| 10 | PR 18, Import CSV files separated by semicolons (#15542) | Engineering manager, review | Prices could become 100 times too high without a warning, because of the number format. |
| 11 | PR 17, Bootstrap 5: new layout and the licence pages (T-1) | Frontend developer 1, review | The pop-up behind the plus button did not open on the new licence form, and pictures did not open. |
| 12 | PR 29, Warranty start date for assets, and a setting that fills it at the first checkout (#5925) | Backend lead, review | The warranty did not start when an asset was assigned by a sync without messages. |
| 13 | PR 29, Warranty start date for assets, and a setting that fills it at the first checkout (#5925) | Backend lead, review | A test failed now and then, because of a random end of life date. |
| 14 | PR 33, Several product keys, part B2: keys of a license and of a seat in the API (#4729) | Backend lead, review | A list as search text gave error 500, and somebody without rights could find out which seats exist. |
| 15 | PR 35, Report of signed acceptances with one ZIP of all PDFs (#12300) | Frontend lead, review | The ZIP ignored dates that were typed but not searched, and the button stayed blocked for 30 seconds. |
| 16 | PR 36, Subscriptions 1 of 5: billing cycle, price per seat, renewal date (#5673) | Backend lead, review | A list as price gave error 500, and a licence loaded with few columns lost its renewal date. |
| 17 | PR 26, Own value for unique custom fields when several assets are created (#16563) | Backend lead, review | A unique field with radio buttons gave error 500. The Backend lead took back an approval for this. |
| 18 | PR 38, Custom fields for accessories, consumables, components and licences (part B) (#4261) | Backend lead, review | A form with the wrong fieldset emptied all custom fields of the item. |
| 19 | PR 41, Bootstrap 5: the users pages (T-1) | Frontend lead, review | On a phone the page numbers were cut off, and at tablet width the field labels were not right. |
| 20 | PR 44, Several product keys, part C: the pages (#4729) | Backend lead, review | A licence with several keys could no longer be saved on its form. |
| 21 | PR 43, Custom fields for users and locations (part C) (#4261) | Database engineer, review | An existing test failed: the message for people as owners of default values had changed. |
| 22 | PR 34, Fill in names, serial numbers and other details in agreement texts (#8607) | QA tester, test | The signed PDF lost a backslash, so it could show a wrong serial number. |
| 23 | PR 47, Subscriptions 2 of 5: price history and yearly cost (#5673) | Backend lead, review | A wrong day such as "x" was saved as today. |
| 24 | PR 54, Subscriptions 4 of 5: licence form, price history tab and list columns (#5673) | Backend lead, review | A licence with a purchase date in the future could not be saved on its form. |
| 25 | PR 67, Bootstrap 5: locations, categories, kits, groups and the small lists (G2) (T-1) | QA tester, test | The list inside a pop-up opened behind the pop-up. |
