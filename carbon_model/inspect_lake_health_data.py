
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets" / "Lake_Health"

water = pd.read_csv(DATA_DIR / "water_quality.tsv", sep="\t")
birds = pd.read_csv(DATA_DIR / "bird_count.tsv", sep="\t")

OUTPUT_DIR = DATA_DIR / "analysis"
OUTPUT_DIR.mkdir(exist_ok=True)

# Standardise location names without changing original files
water["Point"] = water["Point"].str.strip().str.casefold()
birds["Point"] = birds["Point"].str.strip().str.casefold()

kerala_sites = ["ashtamudi", "vembanad", "sasthamcotta"]

# Filter all three Kerala wetlands
kerala_water = water[water["Point"].isin(kerala_sites)].copy()
kerala_birds = birds[birds["Point"].isin(kerala_sites)].copy()

print("\nKERALA WATER QUALITY RECORDS")
print(kerala_water["Point"].value_counts().to_string())

print("\nKERALA BIRD RECORDS")
print(kerala_birds["Point"].value_counts().to_string())

print("\nWATER QUALITY PARAMETERS BY WETLAND")
print(
    kerala_water.groupby(["Point", "Parameter"])
    .size()
    .unstack(fill_value=0)
    .to_string()
)

print("\nWATER QUALITY DATE RANGE")
print(
    kerala_water.groupby("Point")["Date"]
    .agg(["min", "max", "count"])
    .to_string()
)

print("\nBIRD OBSERVATIONS BY WETLAND AND YEAR")
print(
    kerala_birds.groupby(["Point", "Year"])
    .agg(
        Species_Count=("Scientific_Name", "nunique"),
        Total_Individuals=("Individual_Count", "sum")
    )
    .to_string()
)

# Save corrected Kerala datasets
kerala_water.to_csv(
    OUTPUT_DIR / "kerala_water_quality.csv",
    index=False
)

kerala_birds.to_csv(
    OUTPUT_DIR / "kerala_bird_count.csv",
    index=False
)

print("\nFILTERING COMPLETED")
print("Water-quality records:", len(kerala_water))
print("Bird records:", len(kerala_birds))
print("Saved in:", OUTPUT_DIR)
