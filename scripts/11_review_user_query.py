import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, re, collections
from clay_client import ClayClient, parse_dsl_preview_row
c = ClayClient()
T = '("Chief Information Security Officer", "CISO", "Chief Security Officer", "VP Information Security", "VP Cybersecurity", "Head of Information Security", "Head of Cybersecurity", "Director of Information Security")'
TAB = 'clay.filter_to_companies(@table("t_0tpov27aaZujWfxYgGr:gv_0tpov28Bx78fPB5wTtC:f_0tpov285MCCdYoDF8s4:domain"))'
WORDS = ["Field", "Consultant", "Assistant", "Sales", "Account", "Analyst", "Engineer"]
notin = 'job_title not_in (' + ", ".join(f'"{w}"' for w in WORDS) + ')'
contains = 'not (' + " or ".join(f'job_title contains "{w}"' for w in WORDS) + ')'
def q(excl, lim=True):
    s = (f'select from people where experiences.count(is_current = true and job_title is_similar_to {T} and seniority in ("C-suite", "VP", "Director", "Head") and {excl}) >= 1 '
         f'and location_country in ("United States", "Canada") and {TAB}')
    return s + (" limit 5 by clay_company_id" if lim else "")
bad = re.compile(r"field|consultant|assistant|sales|account|analyst|engineer", re.I)
for name, query in [("yours (not_in)", q(notin)), ("fixed (contains)", q(contains))]:
    try:
        r = c.search_dsl_preview(query)
    except Exception as e:
        print(name, "ERR", getattr(getattr(e, "response", None), "text", str(e))[:300]); continue
    rows = [parse_dsl_preview_row(x) for x in r.get("rows") or []]
    titles = [((p.get("matched_experiences") or [{}])[0].get("title") or "") for p in rows]
    comps = collections.Counter(((p.get("matched_experiences") or [{}])[0].get("company")) for p in rows)
    hits = [t for t in titles if bad.search(t)]
    print(f"{name}: total {r.get('totalCount')} rows {len(rows)} coverage {r.get('previewCoverage')} | max per company {max(comps.values()) if comps else 0} | titles with excluded words {len(hits)}")
    for t in hits[:12]: print("    ", t)
    if name.startswith("fixed"):
        tc = collections.Counter()
        for t in titles:
            tl = t.lower()
            k = "CISO/CSO" if re.search(r"chief.*security|\bciso\b|\bcso\b", tl) else "VP" if re.search(r"\bvp\b|vice president", tl) else "Head" if "head" in tl else "Director" if "director" in tl else "other"
            tc[k] += 1
        print("   title mix:", dict(tc))
        print("   'other' samples:", [t for t in titles if not re.search(r"chief.*security|\bciso\b|\bcso\b|\bvp\b|vice president|head|director", t.lower())][:10])
