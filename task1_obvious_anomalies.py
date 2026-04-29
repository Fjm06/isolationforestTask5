"""
Task 1: Obvious Anomalies
Rank the 5 most suspicious transactions with one-sentence justifications.
"""
import csv
from datetime import datetime

# Load data
with open('transactions.csv', newline='', encoding='utf-8') as f:
    txns = list(csv.DictReader(f))

with open('customer_profiles.csv', newline='', encoding='utf-8') as f:
    profiles = {r['customer_id']: r for r in csv.DictReader(f)}

# Calculate anomaly scores
anomalies = []

for t in txns:
    p = profiles[t['customer_id']]
    amount = float(t['amount_pkr'])
    income = float(p['declared_monthly_income_pkr'])
    
    # Score based on multiple factors
    score = 0
    reasons = []
    
    # Factor 1: Amount vs declared income
    if income > 0 and amount > income * 30:
        score += 100
        reasons.append(f"amount {amount/income:.0f}x monthly income")
    elif income > 0 and amount > income * 10:
        score += 50
        reasons.append(f"amount {amount/income:.0f}x monthly income")
    
    # Factor 2: Zero-income accounts with huge deposits
    if income == 0 and amount > 500000:
        score += 80
        reasons.append(f"zero-income account with PKR {amount:,.0f} transaction")
    
    # Factor 3: Pensioners with massive cash deposits
    if 'Retired' in p['occupation'] and t['txn_type'] == 'cash_deposit' and amount > 1000000:
        score += 90
        reasons.append(f"pensioner with PKR {amount:,.0f} cash deposit")
    
    # Factor 4: Students with large transactions
    if 'Student' in p['occupation'] and amount > 100000:
        score += 60
        reasons.append(f"student account with PKR {amount:,.0f} transaction")
    
    # Factor 5: Vague notes on large cash deposits
    if t['txn_type'] == 'cash_deposit' and amount > 1000000 and 'source not specified' in t['note']:
        score += 70
        reasons.append("large cash deposit with unspecified source")
    
    # Factor 6: Rapid large transfers (in then out)
    if amount > 1000000 and t['txn_type'] in ['transfer_in', 'transfer_out']:
        score += 30
        reasons.append("large transfer activity")
    
    if score > 0:
        anomalies.append({
            'txn_id': t['txn_id'],
            'customer_id': t['customer_id'],
            'name': p['name'],
            'occupation': p['occupation'],
            'income': income,
            'amount': amount,
            'txn_type': t['txn_type'],
            'datetime': t['datetime'],
            'note': t['note'],
            'score': score,
            'reasons': '; '.join(reasons)
        })

# Sort by score and get top 5
anomalies.sort(key=lambda x: x['score'], reverse=True)

print("=" * 100)
print("TASK 1: TOP 5 MOST SUSPICIOUS TRANSACTIONS")
print("=" * 100)

for i, a in enumerate(anomalies[:5], 1):
    print(f"\n{i}. {a['txn_id']} - {a['name']} ({a['customer_id']})")
    print(f"   Amount: PKR {a['amount']:,.2f} | Type: {a['txn_type']} | Date: {a['datetime']}")
    print(f"   Occupation: {a['occupation']} | Declared Income: PKR {a['income']:,.0f}/month")
    print(f"   Justification: {a['reasons']}")
    print(f"   Anomaly Score: {a['score']}")
