import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json, time
from clay_client import ClayClient
c = ClayClient()
P = DATA
s = json.load(open(P + "state.json"))
res = c.send_search_dsl_to_table(s["companies_q"] + " limit 250", "Companies", s["workbook"])
t, v = res["tableId"], res["viewId"]
s["companies_table"], s["companies_view"], s["companies_source"] = t, v, res["sourceId"]
json.dump(s, open(P + "state.json", "w"), indent=1)
prev = -1
for i in range(20):
    time.sleep(8); n = len(c.get_record_ids(t, v)); print("rows", n)
    if n == prev and n > 0: break
    prev = n
tbl = c.get_table(t); tbl = tbl.get("table", tbl)
print([(f["name"], f["id"], f["type"]) for f in tbl["fields"]])
