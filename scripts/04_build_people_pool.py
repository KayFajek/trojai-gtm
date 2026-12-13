import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json, time
from clay_client import ClayClient
c = ClayClient()
OUT = DATA + "state.json"
IND = ["Financial Services","Banking","Investment Banking","Investment Management","Capital Markets",
       "Insurance","Insurance Agencies and Brokerages",
       "Software Development","Technology, Information and Internet","Telecommunications","Data Infrastructure and Analytics","Computer Hardware Manufacturing",
       "Manufacturing","Industrial Machinery Manufacturing","Motor Vehicle Manufacturing","Semiconductor Manufacturing","Computers and Electronics Manufacturing","Aviation and Aerospace Component Manufacturing","Defense and Space Manufacturing","Medical Equipment Manufacturing","Chemical Manufacturing","Pharmaceutical Manufacturing","Food and Beverage Manufacturing","Appliances, Electrical, and Electronics Manufacturing",
       "Government Administration","Public Safety","Law Enforcement","Executive Offices","Legislative Offices","Administration of Justice","International Affairs","Public Policy Offices"]
INDS = "(" + ", ".join(f'"{i}"' for i in IND) + ")"
SIZES = '("1,001-5,000", "5,001-10,000", "10,001+")'
GEO = 'locations.count(country_name in ("United States", "Canada") and is_headquarters = true) >= 1'
TITLES = '("Chief Information Security Officer", "Chief Security Officer", "Head of Information Security", "Head of Cybersecurity", "VP of Information Security", "VP of Cybersecurity", "Director of Information Security", "Director of Cybersecurity", "Head of Security Architecture", "Head of Application Security", "Head of AI Security", "Head of Security Operations")'
EXCL = (' and not (job_title contains "Assistant" or job_title contains "Sales" or job_title contains "Account" or job_title contains "Recruit" or job_title contains "Physical" '
        'or job_title contains "Field" or job_title contains "Investment Banking" or job_title contains "Practice" or job_title contains "Consulting" or job_title contains "Advisory" or job_title contains "Policy")')
def pq(sen, n):
    return (f'select from people where location_country in ("United States", "Canada") and experiences.count(is_current = true '
            f'and job_title is_similar_to {TITLES}{EXCL} and seniority in ("{sen}") '
            f'and company.industry in {INDS} and company.{GEO} and company.company_size in {SIZES}) >= 1 limit {n}')
# preview counts with IT services + Armed Forces removed
counts = {s: c.search_dsl_preview(pq(s, 1).rsplit(" limit", 1)[0]).get("totalCount") for s in ["C-suite","VP","Head","Director"]}
comp_q = f'select from companies where industry in {INDS} and {GEO} and company_size in {SIZES}'
counts["companies"] = c.search_dsl_preview(comp_q).get("totalCount")
print("counts after drops:", counts)
bal0 = c.credit_balance(); print("credits before:", bal0)
wb = c.create_workbook("TrojAI - Enterprise Security Leaders")
wb_id = wb["id"]; print("workbook", wb_id)
res = c.send_search_dsl_to_table(pq("C-suite", 150), "People", wb_id, extra_columns=["company_domain", "company_linkedin"])
t, v = res["tableId"], res["viewId"]; print("people table", t, v)
tbl = c.get_table(t); tbl = tbl.get("table", tbl)
li = next(f["id"] for f in tbl["fields"] if f["name"] == "LinkedIn Profile")
c.set_table_dedupe(t, li)
state = {"workbook": wb_id, "people_table": t, "people_view": v, "linkedin_field": li, "sources": [res["sourceId"]], "queries": {"C-suite": pq("C-suite",150)}, "company_query": comp_q, "counts": counts, "credits_before": bal0, "INDS": IND}
for sen, n in [("VP", 80), ("Head", 60), ("Director", 80)]:
    r = c.add_search_dsl_source(t, pq(sen, n)); state["sources"].append(r.get("sourceId")); state["queries"][sen] = pq(sen, n)
json.dump(state, open(OUT, "w"), indent=1)
prev = -1
for i in range(30):
    time.sleep(10)
    n = len(c.get_record_ids(t, v)); print("rows:", n)
    if n == prev and n > 0: break
    prev = n
state["pool_rows"] = n; json.dump(state, open(OUT, "w"), indent=1)
print("credits after:", c.credit_balance())
