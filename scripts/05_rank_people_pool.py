import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json, re, collections
from clay_client import ClayClient
c = ClayClient()
P = DATA
s = json.load(open(P + "state.json"))
t, v = s["people_table"], s["people_view"]
tbl = c.get_table(t); tbl = tbl.get("table", tbl)
F = {f["name"]: f["id"] for f in tbl["fields"]}
ids = c.get_record_ids(t, v)
recs = c.get_records(t, ids)
def val(r, name):
    cell = (r.get("cells") or {}).get(F.get(name)) or {}
    x = cell.get("value")
    return x if isinstance(x, str) else (json.dumps(x) if x else "")
BAD_DOMAINS = {"forcepoint.com", "globallogic.com", "kpmg.com", "boozallen.co", "boozallen.com"}
def tier(title):
    tl = title.lower()
    if re.search(r"strategy officer|consultant|critical systems|organization", tl): return 9
    if re.search(r"deputy", tl): return 3
    if re.search(r"chief (information )?security officer|\bciso\b|\bcso\b|chief security|security officer", tl) and not re.search(r"field|associate|staff to", tl): return 1
    if re.search(r"\b(evp|svp|executive vice president|senior vice president)\b", tl): return 2
    if re.search(r"\bvp\b|vice president", tl): return 3
    if re.search(r"\bhead\b", tl): return 4
    if re.search(r"director", tl): return 5
    return 9
rows = []
for r in recs:
    title = val(r, "Job Title"); comp = val(r, "Company"); dom = val(r, "Company Domain")
    if dom in BAD_DOMAINS: continue
    rows.append({"id": r["id"], "name": val(r, "Full Name"), "title": title, "company": comp, "domain": dom,
                 "country": val(r, "Country"), "tier": tier(title), "key": (dom or comp).lower().strip()})
by = collections.defaultdict(list)
for x in rows: by[x["key"]].append(x)
for k in by: by[k] = sorted([x for x in by[k] if x["tier"] < 9], key=lambda x: x["tier"])
by = {k: xs for k, xs in by.items() if xs}
order = sorted(by, key=lambda k: (by[k][0]["tier"], -min(len(by[k]), 2)))
keep = []
for k in order:
    for x in by[k][:2]:
        if len(keep) < 100: keep.append(x)
keep_ids = {x["id"] for x in keep}
print("pool", len(rows), "| companies", len(by), "| keep", len(keep), "| companies kept", len({x['key'] for x in keep}))
print("tier mix kept:", collections.Counter(x["tier"] for x in keep))
print("companies with >2 in pool:", sum(1 for k in by if len(by[k]) > 2))
print("country mix:", collections.Counter(x["country"] for x in keep))
for x in [y for y in keep if y['tier'] != 1]:
    print(f'  T{x["tier"]} | {x["name"]} | {x["title"][:70]} | {x["company"]} | {x["domain"]}')
json.dump({"keep": [x["id"] for x in keep], "drop": [r["id"] for r in recs if r["id"] not in keep_ids], "rows": rows}, open(P + "plan.json", "w"), indent=1)
