import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json
from clay_client import ClayClient
c = ClayClient()
P = DATA
s = json.load(open(P + "state.json")); cp = json.load(open(P + "comp_plan.json"))
t, v = s["companies_table"], s["companies_view"]
before = c.get_record_ids(t, v)
assert set(cp["keep"]) <= set(before) and len(cp["keep"]) == 81
drop = [r for r in before if r not in set(cp["keep"])]
for i in range(0, len(drop), 100): c.delete_records(t, drop[i:i+100])
after = c.get_record_ids(t, v)
print("companies before", len(before), "after", len(after), "match", set(after) == set(cp["keep"]))
print("people rows", len(c.get_record_ids(s["people_table"], s["people_view"])))
print("credits before", s["credits_before"], "after", c.credit_balance())
print(f'https://app.clay.com/workspaces/{c.workspace_id}/workbooks/{s["workbook"]}')
