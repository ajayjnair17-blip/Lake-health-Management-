
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets" / "Lake_Health"

water = pd.read_csv(DATA_DIR / "water_quality.tsv", sep="\t")
birds = pd.read_csv(DATA_DIR / "bird_count.tsv", sep="\t")

print("\n" + "=" * 65)
print("COMPLETE LOCATION AUDIT")
print("=" * 65)

print("\n1. ALL WATER QUALITY LOCATIONS")

for site in sorted(water["Point"].dropna().unique()):
    count = (water["Point"] == site).sum()
    print(repr(site), ":", count, "records")

print("\n2. ALL BIRD DATA LOCATIONS")

for site in sorted(birds["Point"].dropna().unique()):
    count = (birds["Point"] == site).sum()
    print(repr(site), ":", count, "records")

print("\n3. WATER QUALITY COORDINATES")

print(
    water.groupby("Point")[
        ["decimalLatitude", "decimalLongitude"]
    ].first().to_string()
)

print("\n4. WATER QUALITY DATE PERIODS")

print(
    water.groupby("Point")["Date"]
    .agg(["min", "max", "count"])
    .to_string()
)

print("\n5. BIRD DATA COORDINATES")

print(
    birds.groupby("Point")[
        ["decimalLatitude", "decimalLongitude"]
    ].first().to_string()
)

print("\n6. ORIGINAL WATER QUALITY PARAMETERS")

print(water["Parameter"].unique())

print("\nAUDIT COMPLETED")
