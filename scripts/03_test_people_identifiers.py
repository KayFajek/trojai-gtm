import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys
from clay_client import ClayClient
c = ClayClient()
r = c.search_dsl_preview('select from people where experiences.count(is_current = true and job_title is_similar_to ("Chief Information Security Officer") and company.company_size in ("10,001+")) >= 1')
rows = r["rows"][:3]
for x in rows: print(x.get("id"), x.get("url"), x.get("name"))
urls = ", ".join(f'"{x["url"]}"' for x in rows)
for name, q in {
  "people_ids_url": f'select from people where clay.include_people_identifiers(({urls}))',
  "url_in": f'select from people where linkedin_url in ({urls})', "ppl_ids": f'select from people where clay.include_people_identifiers(("97512466", "387412613"))',
}.items():
    try:
        rr = c.search_dsl_preview(q); print(name, "OK total", rr.get("totalCount"), [y.get("name") for y in rr.get("rows", [])])
    except Exception as e:
        print(name, "ERR", getattr(getattr(e, "response", None), "text", str(e))[:500])
