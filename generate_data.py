"""
generate_data.py
Generates synthetic healthcare claims data for the analytics dashboard.
"""
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

DIAGNOSES = ["Diabetes", "Hypertension", "Asthma", "Heart Disease", "Depression", "COPD", "Obesity"]
PROCEDURES = ["Office Visit", "Lab Test", "Imaging", "Surgery", "Physical Therapy", "ER Visit", "Telehealth"]
PROVIDERS = [f"Provider_{i:03d}" for i in range(1, 51)]
STATES = ["MO", "IL", "KY", "TN", "KS", "IN", "OH"]
PLAN_TYPES = ["HMO", "PPO", "EPO", "HDHP"]

def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))

start_date = datetime(2023, 1, 1)
end_date = datetime(2024, 12, 31)

n = 50000
records = {
    "claim_id": [f"CLM{i:07d}" for i in range(1, n + 1)],
    "member_id": [f"MEM{random.randint(1, 10000):06d}" for _ in range(n)],
    "service_date": [random_date(start_date, end_date).strftime("%Y-%m-%d") for _ in range(n)],
    "diagnosis_code": [random.choice(DIAGNOSES) for _ in range(n)],
    "procedure_code": [random.choice(PROCEDURES) for _ in range(n)],
    "provider_id": [random.choice(PROVIDERS) for _ in range(n)],
    "state": [random.choice(STATES) for _ in range(n)],
    "plan_type": [random.choice(PLAN_TYPES) for _ in range(n)],
    "billed_amount": np.round(np.random.lognormal(mean=5.5, sigma=1.2, size=n), 2),
    "allowed_amount": None,
    "paid_amount": None,
    "claim_status": [random.choices(["Approved", "Denied", "Pending"], weights=[75, 15, 10])[0] for _ in range(n)],
    "readmission_flag": [random.choices([0, 1], weights=[88, 12])[0] for _ in range(n)],
}

df = pd.DataFrame(records)
df["allowed_amount"] = np.round(df["billed_amount"] * np.random.uniform(0.6, 0.95, n), 2)
df["paid_amount"] = np.where(df["claim_status"] == "Approved",
                              np.round(df["allowed_amount"] * np.random.uniform(0.7, 1.0, n), 2), 0.0)

df.to_csv("data/claims.csv", index=False)
print(f"Generated {len(df):,} claims records -> data/claims.csv")
