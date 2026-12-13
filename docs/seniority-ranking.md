# Seniority ranking and the top 2 per company

Clay search cannot pick the most senior people per company. `limit N by clay_company_id` caps the count but takes whoever comes first. So the list is pulled wide (up to 5 per company) and then ranked and trimmed.

## 1. Score each title

Lowercase the title and test the rules from top to bottom. The first rule that matches sets the score. Lower is more senior.

| Order | Title contains | Score | Why it sits here |
|---|---|---|---|
| 1 | "strategy officer", "consultant", "critical systems", "organization" | 9, reject | Look senior but are not security buyers. Checked first so no later rule can rescue them |
| 2 | "deputy" | 3 | Before the CISO rule, because "Deputy CISO" contains "CISO" |
| 3 | "chief information security officer", "chief security officer", "security officer", whole word "ciso" or "cso", unless it also has "field", "associate" or "staff to" | 1 | The main buyer. The exceptions remove Field CISOs (vendor-facing) and support staff |
| 4 | whole word "evp", "svp", "executive vice president", "senior vice president" | 2 | Before plain VP |
| 5 | whole word "vp", "vice president" | 3 | |
| 6 | whole word "head" | 4 | Before "director", so "Managing Director - Global Head of ..." scores 4 |
| 7 | "director" | 5 | |
| 8 | anything else | 9, reject | No senior word in the title |

Problems seen in real titles:

- A certification in the title ("... C|CISO") made a consultant look like a CISO. The "consultant" reject rule handles it.
- "CSO" also stands for Chief Sales Officer, Chief Strategy Officer, Critical Systems Operations, and appeared in an HR director's title. Add "sales", "human resources" and "critical systems" to the reject rule. The `Seniority Score` column in the Clay table did not have these and scored all of them as top level.
- "VP" is a mid-level title at large banks. To be stricter, send titles containing "engineer" or "analyst" to 9.

## 2. Clay formula (paste into a Formula column, replace `{{Job Title}}` with the column chip)

```javascript
/strategy officer|consultant|critical systems|organization|sales|human resources/i.test({{Job Title}} || "") ? 9
: /deputy/i.test({{Job Title}} || "") ? 3
: (/chief (information )?security officer|\bciso\b|\bcso\b|chief security|security officer/i.test({{Job Title}} || "")
   && !/field|associate|staff to/i.test({{Job Title}} || "")) ? 1
: /\b(evp|svp|executive vice president|senior vice president)\b/i.test({{Job Title}} || "") ? 2
: /\bvp\b|vice president/i.test({{Job Title}} || "") ? 3
: /\bhead\b/i.test({{Job Title}} || "") ? 4
: /director/i.test({{Job Title}} || "") ? 5
: 9
```

Spot-check: "Chief Information Security Officer" = 1, "SVP, CISO" = 1, "Deputy CISO" = 3, "Head of Cybersecurity" = 4, "Field CISO" = 9, "Chief Sales Officer (CSO)" = 9.

## 3. Keep the top 2 per company

1. Delete every score 9.
2. Group by **company domain**, not company name (the same firm appears as "JPMorganChase" and "JPMorgan Chase & Co.").
3. Within each company, sort by score and keep the first 2.
4. Ties (for example 3 people all scored 1): read the titles and keep the best 2 fits, using these rules in order:
   - company-wide roles over divisional or regional ones (Global CISO over "CISO, Cloud");
   - a clear security leader over an ambiguous title (a bare "CSO" next to a named Global CISO);
   - for the second slot: Deputy CISO first, then heads of security architecture, application security or product security, because they tend to own AI and model security;
   - drop mid-level titles that carry VP ("VP, Information Security Engineer", "Assistant Vice President").
5. Check that no company has more than 2 and no score 9 is left.

Doing it inside Clay without a script: a "Lookup multiple rows" column on Companies (People, Company Domain = Domain) gathers each company's ranks; a formula takes the 2nd best rank as a cut-off; a "Lookup single row" on People brings the cut-off back; `Keep?` = `rank < 9 && rank <= cutoff`. Ties still need a person to read the titles.
