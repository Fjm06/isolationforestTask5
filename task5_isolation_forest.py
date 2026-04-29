"""
Task 5: Learn and Apply — Isolation Forest
Apply Isolation Forest to transactions, report what it flags,
whether it's appropriate, and compare to Task 1 ranking.
"""
import csv
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder
from collections import defaultdict

# Load data
with open('transactions.csv', newline='', encoding='utf-8') as f:
    txns = list(csv.DictReader(f))
with open('customer_profiles.csv', newline='', encoding='utf-8') as f:
    profiles = {r['customer_id']: r for r in csv.DictReader(f)}

df = pd.DataFrame(txns)
df['amount_pkr'] = df['amount_pkr'].astype(float)
df['datetime'] = pd.to_datetime(df['datetime'])

# --- Feature Engineering ---
# 1. Raw numeric features
df['hour'] = df['datetime'].dt.hour
df['day_of_week'] = df['datetime'].dt.dayofweek

# 2. Customer-level context features (normalise amount by customer's own history)
cust_stats = df.groupby('customer_id')['amount_pkr'].agg(['mean', 'std', 'median']).reset_index()
cust_stats.columns = ['customer_id', 'cust_mean', 'cust_std', 'cust_median']
df = df.merge(cust_stats, on='customer_id', how='left')
df['cust_std'] = df['cust_std'].fillna(1)
df['amount_zscore'] = (df['amount_pkr'] - df['cust_mean']) / df['cust_std']

# 3. Declared income ratio
income_map = {cid: float(p['declared_monthly_income_pkr']) for cid, p in profiles.items()}
df['declared_income'] = df['customer_id'].map(income_map)
df['income_ratio'] = df.apply(
    lambda r: r['amount_pkr'] / r['declared_income'] if r['declared_income'] > 0 else 10.0, axis=1
)

# 4. Encode categoricals
le_type = LabelEncoder()
le_channel = LabelEncoder()
df['txn_type_enc'] = le_type.fit_transform(df['txn_type'])
df['channel_enc'] = le_channel.fit_transform(df['channel'])

# 5. Is cash deposit with no source?
df['is_unspecified_cash'] = (
    (df['txn_type'] == 'cash_deposit') & (df['note'].str.contains('source not specified', na=False))
).astype(int)

# Feature matrix
feature_cols = [
    'amount_pkr',
    'amount_zscore',
    'income_ratio',
    'hour',
    'day_of_week',
    'txn_type_enc',
    'channel_enc',
    'is_unspecified_cash',
]
X = df[feature_cols].fillna(0)

# --- Isolation Forest ---
# contamination = 0.03 (3%) — banking fraud is rare; 
# 741 txns * 0.03 ≈ 22 flagged, reasonable for a 30-customer dataset with known suspicious activity
model = IsolationForest(n_estimators=200, contamination=0.03, random_state=42)
model.fit(X)
df['anomaly'] = model.predict(X)       # -1 = anomaly, 1 = normal
df['if_score'] = model.score_samples(X)  # lower = more anomalous

# Get flagged transactions
flagged = df[df['anomaly'] == -1].sort_values('if_score')

print("=" * 110)
print("TASK 5: ISOLATION FOREST RESULTS")
print(f"Total transactions: {len(df)} | Flagged as anomalies: {len(flagged)} (contamination=0.03)")
print("=" * 110)

print("\nTop 20 most anomalous transactions (lowest IF score = most anomalous):")
print(f"{'Rank':<5} {'txn_id':<8} {'cust':<6} {'Name':<22} {'Type':<20} {'Amount':>14} {'IF Score':>10} {'Note'}")
print("-" * 110)

for rank, (_, row) in enumerate(flagged.head(20).iterrows(), 1):
    p = profiles[row['customer_id']]
    print(f"{rank:<5} {row['txn_id']:<8} {row['customer_id']:<6} {p['name'][:20]:<22} "
          f"{row['txn_type']:<20} {row['amount_pkr']:>14,.2f} {row['if_score']:>10.4f}  {row['note'][:40]}")

# Which customers appear most in flagged?
print("\n\nFlagged transactions by customer:")
cust_flag_counts = flagged.groupby('customer_id').size().sort_values(ascending=False)
for cid, cnt in cust_flag_counts.items():
    p = profiles[cid]
    print(f"  {cid} {p['name']:<22} {p['occupation']:<35} flagged: {cnt}")

# Compare to Task 1 top 5
task1_top5 = ['T10172', 'T10325', 'T10473', 'T10671', 'T10592']
print("\n\nTask 1 top-5 transactions — did Isolation Forest catch them?")
for tid in task1_top5:
    row = df[df['txn_id'] == tid].iloc[0]
    p = profiles[row['customer_id']]
    caught = "YES - FLAGGED" if row['anomaly'] == -1 else "NO - missed"
    print(f"  {tid}  {p['name']:<22}  PKR {row['amount_pkr']:>12,.0f}  IF score: {row['if_score']:.4f}  {caught}")
