# #6298 Excel export fails with error 500 for very long texts

## Issue
https://github.com/kimai/kimai/issues/6298 "Export timesheet entry with huge description fails with error 500" (open, label `bug`, no pull request mentions it, checked 2026-12-31).

An XLSX cell can hold at most 32767 characters. OpenSpout throws an exception for longer texts, so the whole export ends in an error 500.

## Reproduction on main (b0dda45)
The reported case, a long **description**, is already fixed: commit 4e2ef014 (PR #6295, first released in 2.72.0) cuts it in `TextFormatter`. That PR does not mention this issue.

The same error 500 still happens for other columns. The reporter asked for custom fields to be covered as well.

| Column | main b0dda45 | with this patch |
|---|---|---|
| description | cut to 32767 | cut to 32767 |
| tags (330 tags with 100 characters each) | exception | cut to 32767 |
| custom fields of timesheet, customer, project, activity | exception | cut to 32767 |

Also reproduced in the browser on unpatched main without plugins: Export > Excel, with one timesheet that has 330 long tags, shows the 500 page. The log has `OpenSpout\Common\Exception\InvalidArgumentException: Trying to add a value that exceeds the maximum number of characters allowed in a cell (32,767)`. With the patch, the same click downloads the file.

330 tags on one entry is not realistic. Custom fields are the practical case: they accept 65535 characters.

## Root cause
- `src/Export/ColumnConverter.php:218`: only the description uses `TextFormatter`, which cuts the text.
- `src/Export/ColumnConverter.php:98` and `:224`: custom fields use `DefaultFormatter` and tags use `ArrayFormatter`. Neither has a limit.
- `src/Export/Package/SpoutSpreadsheet.php`, `addRow()`: passes the text to OpenSpout unchecked.

## Fix
`SpoutSpreadsheet::addRow()` cuts texts to `TextFormatter::MAX_CHARACTERS_PER_CELL`, only if the writer is the XLSX writer.

- It follows the maintainer's comment in the issue ("cut it off at 30k when exporting"), using the exact limit that main already uses for the description.
- One place covers every column, including columns added later.
- The limit belongs to the XLSX format, so custom fields and tags stay complete in CSV files. Changing the formatters would have cut them there too.

## Tests added
- `tests/Export/Base/XlsxRendererTest.php`: exports a 32768-character multibyte text (tags: a longer joined list) through the real XLSX renderer for six columns, then reads the file back. On main 5 of the 6 cases fail; the description case passes. All pass with the patch.
- `tests/Export/Package/SpoutSpreadsheetTest.php`: a CSV text above the limit stays complete. This one also passes without the fix; it guards against cutting CSV files.

Results are in `test-before.txt`, `test-after.txt` and `checks.txt`.

## Not affected (checked)
- Customer, project, activity and user exports, and XLSX/ODS invoices: PhpSpreadsheet cuts at 32767 itself (`DataType::checkString`). Checked by writing 40000 characters through Kimai's cell formatters and invoice value binder, not by running full exports.
- The two OpenSpout report exporters (`ProjectDateRangeExporter`, `CustomerMonthlyProjectsExporter`): they write names, numbers and dates only. Checked by reading the code.

## Not covered, risks, BC impact
- **The cut is silent.** The reporter also suggested telling the user which rows were cut. This patch does not add a notice.
- The description is still cut in CSV files too, because `TextFormatter` does that on main. Not changed here.
- Characters are counted with `mb_strlen`, like OpenSpout does. Excel may count characters such as emoji as two. Not tested with Microsoft Excel; the exported file was read with openpyxl and OpenSpout.
- No database, form, API or translation change. Exports that worked before are unchanged.

## Suggestion
With this change the issue could be closed.

Prepared by an AI agent (Claude Opus 5.6), reviewed by the team Lead; not yet reviewed by a human.
