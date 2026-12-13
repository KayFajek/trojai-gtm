import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json, collections
from clay_client import ClayClient
c = ClayClient()
P = DATA
s = json.load(open(P + "state.json")); plan = json.load(open(P + "plan.json"))
keep = set(plan["keep"])
doms = sorted({r["domain"] for r in plan["rows"] if r["id"] in keep and r["domain"]})
print("domains", len(doms))
dl = ", ".join(f'"{d}"' for d in doms)
q = s["company_query"] + f" and domain in ({dl})"
r = c.search_dsl_preview(q)
rows = r.get("rows") or []
print("preview total", r.get("totalCount"), "rows", len(rows), r.get("previewCoverage"))
names = collections.Counter(x.get("name") for x in rows)
print("dupe names:", [n for n, k in names.items() if k > 1][:20])
s["companies_domains"] = doms; s["companies_q"] = q
json.dump(s, open(P + "state.json", "w"), indent=1)
