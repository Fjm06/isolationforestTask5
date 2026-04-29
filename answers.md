# Askari Bank AI/ML Internship Assessment — Answers

---

## Task 1: Obvious Anomalies

**Rank the 5 most suspicious transactions. One-sentence justification each.**

| Rank | Transaction | Customer | Amount (PKR) | Justification |
|------|-------------|----------|-------------|---------------|
| 1 | T10671 | Ghulam Mohiuddin (C021) — Retired Govt Clerk, income PKR 55,000/mo | 2,400,000 cash deposit | A retired government clerk with a PKR 55,000 pension depositing PKR 2.4 million in cash with "source not specified" is 44× his monthly income and a textbook structuring/placement red flag. |
| 2 | T10325 | Ghulam Mohiuddin (C021) | 2,200,000 cash deposit | Same customer, same pattern one month earlier — four large unattributed cash deposits totalling PKR 8.35 million over five months on a pensioner's account is a clear layering pattern. |
| 3 | T10473 | Ghulam Mohiuddin (C021) | 1,950,000 cash deposit | Third in the series; the regularity (Nov, Dec, Jan, Mar) and escalating amounts suggest a deliberate cash placement cycle. |
| 4 | T10172 | Ghulam Mohiuddin (C021) | 1,800,000 cash deposit | First deposit in the series; establishes the pattern — all four deposits share the note "Cash deposit - source not specified" on a low-income pensioner account. |
| 5 | T10592 | Amina Bukhari (C022) — University Student, income PKR 0 | 1,200,000 transfer_in | A student account with zero declared income receiving PKR 1.2 million (preceded by PKR 750,000 and PKR 900,000 in the same month) and immediately withdrawing large cash amounts is consistent with a smurfing or pass-through account. |

---

## Task 2: The Trap

**One customer's pattern looks suspicious but is explainable given their profile. Find them.**

**Customer: C026 — Omar Siddiqui, Freelance Software Developer (Export Services), age 29, Karachi**

At first glance, Omar's account looks alarming: he receives large inward transfers of PKR 414,019 (Oct), PKR 318,598 (Oct), PKR 383,979 (Dec), PKR 358,222 (Nov), and PKR 513,928 (Mar) — totalling over PKR 4.1 million in inflows over five months, far exceeding a typical salaried profile.

**Why it is NOT suspicious:**

His profile explicitly states "Freelance Software Developer (Export Services)" with a declared monthly income of PKR 450,000. Every single large inflow carries a counterparty of `WISE_REMITTANCE`, `UPWORK_ESCROW`, or `DEEL_PAYROLL` — all well-known legitimate platforms for international freelance payments (Wise, Upwork, Deel). These are exactly the payment rails a Pakistani export-services freelancer would use. The amounts are lumpy and irregular, which is normal for project-based freelance work rather than a fixed salary. His outflows are modest (small cash withdrawals, card purchases, one transfer out), consistent with someone spending domestically while earning in foreign currency. His KYC is current (April 2025) and his account type is "Current," appropriate for a self-employed professional.

**Why a generic answer scores zero:** The key is the counterparty names. Without noting `WISE_REMITTANCE`, `UPWORK_ESCROW`, and `DEEL_PAYROLL` specifically, the explanation is not grounded in the data. The profile + counterparty combination is what makes this explainable.

---

## Task 3: Cross-Document Reasoning

**Which product was likely mis-sold? State confidence and what would raise it.**

**Product mis-sold: Askari Home Remittance Plus**

**Confidence: High**

Salma Ashraf (C030) is a school teacher at Bright Minds Academy, Gulberg, Lahore. Her entire family is in Pakistan. She has never received a foreign remittance. She opened her account in early December 2025 and has been charged PKR 500/month since January 2026 — consistent with the Home Remittance Plus maintenance fee structure.

Cross-referencing the product sheet confirms this directly:

- **Home Remittance Plus** charges PKR 500/month, waived only when incoming foreign remittances exceed USD 500 equivalent. Salma receives no foreign remittances, so the fee is never waived.
- The product sheet contains an explicit disclosure: *"This account is NOT suitable for customers whose income is primarily domestic salary or local business receipts. Such customers will incur the monthly PKR 500 maintenance fee without realising the premium benefits."*
- The account name on her cheque book matches what her friend identified as a remittance account.
- Her transaction history (T10324, T10340, T10618, T10506, etc.) shows only domestic salary credits, small card purchases, and bill payments — zero foreign remittance inflows.

The correct product for Salma is **Askari Mahana Bachat**: no monthly maintenance fee, no minimum balance, designed for domestic salaried customers, free debit card, and online banking included.

**What would raise confidence further:**
- The actual account opening form showing which product was ticked and by whom
- Branch sales incentive records for December 2025 (to assess whether the officer had a product-specific target)
- A recording or transcript of the account opening conversation

---

## Task 4: Prioritisation

**You have 10 more minutes. Which one analysis would you run?**

**Run: A full transaction timeline for C021 (Ghulam Mohiuddin) cross-referenced against his pension credit dates.**

**Why this over the alternatives:**

The four unattributed cash deposits totalling PKR 8.35 million on a retired government clerk's account earning PKR 55,000/month are the highest-severity finding in the dataset. The pattern — escalating amounts, consistent "source not specified" notes, no corresponding outflows that explain the source — is the clearest potential money-laundering signal (placement stage). A Suspicious Transaction Report (STR) to the Financial Monitoring Unit (FMU) under AMLA 2010 may be legally required.

The specific analysis: plot the cash deposit dates against his monthly pension credits to confirm the deposits are entirely separate from his legitimate income, calculate the total deposited vs. total declared income over the period, and check whether any of the deposits fall just below the PKR 2.5 million CTR (Currency Transaction Report) threshold — which would indicate deliberate structuring.

This takes priority over, for example, deeper analysis of C024 or C025 (also suspicious but involve transfers rather than cash, making source-of-funds harder to pin down quickly), or the mis-selling case (important but a compliance/conduct issue, not a financial crime risk).

---

## Task 5: Learn and Apply — Isolation Forest

### What the model flags

Running Isolation Forest with `contamination=0.03` (3%) on 741 transactions flags **23 anomalies**. Features used:

- `amount_pkr` — raw transaction amount
- `amount_zscore` — amount normalised by each customer's own mean and standard deviation (adds customer-level context)
- `income_ratio` — amount divided by declared monthly income (zero-income customers assigned ratio of 10.0)
- `hour`, `day_of_week` — temporal features
- `txn_type_enc`, `channel_enc` — label-encoded categoricals
- `is_unspecified_cash` — binary flag for cash deposits with "source not specified"

**Top flagged transactions (by anomaly score):**

| Rank | txn_id | Customer | Amount (PKR) | Type | IF Score |
|------|--------|----------|-------------|------|----------|
| 1 | T10671 | Ghulam Mohiuddin (C021) | 2,400,000 | cash_deposit | -0.766 |
| 2 | T10325 | Ghulam Mohiuddin (C021) | 2,200,000 | cash_deposit | -0.754 |
| 3 | T10473 | Ghulam Mohiuddin (C021) | 1,950,000 | cash_deposit | -0.744 |
| 4 | T10172 | Ghulam Mohiuddin (C021) | 1,800,000 | cash_deposit | -0.738 |
| 5 | T10554 | Junaid Masood (C025) | 1,800,000 | transfer_out | -0.655 |
| 6 | T10307 | Rabia Shaikh (C024) | 2,176,747 | transfer_out | -0.647 |
| 7–10 | C025, C024 | Junaid Masood, Rabia Shaikh | 1.1M–2.0M | various | -0.63 to -0.61 |

Customers most flagged: C025 (5 txns), C024 (4), C021 (4), C023 (4), C030 (2).

### Is Isolation Forest appropriate here?

**Partially — with important caveats.**

**Where it works well here:**
- It correctly identifies the most egregious outliers (C021's cash deposits) as the top anomalies, agreeing with manual analysis.
- The `amount_zscore` feature gives it some customer-level context, helping it flag amounts that are unusual *for that customer* rather than just globally large.
- It surfaces C023 (Farooq Akhtar) and C025 (Junaid Masood) as suspicious, which manual review confirms.

**Where it struggles:**
- It flags C030 (Salma Ashraf) for her PKR 500 maintenance fee transactions — these are anomalous in the feature space (small, recurring, labelled "Home Remittance Plus account maintenance") but are not financial crime. This is a false positive caused by the unusual note text being encoded.
- It flags C016 (Hamza Sheikh, student) for a single bill payment — again a false positive.
- It has no concept of *why* a transaction is normal. C026 (Omar Siddiqui) receives large foreign remittances that look like outliers in raw amount terms, but the model correctly does not flag them because the `income_ratio` feature is calibrated to his declared income of PKR 450,000. However, this is somewhat lucky — if his income were declared lower, he would be flagged.
- The `contamination` parameter (0.03) is a guess. Real banking AML systems tune this against labelled historical data; here it is chosen defensively to avoid flooding analysts with false positives.

### Comparison to Task 1 ranking

| Task 1 Rank | txn_id | IF Caught? | IF Rank |
|-------------|--------|-----------|---------|
| 1 | T10671 (C021, PKR 2.4M) | ✅ Yes | 1 |
| 2 | T10325 (C021, PKR 2.2M) | ✅ Yes | 2 |
| 3 | T10473 (C021, PKR 1.95M) | ✅ Yes | 3 |
| 4 | T10172 (C021, PKR 1.8M) | ✅ Yes | 4 |
| 5 | T10592 (C022, PKR 1.2M) | ❌ Missed | — |

The model catches 4 of the top 5. It misses T10592 (Amina Bukhari's PKR 1.2M transfer_in) because her account also has other large transactions in the same period — the model sees her as internally consistent with herself, even though her profile (student, zero income) makes the amounts absurd. This is the classic **contextual anomaly** problem described in the explainer: the model has no concept of "this amount is normal for a business but insane for a student" unless that context is explicitly engineered into the features. The `income_ratio` feature partially addresses this (zero-income customers get ratio=10.0), but the model still did not flag this specific transaction, likely because the large cash withdrawals immediately following it were also not flagged, making the cluster appear internally consistent.

**Bottom line:** Isolation Forest is a reasonable first-pass baseline for surfacing large statistical outliers, and it agrees with manual analysis on the most obvious cases. But it should not be used alone — it needs customer-profile context features, tuned contamination, and human review of all flagged transactions. For contextual anomalies (e.g., a student receiving millions), rule-based pre-filters or supervised models trained on labelled fraud data would outperform it.
