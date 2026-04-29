import csv
from collections import defaultdict

with open('transactions.csv', newline='', encoding='utf-8') as f:
    txns = list(csv.DictReader(f))
with open('customer_profiles.csv', newline='', encoding='utf-8') as f:
    profiles = {r['customer_id']: r for r in csv.DictReader(f)}

for cid in ['C024', 'C025', 'C021', 'C022', 'C023']:
    p = profiles[cid]
    ts = [t for t in txns if t['customer_id'] == cid]
    print(f"\n=== {cid} {p['name']} | {p['occupation']} | income={p['declared_monthly_income_pkr']} ===")
    for t in ts:
        print(f"  {t['datetime']}  {t['txn_type']:20s}  {float(t['amount_pkr']):>12.2f}  {t['note']}")
