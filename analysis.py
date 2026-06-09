"""
analysis.py
Runs KPI analysis on healthcare claims data and outputs summary reports.
Mirrors the logic used in the Power BI dashboard.
"""
import os
import pandas as pd
import numpy as np

DATA_PATH = "data/claims.csv"
OUTPUT_PATH = "output"
os.makedirs(OUTPUT_PATH, exist_ok=True)


def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["service_date"])
    print(f"Loaded {len(df):,} claims records.")
    return df


def monthly_financials(df):
    approved = df[df["claim_status"] == "Approved"].copy()
    approved["month"] = approved["service_date"].dt.to_period("M")
    result = approved.groupby("month").agg(
        total_claims=("claim_id", "count"),
        unique_members=("member_id", "nunique"),
        total_billed=("billed_amount", "sum"),
        total_allowed=("allowed_amount", "sum"),
        total_paid=("paid_amount", "sum"),
    ).round(2)
    result["avg_paid_per_claim"] = (result["total_paid"] / result["total_claims"]).round(2)
    result["mom_change_pct"] = result["total_paid"].pct_change().mul(100).round(2)
    return result


def approval_rate_by_plan(df):
    result = df.groupby("plan_type").agg(
        total_claims=("claim_id", "count"),
        approved=("claim_status", lambda x: (x == "Approved").sum()),
        denied=("claim_status", lambda x: (x == "Denied").sum()),
    )
    result["approval_rate_pct"] = (result["approved"] / result["total_claims"] * 100).round(2)
    return result.sort_values("approval_rate_pct", ascending=False)


def top_diagnoses_by_cost(df, n=10):
    approved = df[df["claim_status"] == "Approved"]
    result = approved.groupby("diagnosis_code").agg(
        claim_count=("claim_id", "count"),
        total_paid=("paid_amount", "sum"),
        avg_paid=("paid_amount", "mean"),
        readmissions=("readmission_flag", "sum"),
    ).round(2)
    return result.sort_values("total_paid", ascending=False).head(n)


def readmission_rate(df):
    result = df.groupby("diagnosis_code").agg(
        total_claims=("claim_id", "count"),
        readmissions=("readmission_flag", "sum"),
    )
    result["readmission_rate_pct"] = (result["readmissions"] / result["total_claims"] * 100).round(2)
    return result.sort_values("readmission_rate_pct", ascending=False)


def utilization_by_state(df):
    result = df.groupby("state").agg(
        members=("member_id", "nunique"),
        total_claims=("claim_id", "count"),
        total_paid=("paid_amount", "sum"),
    ).round(2)
    result["claims_per_member"] = (result["total_claims"] / result["members"]).round(2)
    return result.sort_values("claims_per_member", ascending=False)


def run_all(df):
    reports = {
        "monthly_financials": monthly_financials(df),
        "approval_by_plan": approval_rate_by_plan(df),
        "top_diagnoses": top_diagnoses_by_cost(df),
        "readmission_rate": readmission_rate(df),
        "utilization_by_state": utilization_by_state(df),
    }
    for name, report in reports.items():
        path = f"{OUTPUT_PATH}/{name}.csv"
        report.to_csv(path)
        print(f"  Saved: {path}")
    return reports


def print_summary(reports):
    print("\n========== KPI SUMMARY ==========")
    mf = reports["monthly_financials"]
    print(f"Total Approved Claims : {mf['total_claims'].sum():,.0f}")
    print(f"Total Paid Amount     : ${mf['total_paid'].sum():,.2f}")
    print(f"Avg Paid per Claim    : ${(mf['total_paid'].sum() / mf['total_claims'].sum()):.2f}")

    top = reports["top_diagnoses"].index[0]
    top_cost = reports["top_diagnoses"]["total_paid"].iloc[0]
    print(f"Highest Cost Diagnosis: {top} (${top_cost:,.2f})")

    best_plan = reports["approval_by_plan"]["approval_rate_pct"].idxmax()
    best_rate = reports["approval_by_plan"]["approval_rate_pct"].max()
    print(f"Best Approval Rate    : {best_plan} ({best_rate}%)")
    print("=================================\n")


if __name__ == "__main__":
    df = load_data()
    print("\nRunning KPI analyses...")
    reports = run_all(df)
    print_summary(reports)
    print("Done. Check the /output folder for CSV reports.")
