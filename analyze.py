import csv, statistics
from collections import defaultdict

# Load data
with open('transactions.csv', newline='', encoding='utf-8') as f:
    txns = list(csv.DictReader(f))

with open('customer_profiles.csv', newline='', encoding='utf-8') as f:
    profiles = {r['customer_id']: r for r in csv.DictReader(f)}

# Per-customer stats
cust_txns = defaultdict(list)
for t in txns:
    cust_txns[t['customer_id']].append(t)

print("=== CUSTOMER SUMMARY ===")
for cid, p in profiles.items():
    ts = cust_txns[cid]
    amounts = [float(t['amount_pkr']) for t in ts]
    income = float(p['declared_monthly_income_pkr'])
    total_in = sum(float(t['amount_pkr']) for t in ts if t['txn_type'] in ['transfer_in','cash_deposit'])
    max_txn = max(amounts) if amounts else 0
    print(f"{cid} {p['name'][:22]:22s} income={income:>8.0f}  txns={len(ts):3d}  max_single={max_txn:>12.2f}  total_in={total_in:>12.2f}")

print("\n=== TOP 20 LARGEST SINGLE TRANSACTIONS ===")
sorted_txns = sorted(txns, key=lambda t: float(t['amount_pkr']), reverse=True)
for t in sorted_txns[:20]:
    p = profiles[t['customer_id']]
    print(f"{t['txn_id']}  {t['customer_id']} {p['name'][:20]:20s}  {t['txn_type']:20s}  {float(t['amount_pkr']):>12.2f}  {t['datetime']}  {t['note']}")
