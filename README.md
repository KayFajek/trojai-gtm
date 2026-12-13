# TrojAI GTM: enterprise security leaders in Clay

Outbound list building for TrojAI (AI security). The target: senior security decision makers at enterprise companies in the US and Canada, built in Clay and trimmed to the 2 best-fit people per company.

## Where things stand (2026-12-13)

| Clay object | Rows | State |
|---|---|---|
| Workbook `TrojAI - Enterprise Security Leaders` (`wb_0tpouwrStu5oKkPueYs`) | | Auto-run off |
| Table `Security Executives, U.S. & Canada` (`t_0tpq9djmvQ95usv8SAZ`) | 128 people, 77 companies, max 2 per company | Current working list. Trimmed 2026-12-13 |
| Table `People` (`t_0tpouwrbV7PAhSX55ug`) | 100 people, 81 companies | First batch, built 2026-12-07 through Rex |
| Table `Companies` (`t_0tpov27aaZujWfxYgGr`) | 81 companies (plus 182 blank rows to clear, see build log) | Employers of the first batch |

Not done yet: pushing the list into Clay Audiences, email finding (a waterfall is set up on `People` but not run), and copy.

## Folders

| Folder | What is in it |
|---|---|
| `docs/search-criteria.md` | The company and people filters, the industries, the title list and exclusions, and the counts they returned |
| `docs/seniority-ranking.md` | How job titles are ranked and how the top 2 per company are picked, including a Clay formula you can paste |
| `docs/picks-2026-12-13.md` | Which 2 roles were kept at each of the 40 companies that had more than 2 people, and why. Titles only, no names |
| `docs/build-log.md` | What was built in Clay, in order, and what broke |
| `scripts/` | The Python scripts that ran the searches and trims through Rex, numbered in the order they ran |
| `data/` | People data (names, titles, LinkedIn URLs) and table snapshots. **Git-ignored: stays on this laptop, never pushed** |

## Running the scripts

The scripts use Rex, an unofficial Clay SDK that runs on your logged-in Clay browser session. Rex lives in the separate `duplo-gtm-os` repo (`tools/rex`); this project only calls it.

- By default the scripts look for Rex at `../duplo-gtm-os/tools/rex` (next to this folder). Set `REX_DIR` to point somewhere else.
- Rex needs a valid Clay session cookie in its own `clay-session.json`. Refresh it with `python3 refresh_session.py` inside the Rex folder. Never put the cookie in this repo.
- Search previews are free. Search imports cost 0 Clay credits (balance checked before and after). Deleting rows cannot be undone, so the trim scripts print a plan first and only delete with `--apply`.
- Row and table ids in the scripts are from the live Clay tables on the dates in the build log. Re-read a table before reusing any script on it.
