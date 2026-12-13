"""Keep the 2 best-fit security leaders per company in 'Security Executives, U.S. & Canada'.
Companies with <=2 people keep everyone (except the BlueHalo duplicate row).
Run with --apply to delete; without it, only prints the plan.
Row ids are from the live table on 2026-12-13 and only apply to that table."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "")
REX_DIR = os.environ.get("REX_DIR", os.path.join(HERE, "..", "..", "duplo-gtm-os", "tools", "rex"))
sys.path.insert(0, REX_DIR)
import sys, json, csv, collections
P = DATA
T = "t_0tpq9djmvQ95usv8SAZ"

# Hand-picked for the 40 companies with more than 2 people: (row id, reason)
PICKS = {
 "microsoft.com": [("r_0tpxgpvubiAaaihAY5n", "Global CISO"), ("r_0tpxgpvRhRsvSR7WJoz", "VP, CISO, Customer Security Officer")],
 "amazon.com": [("r_0tpxgpv6nHQg9DgDxgw", "CSO, Amazon"), ("r_0tpxgpvbZsugc2YycPk", "CISO and VP Security Engineering")],
 "blackstone.com": [("r_0tpxgpvCUTiigqiQd3D", "Senior MD, CSO"), ("r_0tpxgpvvSYJa2pcFKGa", "Deputy CISO")],
 "websterbank.com": [("r_0tpxgpvT3Xjp2bHC8d7", "Global CISO"), ("r_0tpxgpv6Cisco7FM39j", "VP Security Architecture & Engineering")],
 "jpmorganchase.com": [("r_0tpxgpv6hR94hhETvJo", "Global CISO"), ("r_0tpxgpvfNvZFnZSVfKf", "Sr Director Cybersecurity Architecture")],
 "nvidia.com": [("r_0tpxgpvpZMt4XGiDbBT", "CSO & Head of Product Security"), ("r_0tpxgpv4uAjEaW4X7MB", "Deputy CISO, VP")],
 "usbank.com": [("r_0tpxgpv8Fm6sAKZdrgg", "EVP, CISO"), ("r_0tpxgpvqZZHSRaK9RbT", "SVP, Deputy CISO")],
 "google.com": [("r_0tpxgpvcX69B2wcZuvb", "CISO, Google Cloud"), ("r_0tpxgpv9ASyVZgo4Sg4", "VP, Security Engineering")],
 "lpl.com": [("r_0tpxgpvph2KCam4299w", "EVP, CISO, CIO"), ("r_0tpxgpvz9PcFHT2wSWt", "VP Cybersecurity & Technology Risk")],
 "huntington.com": [("r_0tpxgpvAC8o8f5vxKR2", "EVP & CISO"), ("r_0tpxgpvmXTXpveBjJw6", "Deputy CISO")],
 "bankofamerica.com": [("r_0tpxgpvuAn9hao6Rfsz", "CISO"), ("r_0tpxgpvaQFQefGUj7NB", "Chief Security Officer")],
 "broadridge.com": [("r_0tpxgpvFyrjQVDPXo7S", "CISO"), ("r_0tpxgpvAtfNVD79yE7t", "VP Deputy CSO")],
 "t-mobile.com": [("r_0tpxgpvbVGG6pCRz4rE", "Chief Security Officer"), ("r_0tpxgpvDywSn9aepTXS", "Head of Security Design & Engineering")],
 "tiaa.org": [("r_0tpxgpvEFJwefmaYFfD", "CISO"), ("r_0tpxgpviRpmTMN6Vvg9", "Deputy CISO")],
 "goldmansachs.com": [("r_0tpxgpvwMoipCrbuGCp", "CISO, Asset & Wealth Mgmt"), ("r_0tpxgpvDnGizTZAQW9t", "CISO, Custody Solutions")],
 "genesys.com": [("r_0tpxgpvFYqjyHz3u8SY", "CISO"), ("r_0tpxgpvDwssWBtqkjAs", "Head of InfoSec Architecture & Technology")],
 "metlife.com": [("r_0tpxgpvGDeoPmB6DP96", "CISO"), ("r_0tpxgpvjaxeDAZUCTg8", "Deputy CISO & SVP")],
 "wellsfargo.com": [("r_0tpxgpvzYCKn2JXThjk", "CISO"), ("r_0tpxgpvEUCmhVutW23k", "EVP & Head of Application Security")],
 "comca.st": [("r_0tpxgpvXPj9DuWpZhVy", "Global CISO, Corporate EVP"), ("r_0tpxgpvGiZXHaYhabHg", "Deputy Global CISO, SVP")],
 "sandisk.com": [("r_0tpxgpvyzmZRp8yCQTs", "VP & CISO"), ("r_0tpxgpvNKPTTDxsesvz", "VP & CSO, Global Security")],
 "paypal.com": [("r_0tpxgpvtp9Pg26VFgS8", "SVP, CISO"), ("r_0tpxgpvVprwSummJDZ6", "Head of Information Security")],
 "elastic.co": [("r_0tpxgpvEgvQiHR4tPru", "CISO"), ("r_0tpxgpvP6qPzf2TUd7J", "Director of Cybersecurity")],
 "healthequity.com": [("r_0tpxgpvrP4B6UscAxGj", "EVP & CSO"), ("r_0tpxgpvTRjkMVKwcjPQ", "VP Head of Product Security")],
 "motorola.com": [("r_0tpxgpveRxokFoNXF7w", "CISO"), ("r_0tpxgpvdHETYH26oB3N", "CISO (Lenovo)")],
 "aflac.com": [("r_0tpxgpv3GwD75C2pUHf", "SVP, Global CISO"), ("r_0tpxgpvsHzBGqdgkFia", "SVP, Global CISO")],
 "fanniemae.com": [("r_0tpxgpvkS3REisEBrhP", "SVP, CSO"), ("r_0tpxgpvit6am6kgCfHs", "InfoSec Engineering Director")],
 "firstam.com": [("r_0tpxgpv4NYnqFo7dGPe", "CISO"), ("r_0tpxgpvwa8NxYx84rFp", "VP, InfoSec GRC")],
 "bluehalo.com": [("r_0tpxgpvUfGaAeqKBn9a", "FSO / CSO"), ("r_0tpxgpv5CCa8vwxqGx6", "Director of Security (duplicate row removed)")],
 "frostbank.com": [("r_0tpxgpvNhYUuGJxu4dZ", "Sr. EVP / CISO"), ("r_0tpxgpvH44mstHpxHkJ", "SVP, Director of InfoSec GRC")],
 "box.com": [("r_0tpxgpvnR8GXRz5x9Qy", "SVP & CISO"), ("r_0tpxgpvaGZ37vzvwvrT", "Sr Director, CISO Chief of Staff")],
 "remitly.com": [("r_0tpxgpvXZnSpGq9MYXe", "VP, CISO"), ("r_0tpxgpvbbZtbNHtsJzB", "Interim Deputy CISO")],
 "ryan.com": [("r_0tpxgpvXhrDvEF8wUMy", "SVP, CISO"), ("r_0tpxgpvdJcmfx5ip3oJ", "VP, InfoSec Risk & Governance")],
 "opentext.com": [("r_0tpxgpvBWqggj6XWtUo", "SVP InfoSec & CISO"), ("r_0tpxgpvK3TU3m8E4fKY", "CISO, Vertica")],
 "nutanix.com": [("r_0tpxgpvv6BVSwKrRMJD", "CISO"), ("r_0tpxgpvvhSkZrq9gYtP", "Sr Director Product Security")],
 "eastwestbank.com": [("r_0tpxgpvWv8sqmrauu6J", "Global CISO"), ("r_0tpxgpvFMJ9cWNQXtGA", "SVP, Deputy CISO (tie with a second SVP, Deputy CISO)")],
 "brookfield.com": [("r_0tpxgpvw3gZ9wFHDfHH", "MD, CISO"), ("r_0tpxgpvHqWCpE3fMaAa", "VP, Information Security")],
 "connectwise.com": [("r_0tpxgpviFvA2mqVzpx7", "CISO"), ("r_0tpxgpvh4tRCXQGvDbg", "VP, InfoSec Operations")],
 "envestnet.com": [("r_0tpxgpvHNpgmKM3Sw2r", "CISO"), ("r_0tpxgpvW428hZ3kaVx4", "Head of Information Security")],
 "loandepot.com": [("r_0tpxgpvjzHjTQNbtNcN", "CISO & SVP"), ("r_0tpxgpvqF4ZvznmZrhw", "CISO")],
 "berkley.com": [("r_0tpxgpvXRtXb3CQpFJp", "SVP, CISO"), ("r_0tpxgpvKNJGpE72r6yQ", "VP, Head of InfoSec Architecture & Ops")],
}

rows = json.load(open(P + "se_rows.json"))
byid = {r["id"]: r for r in rows}
by = collections.defaultdict(list)
for r in rows: by[(r.get("Domain") or "").lower()].append(r)

keep = set()
for dom, rs in by.items():
    if len(rs) > 2:
        assert dom in PICKS, f"no picks for {dom}"
        ids = [i for i, _ in PICKS[dom]]
        assert len(ids) == 2 and all(byid[i]["Domain"].lower() == dom for i in ids), dom
        keep.update(ids)
    else:
        keep.update(r["id"] for r in rs)
assert set(PICKS) == {d for d, rs in by.items() if len(rs) > 2}
drop = [r["id"] for r in rows if r["id"] not in keep]
per = collections.Counter(byid[i]["Domain"].lower() for i in keep)
print(f"rows {len(rows)} | keep {len(keep)} | delete {len(drop)} | companies {len(per)} | max per company {max(per.values())}")

# backup every row before any delete
with open(P + "security_executives_backup_2026-12-13.csv", "w", newline="", encoding="utf-8") as f:
    cols = ["id", "Full Name", "Job Title", "Company", "Domain", "Seniority Score", "LinkedIn Profile", "Country"]
    w = csv.DictWriter(f, fieldnames=cols + ["decision"], extrasaction="ignore")
    w.writeheader()
    for r in rows: w.writerow({**r, "decision": "keep" if r["id"] in keep else "delete"})

if "--apply" in sys.argv:
    from clay_client import ClayClient
    c = ClayClient()
    vid = "gv_0tpq9dlcA6Gt3D3HDZ9"  # All rows
    live = set(c.get_record_ids(T, vid))
    assert live == {r["id"] for r in rows}, f"table changed since read: {len(live)} live rows"
    for i in range(0, len(drop), 100): c.delete_records(T, drop[i:i+100])
    after = set(c.get_record_ids(T, vid))
    print("after", len(after), "| matches keep list:", after == keep)
