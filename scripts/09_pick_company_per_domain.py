import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json, re, collections
from clay_client import ClayClient
c = ClayClient()
P = DATA
s = json.load(open(P + "state.json")); plan = json.load(open(P + "plan.json"))
t, v = s["companies_table"], s["companies_view"]
tbl = c.get_table(t); tbl = tbl.get("table", tbl); F = {f["name"]: f["id"] for f in tbl["fields"]}
recs = c.get_records(t, c.get_record_ids(t, v))
def val(r, n):
    x = ((r.get("cells") or {}).get(F[n]) or {}).get("value"); return x if isinstance(x, str) else ""
SIZE = {"1,001-5,000": 1, "5,001-10,000": 2, "10,001+": 3}
keep = set(plan["keep"])
pname = collections.defaultdict(set)
for r in plan["rows"]:
    if r["id"] in keep: pname[r["domain"]].add(r["company"].lower())
norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
by = collections.defaultdict(list)
for r in recs: by[val(r, "Domain").lower()].append(r)
chosen, missing = [], []
for d in s["companies_domains"]:
    cands = by.get(d.lower(), [])
    if not cands: missing.append(d); continue
    names = {norm(n) for n in pname[d]}
    best = max(cands, key=lambda r: (norm(val(r, "Name")) in names, SIZE.get(val(r, "Size"), 0)))
    chosen.append(best)
cid = {r["id"] for r in chosen}
drop = [r["id"] for r in recs if r["id"] not in cid]
print("chosen", len(chosen), "drop", len(drop), "missing domains", missing)
for r in chosen: print("  ", val(r, "Name"), "|", val(r, "Domain"), "|", val(r, "Industry"), "|", val(r, "Size"), "|", val(r, "Country"))
json.dump({"keep": list(cid), "drop": drop, "missing": missing}, open(P + "comp_plan.json", "w"), indent=1)
