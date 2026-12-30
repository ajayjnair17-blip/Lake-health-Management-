import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "datasets" / "Carbon" / "Douglas"
OUTPUT_DIR = DATA_DIR / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "data_douglas_spatial_survey.csv"

# Read original dataset
df = pd.read_csv(INPUT_FILE, encoding="cp1252")

# Replace invalid missing-value markers
df = df.replace([-9999, -9999.0], pd.NA)

# Convert measurement columns to numeric
numeric_columns = [
    "StationWaterDepth_m",
    "lon_WGS84",
    "lat_WGS84",
    "CH4_diffusion",
    "CO2_diffusion",
    "CH4_ebullition",
    "surface_Temperature_degC",
    "surface_DO_mgL",
    "surface_Conductivity_uScm",
    "surface_pH",
    "surface_Turbidity_FNU",
    "surface_Chlorophyll_RFU",
    "bottom_Temperature_degC",
    "bottom_DO_mgL",
    "bottom_Conductivity_uScm",
    "bottom_pH",
    "bottom_Turbidity_FNU",
    "bottom_Chlorophyll_RFU",
    "chlorophyll_extraction_ugL",
    "DO_saturation_surface",
    "Distance_from_Dam_km_0.0005res",
    "Distance_from_Perimeter_km",
    "Distance_from_Nearest_Inflow_km"
]

for column in numeric_columns:
    if column in df.columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

# Preserve negative CO2 diffusion values.
# They may represent CO2 uptake.

# Save complete cleaned dataset
df.to_csv(OUTPUT_DIR / "douglas_cleaned.csv", index=False)

# Prepare separate target datasets.
# Keep only rows where the relevant target is available.
targets = {
    "CO2_diffusion": "douglas_co2_diffusion.csv",
    "CH4_diffusion": "douglas_ch4_diffusion.csv",
    "CH4_ebullition": "douglas_ch4_ebullition.csv"
}

summary = []

for target, filename in targets.items():
    target_df = df[df[target].notna()].copy()

    target_df.to_csv(OUTPUT_DIR / filename, index=False)

    summary.append({
        "Target": target,
        "Records": len(target_df),
        "Missing_Targets": target_df[target].isna().sum(),
        "Mean": target_df[target].mean(),
        "Minimum": target_df[target].min(),
        "Maximum": target_df[target].max(),
        "Unit": "mg C/m2/day"
    })

# Save preparation summary
summary_df = pd.DataFrame(summary)
summary_df.to_csv(
    OUTPUT_DIR / "douglas_preparation_summary.csv",
    index=False
)

print("\nDOUGLAS DATA PREPARATION COMPLETED")
print("-----------------------------------")

print("Original records:", len(df))
print("Unique stations:", df["StationName"].nunique())

print("\nTarget summary:")
print(summary_df.to_string(index=False))

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\nOriginal dataset was not modified.")