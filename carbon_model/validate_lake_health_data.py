
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets" / "Lake_Health" / "analysis"

df = pd.read_csv(DATA_DIR / "kerala_water_quality.csv")

print("\n" + "=" * 70)
print("KERALA WATER QUALITY VALIDATION")
print("=" * 70)

# 1. Parameter and unit combinations
print("\n1. PARAMETER UNITS")
print(
    df.groupby(["Parameter", "Unit"], dropna=False)
    .size()
    .to_string()
)

# 2. Statistical analysis
print("\n2. PARAMETER STATISTICS BY WETLAND")

summary = (
    df.groupby(["Point", "Parameter"])["Value"]
    .agg(["count", "min", "max", "mean", "median"])
    .round(3)
)

print(summary.to_string())

# 3. Missing values
print("\n3. MISSING VALUES")
print(df.isnull().sum().to_string())

# 4. Check negative and zero values
print("\n4. NEGATIVE VALUES")
print(
    df[df["Value"] < 0]
    .groupby(["Point", "Parameter"])
    .size()
    .to_string()
)

print("\n5. ZERO VALUES")
print(
    df[df["Value"] == 0]
    .groupby(["Point", "Parameter"])
    .size()
    .to_string()
)

# 6. Date period parsing
df["Start_Date"] = pd.to_datetime(
    df["Date"].str.split("/").str[0],
    errors="coerce"
)

print("\n6. YEARLY RECORD COUNTS")
df["Year"] = df["Start_Date"].dt.year

print(
    df.groupby(["Point", "Year"])
    .size()
    .unstack(fill_value=0)
    .to_string()
)

# 7. Save validation report
output = BASE_DIR / "carbon_model" / "evaluation"
output.mkdir(exist_ok=True)

summary.to_csv(output / "kerala_lake_health_statistics.csv")

print("\nVALIDATION COMPLETED")
print("Report saved to:", output)

