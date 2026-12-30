
from pathlib import Path
import pandas as pd
import numpy as np

# ============================================================
# 1. LOAD DATASET
# ============================================================

project = Path(r"C:\Lake_Ecosystem_Project")

matches = list(project.rglob("processed_GHG_data.csv"))

if not matches:
    raise FileNotFoundError(
        "GHG dataset not found: processed_GHG_data.csv"
    )

dataset_path = matches[0]

print("Dataset:", dataset_path)

df = pd.read_csv(dataset_path, low_memory=False)

output = project / "carbon_model" / "evaluation"
output.mkdir(parents=True, exist_ok=True)

# Convert Date into proper datetime format
df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

# ============================================================
# 2. MISSING VALUE REPORT
# ============================================================

missing = pd.DataFrame({
    "Missing_Count": df.isna().sum(),
    "Missing_Percent": (
        df.isna().mean() * 100
    ).round(2)
})

missing.to_csv(
    output / "ghg_missing_report.csv"
)

# ============================================================
# 3. TARGET DISTRIBUTIONS
# ============================================================

targets = ["CO2_umolL", "CH4_umolL"]

distribution = df[targets].describe(
    percentiles=[
        0.01, 0.05, 0.25,
        0.50, 0.75, 0.95, 0.99
    ]
).T

distribution.to_csv(
    output / "ghg_target_distribution.csv"
)

# ============================================================
# 4. LAKE-LEVEL COVERAGE
# ============================================================

lake_summary = df.groupby("LakeID").agg(
    Observations=("LakeID", "size"),
    CO2_Available=("CO2_umolL", "count"),
    CH4_Available=("CH4_umolL", "count"),
    Unique_Dates=("Date", "nunique"),
    Sources=("Source", "nunique")
)

lake_summary.to_csv(
    output / "ghg_lake_coverage.csv"
)

# ============================================================
# 5. INVALID OR SUSPICIOUS VALUES
# ============================================================

checks = {
    "Depth_negative": df["Depth_m"] < 0,
    "CO2_negative": df["CO2_umolL"] < 0,
    "CH4_negative": df["CH4_umolL"] < 0,
    "DO_negative": df["DO_mgL"] < 0,
    "Temperature_negative": df["Temp_C"] < 0,
    "pH_below_0": df["pH"] < 0,
    "pH_above_14": df["pH"] > 14,
}

quality = pd.DataFrame({
    name: mask.sum()
    for name, mask in checks.items()
}, index=["Flagged_Rows"])

quality.to_csv(
    output / "ghg_quality_flags.csv"
)

# ============================================================
# 6. RESEARCH SOURCE ANALYSIS
# ============================================================

source_summary = df.groupby(
    "Source", dropna=False
).agg(
    Observations=("LakeID", "size"),
    Lakes=("LakeID", "nunique"),
    CO2_Records=("CO2_umolL", "count"),
    CH4_Records=("CH4_umolL", "count"),
    DO_Records=("DO_mgL", "count"),
    Temperature_Records=("Temp_C", "count")
)

source_summary.to_csv(
    output / "ghg_source_summary.csv"
)

# ============================================================
# 7. SOURCE-WISE TARGET DISTRIBUTIONS
# ============================================================

source_targets = df.groupby(
    "Source", dropna=False
).agg(
    CO2_Median=("CO2_umolL", "median"),
    CO2_Mean=("CO2_umolL", "mean"),
    CO2_Max=("CO2_umolL", "max"),
    CH4_Median=("CH4_umolL", "median"),
    CH4_Mean=("CH4_umolL", "mean"),
    CH4_Max=("CH4_umolL", "max")
)

source_targets.to_csv(
    output / "ghg_source_target_summary.csv"
)

# ============================================================
# 8. LAKE-LEVEL TARGET AVAILABILITY
# ============================================================

lake_targets = df.groupby("LakeID").agg(
    Total_Records=("LakeID", "size"),
    CO2_Records=("CO2_umolL", "count"),
    CH4_Records=("CH4_umolL", "count")
)

lake_targets.to_csv(
    output / "ghg_lake_target_coverage.csv"
)

# ============================================================
# 9. DATE COVERAGE
# ============================================================

date_summary = pd.DataFrame({
    "Value": [
        df["Date"].min(),
        df["Date"].max(),
        df["Date"].nunique(),
        df["Date"].isna().sum()
    ]
}, index=[
    "Earliest_Date",
    "Latest_Date",
    "Unique_Dates",
    "Missing_Dates"
])

date_summary.to_csv(
    output / "ghg_date_coverage.csv"
)

# ============================================================
# 10. FINAL TERMINAL REPORT
# ============================================================

print("\n")
print("=" * 65)
print("          GHG DATA QUALITY AND SOURCE ANALYSIS")
print("=" * 65)

print("\nDATASET OVERVIEW")
print("-" * 50)

print("Total observations:", len(df))
print("Total lakes:", df["LakeID"].nunique())
print("Total research sources:", df["Source"].nunique())
print("Total columns:", len(df.columns))

print("\nMISSING VALUE REPORT")
print("-" * 50)
print(missing.to_string())

print("\nTARGET DISTRIBUTIONS")
print("-" * 50)
print(distribution.to_string())

print("\nQUALITY FLAGS")
print("-" * 50)
print(quality.to_string())

print("\nRESEARCH SOURCE ANALYSIS")
print("-" * 50)
print(source_summary.to_string())

print("\nSOURCE-WISE TARGET DISTRIBUTIONS")
print("-" * 50)
print(source_targets.to_string())

print("\nLAKE-LEVEL TARGET AVAILABILITY")
print("-" * 50)
print(lake_targets.describe().to_string())

print("\nDATE COVERAGE")
print("-" * 50)
print(date_summary.to_string())

print("\n")
print("=" * 65)
print("ALL ANALYSIS COMPLETED")
print("=" * 65)

print("\nReports saved in:")
print(output)
