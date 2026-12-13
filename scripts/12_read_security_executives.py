import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json, collections
from clay_client import ClayClient
c = ClayClient()
t = "t_0tpq9djmvQ95usv8SAZ"
tbl = c.get_table(t); tbl = tbl.get("table", tbl)
print("auto_run", tbl.get("tableSettings", {}).get("AUTO_RUN_ON"))
for f in tbl["fields"]:
    ts = f.get("typeSettings") or {}
    print("  ", f["id"], "|", f["name"], "|", f["type"], "|", ts.get("actionKey") or ts.get("formulaType") or "")
views = tbl.get("views") or []
print("views", [(v["id"], v.get("name")) for v in views])
vid = next(v["id"] for v in views if v.get("name") in ("All rows", "Default view"))
ids = c.get_record_ids(t, vid)
recs = c.get_records(t, ids)
F = {f["id"]: f["name"] for f in tbl["fields"]}
def simple(x):
    if isinstance(x, (str, int, float)) or x is None: return x
    return json.dumps(x)[:120]
out = []
for r in recs:
    row = {"id": r["id"]}
    for fid, cell in (r.get("cells") or {}).items():
        row[F.get(fid, fid)] = simple((cell or {}).get("value"))
    out.append(row)
json.dump(out, open(DATA + "se_rows.json", "w"), indent=1)
print("rows", len(out))
print(json.dumps(out[0], indent=1)[:1500])
