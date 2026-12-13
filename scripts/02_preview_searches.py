import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, collections, json
from clay_client import ClayClient, parse_dsl_preview_row
c = ClayClient()
IND = ["Financial Services","Banking","Investment Banking","Investment Management","Capital Markets",
       "Insurance","Insurance Agencies and Brokerages",
       "Software Development","IT Services and IT Consulting","Technology, Information and Internet","Telecommunications","Data Infrastructure and Analytics","Computer Hardware Manufacturing",
       "Manufacturing","Industrial Machinery Manufacturing","Motor Vehicle Manufacturing","Semiconductor Manufacturing","Computers and Electronics Manufacturing","Aviation and Aerospace Component Manufacturing","Defense and Space Manufacturing","Medical Equipment Manufacturing","Chemical Manufacturing","Pharmaceutical Manufacturing","Food and Beverage Manufacturing","Appliances, Electrical, and Electronics Manufacturing",
       "Government Administration","Armed Forces","Public Safety","Law Enforcement","Executive Offices","Legislative Offices","Administration of Justice","International Affairs","Public Policy Offices"]
INDS = "(" + ", ".join(f'"{i}"' for i in IND) + ")"
SIZES = '("1,001-5,000", "5,001-10,000", "10,001+")'
GEO = 'locations.count(country_name in ("United States", "Canada") and is_headquarters = true) >= 1'
COMPANY_Q = f'select from companies where industry in {INDS} and {GEO} and company_size in {SIZES}'
TITLES = '("Chief Information Security Officer", "Chief Security Officer", "Head of Information Security", "Head of Cybersecurity", "VP of Information Security", "VP of Cybersecurity", "Director of Information Security", "Director of Cybersecurity", "Head of Security Architecture", "Head of Application Security", "Head of AI Security", "Head of Security Operations")'
EXCL = ' and not (job_title contains "Assistant" or job_title contains "Sales" or job_title contains "Account" or job_title contains "Recruit" or job_title contains "Physical" or job_title contains "Field" or job_title contains "Investment Banking" or job_title contains "Practice" or job_title contains "Consulting" or job_title contains "Advisory" or job_title contains "Policy")'
def people_q(sen):
    return (f'select from people where location_country in ("United States", "Canada") and experiences.count(is_current = true '
            f'and job_title is_similar_to {TITLES}{EXCL} and seniority in {sen} '
            f'and company.industry in {INDS} and company.{GEO} and company.company_size in {SIZES}) >= 1')
r = {"totalCount": "skipped", "rows": []}
print("COMPANIES total:", r.get("totalCount"))
for row in (r.get("rows") or [])[:15]:
    print("   ", row.get("name"), "|", row.get("size"), "|", row.get("industry"), "|", row.get("location"))
for label, sen in {"C-suite": '("C-suite")', "VP": '("VP")', "Head": '("Head")', "Director": '("Director")', "ALL": '("C-suite", "VP", "Head", "Director")'}.items():
    try:
        r = c.search_dsl_preview(people_q(sen))
        rows = [parse_dsl_preview_row(x) for x in (r.get("rows") or [])]
        print(f"PEOPLE {label}: total {r.get('totalCount')} | sample {len(rows)}")
        if label != "ALL":
            for p in rows[:8]:
                m = (p.get("matched_experiences") or [{}])[0]
                print("    ", m.get("title"), "|", m.get("company"))
        else:
            co = collections.Counter((p.get("matched_experiences") or [{}])[0].get("company") for p in rows)
            print("   firms in sample:", len(co), co.most_common(10))
    except Exception as e:
        print("PEOPLE", label, "ERROR", str(e)[:400])
open(DATA + "queries.json","w").write(json.dumps({"company": COMPANY_Q, "people": people_q('("C-suite", "VP", "Head", "Director")')}, indent=1))
