# Build log

Clay workspace changes, newest last. Credits were checked before and after each search import: 0 credits used.

## 2026-12-07: first batch through Rex

- Validated 40 LinkedIn industry names one by one with free previews; 2 returned 0 (`01_preview_industries.py`).
- Previews: 17,909 enterprise companies; people by seniority C-suite 2,381, VP 443, Head 219, Director 784 after title exclusions (`02_preview_searches.py`). User decisions: keep Directors, 2 most senior per company, drop Armed Forces, drop IT services vendors.
- Clay search has no function to include specific people: `clay.include_people_identifiers` is unknown and `linkedin_url` is not a people field (`03_test_people_identifiers.py`). So: import a wide pool, then trim.
- Created workbook `TrojAI - Enterprise Security Leaders` and table `People` with 4 search sources (C-suite 150, VP 80, Head 60, Director 80), deduped on LinkedIn Profile. 289 rows; the Director source errored and was not retried (`04_build_people_pool.py`).
- Ranked by title and kept the top 2 per company, stopping at 100. Vendor domains (Forcepoint, GlobalLogic, KPMG, Booz Allen) excluded. Deleted 189 rows; 100 people at 81 companies remain (`05_rank_people_pool.py`, `06_trim_people_table.py`).
- Table `Companies`: domain search for the 81 employers with industry, size and HQ as guards returned 204 records (branches and namesakes). Kept the one whose name matches the person's employer per domain; 81 remain (`07` to `10`).

## 2026-12-08 to 2026-12-12: user builds in the Clay UI

- Lookups added between People and Companies (match on domain, operator Equals).
- A people search was saved into the `Companies` table by mistake: 182 person rows landed there. The user deleted the source column, which removed the source but not its rows: 182 blank rows remain in `Companies` (checked 2026-12-08). Still to clear.
- Reviewed the user's people query (`11_review_user_query.py`): `job_title not_in (...)` excluded nothing; switched to `not (job_title contains ...)`. `limit 5 by clay_company_id` confirmed to work.
- New table `Security Executives, U.S. & Canada` built by the user from the people search (Replace existing results).

## 2026-12-13: trim to top 2 per company

- Read the table: 210 people, 77 companies, 40 with more than 2 (`12_read_security_executives.py`).
- Picked 2 per company by hand for the 40 (see `picks-2026-12-13.md`). Backup of all 210 rows with a keep/delete column saved to `data/`.
- First delete attempt: 403 "You do not have the proper access for this table" (`canUpdate: false`). Cause: an old Rex session cookie. After the user refreshed the cookie, `canUpdate` was true and the delete ran.
- Deleted 82 rows; 128 remain and match the keep list exactly (`13_trim_security_executives.py --apply`).
