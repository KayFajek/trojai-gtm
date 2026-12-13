import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys
from clay_client import ClayClient
c = ClayClient()
GEO = 'locations.count(country_name in ("United States", "Canada") and is_headquarters = true) >= 1'
SIZE = 'company_size in ("1,001-5,000", "5,001-10,000", "10,001+")'
inds = {
 "fin": ["Financial Services", "Banking", "Investment Banking", "Investment Management", "Capital Markets", "Credit Intermediation"],
 "ins": ["Insurance", "Insurance Carriers", "Insurance Agencies and Brokerages"],
 "tech": ["Software Development", "IT Services and IT Consulting", "Technology, Information and Internet", "Computer and Network Security", "Telecommunications", "Data Infrastructure and Analytics", "Computer Hardware Manufacturing"],
 "mfg": ["Manufacturing", "Industrial Machinery Manufacturing", "Motor Vehicle Manufacturing", "Semiconductor Manufacturing", "Computers and Electronics Manufacturing", "Aviation and Aerospace Component Manufacturing", "Defense and Space Manufacturing", "Medical Equipment Manufacturing", "Chemical Manufacturing", "Pharmaceutical Manufacturing", "Food and Beverage Manufacturing", "Appliances, Electrical, and Electronics Manufacturing"],
 "pub": ["Government Administration", "Armed Forces", "Public Safety", "Law Enforcement", "Executive Offices", "Legislative Offices", "Administration of Justice", "International Affairs", "Public Policy Offices", "Government Relations Services"],
}
for g, vals in inds.items():
    for v in vals:
        try:
            r = c.search_dsl_preview(f'select from companies where industry = "{v}" and {GEO} and {SIZE}')
            print(g, "|", v, "|", r.get("totalCount"))
        except Exception as e:
            print(g, "|", v, "| ERROR", str(e)[:120])
