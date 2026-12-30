
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets" / "Carbon" / "Douglas" / "processed"
OUTPUT_DIR = BASE_DIR / "carbon_model" / "evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load cleaned dataset
df = pd.read_csv(DATA_DIR / "douglas_cleaned.csv")

print("\nDOUGLAS DATASET AUDIT")
print("=" * 55)

# 1. Dataset size
print("\n1. DATASET SIZE")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Unique stations:", df["StationName"].nunique())

# 2. Repeated station names
print("\n2. REPEATED STATIONS")

repeated = df[
    df.duplicated("StationName", keep=False)
].sort_values("StationName")

if repeated.empty:
    print("No repeated station names.")
else:
    print(
        repeated[
            ["StationName", "DepthStrata", "StationWaterDepth_m"]
        ].to_string(index=False)
    )

# 3. Inspect GR 040 records in detail
print("\n3. REPEATED STATION DETAILS")

gr040 = df[
    df["StationName"].astype(str).str.strip().str.upper() == "GR 040"
]

if gr040.empty:
    print("GR 040 was not found.")
else:
    print("Number of GR 040 records:", len(gr040))
    print("\nComplete record details:")
    print(gr040.T.to_string())

    # Check whether the two records are identical
    print("\nAre the GR 040 records identical?")
    print(gr040.iloc[0].equals(gr040.iloc[1]))

    # Compare carbon measurements
    print("\nGR 040 carbon measurements:")
    carbon_columns = [
        "CO2_diffusion",
        "CH4_diffusion",
        "CH4_ebullition"
    ]

    print(gr040[carbon_columns].to_string(index=False))

# 4. Depth strata distribution
print("\n4. DEPTH STRATA")
print(df["DepthStrata"].value_counts(dropna=False))

# 5. Missing values
print("\n5. MISSING VALUES")

missing = df.isna().sum()
missing = missing[missing > 0].sort_values(ascending=False)

if missing.empty:
    print("No missing values.")
else:
    print(missing.to_string())

# 6. Carbon target statistics
targets = [
    "CO2_diffusion",
    "CH4_diffusion",
    "CH4_ebullition"
]

print("\n6. CARBON TARGET STATISTICS")
print(df[targets].describe().T.to_string())

# 7. Target distribution by depth stratum
print("\n7. TARGET MEANS BY DEPTH STRATUM")

strata_summary = (
    df.groupby("DepthStrata", observed=False)[targets]
    .agg(["count", "mean", "median", "std"])
    .round(3)
)

print(strata_summary.to_string())

# 8. Save audit outputs
missing.to_csv(
    OUTPUT_DIR / "douglas_missing_values.csv",
    header=["Missing_Count"]
)

strata_summary.to_csv(
    OUTPUT_DIR / "douglas_depth_strata_summary.csv"
)

# Save repeated station records for inspection
if not repeated.empty:
    repeated.to_csv(
        OUTPUT_DIR / "douglas_repeated_stations.csv",
        index=False
    )

print("\nAUDIT FILES SAVED TO:")
print(OUTPUT_DIR)

print("\nDOUGLAS DATASET AUDIT COMPLETED")
