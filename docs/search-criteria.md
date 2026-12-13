# Search criteria

Brief (2026-12-07): enterprise companies based in the US and Canada, in financial services, insurance, technology, manufacturing and public sector. People: security leaders who are senior decision makers; no junior or mid-level roles.

All counts are from Clay's free search preview on the date shown. Clay's `totalCount` is approximate for small result sets.

## Companies

| Filter | Value |
|---|---|
| Size | `1,001-5,000`, `5,001-10,000`, `10,001+` (Clay's LinkedIn size buckets; "enterprise" = 1,001+ employees) |
| HQ | United States or Canada, headquarters only: `locations.count(country_name in ("United States", "Canada") and is_headquarters = true) >= 1` |
| Industry | The 32 LinkedIn industries below |

| Sector | LinkedIn industries |
|---|---|
| Financial services | Financial Services, Banking, Investment Banking, Investment Management, Capital Markets |
| Insurance | Insurance, Insurance Agencies and Brokerages |
| Technology | Software Development, Technology, Information and Internet, Telecommunications, Data Infrastructure and Analytics, Computer Hardware Manufacturing |
| Manufacturing | Manufacturing, Industrial Machinery Manufacturing, Motor Vehicle Manufacturing, Semiconductor Manufacturing, Computers and Electronics Manufacturing, Aviation and Aerospace Component Manufacturing, Defense and Space Manufacturing, Medical Equipment Manufacturing, Chemical Manufacturing, Pharmaceutical Manufacturing, Food and Beverage Manufacturing, Appliances, Electrical, and Electronics Manufacturing |
| Public sector | Government Administration, Public Safety, Law Enforcement, Executive Offices, Legislative Offices, Administration of Justice, International Affairs, Public Policy Offices |

Left out, by decision:

- **Computer and Network Security**: security vendors, so competitors rather than buyers.
- **IT Services and IT Consulting**: vendors (dropped by the user 2026-12-07).
- **Armed Forces**: pulls in military units (dropped by the user 2026-12-07).
- **Credit Intermediation** and **Insurance Carriers** returned 0 companies at this size and location, so they add nothing.

Result: 17,909 companies before the two drops, 15,558 after (2026-12-07).

## People

```text
select from people
where location_country in ("United States", "Canada")
  and experiences.count(is_current = true
    and job_title is_similar_to ("Chief Information Security Officer", "CISO", "Chief Security Officer",
        "VP Information Security", "VP Cybersecurity", "Head of Information Security",
        "Head of Cybersecurity", "Director of Information Security")
    and seniority in ("C-suite", "VP", "Head", "Director")
    and not (job_title contains "Field" or job_title contains "Consultant" or job_title contains "Assistant"
             or job_title contains "Sales" or job_title contains "Account" or job_title contains "Analyst"
             or job_title contains "Engineer")) >= 1
  and clay.filter_to_companies(@table("<companies table:view:domain field>"))
limit 5 by clay_company_id
```

What each part does:

- `experiences.count(is_current = true and ...) >= 1`: at least one **current** job must meet **all** the conditions inside. In the Clay UI this is "≥ 1 current experience is **all** of". With "any", a person passes on seniority alone (for example a VP of Marketing).
- `seniority in (...)`: Clay's own seniority field. Manager, Senior, Mid-level and Entry are excluded.
- `not (job_title contains ...)`: `contains` matches whole words. `contains "Engineer"` drops "VP, Information Security Engineer" but keeps "CISO and VP of Security Engineering".
- **Do not use `job_title not_in (...)` for exclusions.** It only drops titles that are exactly the listed word, so it removes nothing. Checked 2026-12-12: with `not_in`, "Field CISO", "Chief Sales Officer (CSO)" and "Assistant Vice President" all came through.
- `limit 5 by clay_company_id`: at most 5 people per company. It takes the first 5 found, not the 5 most senior, so the ranking step still applies.
- `clay.filter_to_companies(@table(...))`: only people at the companies in a Clay table. Saving a search that uses it adds an "Update People Search" action column to that companies table. Do not run that column.

Counts (2026-12-07, before `limit by`, all enterprise companies): C-suite 2,152; VP 438; Head 202; Director 691.

## Titles to consider adding

Not in the list yet, relevant because TrojAI sells AI security:

- "Director of Cybersecurity" (the list has Head and VP of Cybersecurity, but not Director)
- "Head of AI Security", "Head of Application Security", "Head of Product Security"
- "Business Information Security Officer" (BISO)
- A second persona, only if it fits how TrojAI sells: "Chief AI Officer", "Head of AI Governance". The 2026-12-13 list had Chief AI Officers at three companies; they were not picked because the brief is security leaders.
