import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json
from clay_client import ClayClient
c = ClayClient()
P = DATA
s = json.load(open(P + "state.json")); plan = json.load(open(P + "plan.json"))
t, v = s["people_table"], s["people_view"]
before = c.get_record_ids(t, v)
assert set(plan["keep"]) <= set(before) and len(plan["keep"]) == 100
drop = [r for r in before if r not in set(plan["keep"])]
for i in range(0, len(drop), 100):
    c.delete_records(t, drop[i:i+100])
after = c.get_record_ids(t, v)
print("before", len(before), "deleted", len(drop), "after", len(after), "match", set(after) == set(plan["keep"]))
