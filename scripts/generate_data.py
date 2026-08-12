"""
Generates synthetic daily business metrics data for the AI Anomaly Agent project.
Includes deliberate, known anomalies so detection logic can be validated.
"""

import pandas as pd
import numpy as np

np.random.seed(42)

NUM_DAYS = 90
start_date = pd.Timestamp("2026-05-01")
dates = pd.date_range(start=start_date, periods=NUM_DAYS, freq="D")

# --- Base (normal) metric generation with mild trend + weekly seasonality ---
day_index = np.arange(NUM_DAYS)
weekday = dates.dayofweek  # 0=Mon ... 6=Sun

# Traffic: baseline ~5000, slight upward trend, weekend dip
base_traffic = 5000 + day_index * 5 + np.random.normal(0, 150, NUM_DAYS)
weekend_factor = np.where(weekday >= 5, 0.85, 1.0)
traffic = base_traffic * weekend_factor

# Conversion rate: baseline ~3.2%, small natural noise
conversion_rate = np.random.normal(3.2, 0.15, NUM_DAYS)
conversion_rate = np.clip(conversion_rate, 2.0, 5.0)

# Orders derived from traffic * conversion rate
orders = traffic * (conversion_rate / 100)
orders = orders + np.random.normal(0, 5, NUM_DAYS)

# Revenue: orders * avg order value (~₹1450, mild noise)
avg_order_value = np.random.normal(1450, 40, NUM_DAYS)
revenue = orders * avg_order_value

# Cost: roughly 35% of revenue plus fixed daily overhead
cost = revenue * 0.35 + np.random.normal(8000, 500, NUM_DAYS)

# Refunds: small % of orders, normally low
refunds = orders * np.random.uniform(0.01, 0.03, NUM_DAYS)

# --- Inject deliberate, KNOWN anomalies ---
anomalies_log = []

def inject(day_idx, column, values, new_value, reason):
    values[day_idx] = new_value
    anomalies_log.append({
        "date": dates[day_idx].strftime("%Y-%m-%d"),
        "column": column,
        "reason": reason
    })

# 1. Sudden revenue drop (day 20) - e.g. payment gateway outage
inject(20, "revenue", revenue, revenue[19] * 0.35, "Revenue crashed ~65% - simulated payment gateway outage")
orders[20] = orders[19] * 0.4  # orders drop too, consistent with outage

# 2. Traffic spike without conversion follow-through (day 35) - e.g. bot traffic / viral but low quality
inject(35, "traffic", traffic, traffic[34] * 2.8, "Traffic spike ~180% - simulated viral/bot traffic")
conversion_rate[35] = conversion_rate[34] * 0.3  # conversion craters despite traffic spike

# 3. Refunds spike (day 50) - e.g. faulty product batch
inject(50, "refunds", refunds, orders[50] * 0.22, "Refunds spiked to ~22% of orders - simulated faulty batch")

# 4. Cost spike without revenue change (day 65) - e.g. ad spend misconfiguration
inject(65, "cost", cost, cost[64] * 2.1, "Cost spiked ~110% - simulated ad spend misconfiguration")

# 5. Gradual conversion decline then sudden drop (day 80) - e.g. checkout bug
inject(80, "conversion_rate", conversion_rate, 0.9, "Conversion rate collapsed to 0.9% - simulated checkout bug")
orders[80] = traffic[80] * (0.9 / 100)
revenue[80] = orders[80] * avg_order_value[80]

# --- Assemble DataFrame ---
df = pd.DataFrame({
    "Date": dates,
    "Revenue": revenue.round(2),
    "Orders": orders.round(0).astype(int),
    "Conversion_Rate": conversion_rate.round(2),
    "Traffic": traffic.round(0).astype(int),
    "Cost": cost.round(2),
    "Refunds": refunds.round(0).astype(int),
})

# --- Deliberately introduce a few messy/realistic data quality issues ---
# Missing value
df.loc[10, "Cost"] = np.nan
# Inconsistent text instead of number (simulates manual entry error)
df["Refunds"] = df["Refunds"].astype(object)
df.loc[25, "Refunds"] = "N/A"
# Duplicate row (simulates export glitch)
df = pd.concat([df, df.iloc[[40]]], ignore_index=True)
df = df.sort_values("Date").reset_index(drop=True)

# Save to Excel
df.to_excel("/home/claude/business_metrics.xlsx", index=False)

# Save the "answer key" of known anomalies separately (for our own validation, not part of the agent's input)
anomalies_df = pd.DataFrame(anomalies_log)
anomalies_df.to_csv("/home/claude/known_anomalies_answer_key.csv", index=False)

print("Data generated successfully.")
print(f"Rows: {len(df)}")
print("\nKnown anomalies injected:")
print(anomalies_df.to_string(index=False))
print("\nData quality issues injected: 1 missing value (Cost, day 10), 1 invalid text value (Refunds, day 25), 1 duplicate row (day 40)")
