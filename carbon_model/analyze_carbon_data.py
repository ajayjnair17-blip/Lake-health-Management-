
from pathlib import Path
import pandas as pd

# ==========================================
# ECOLAKE - CARBON DATA ANALYSIS
# CO2 AND CH4 MEASUREMENT INSPECTION
# ==========================================

PROJECT_FOLDER = Path(r"C:\Lake_Ecosystem_Project")

DATA_FOLDER = (
    PROJECT_FOLDER
    / "datasets"
    / "Carbon"
    / "processed"
)

FILES = [
    "reservoir_cleaned.csv",
    "downstream_cleaned.csv",
    "depth_profiles_cleaned.csv"
]

carbon_keywords = [
    "co2",
    "ch4",
    "flux",
    "methane",
    "carbon"
]

for filename in FILES:

    file_path = DATA_FOLDER / filename

    print("\n" + "=" * 75)
    print("DATASET:", filename)
    print("=" * 75)

    if not file_path.exists():
        print("FILE NOT FOUND:", file_path)
        continue

    df = pd.read_csv(file_path)

    print("\nTOTAL RECORDS:", len(df))

    print("\nAVAILABLE COLUMNS:")
    for column in df.columns:
        print("-", column)

    # Identify CO2 and CH4-related columns
    selected_columns = [
        column for column in df.columns
        if any(
            keyword in column.lower()
            for keyword in carbon_keywords
        )
    ]

    print("\nCARBON-RELATED MEASUREMENTS:")

    if not selected_columns:
        print("No carbon-related columns found.")
        continue

    for column in selected_columns:

        values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        print("\nCOLUMN:", column)
        print("Valid values:", values.notna().sum())
        print("Missing values:", values.isna().sum())

        if values.notna().sum() > 0:

            print("Minimum:", values.min())
            print("Maximum:", values.max())
            print("Mean:", values.mean())
            print("Median:", values.median())

    print("\nFIRST FIVE RECORDS:")
    print(df[selected_columns].head().to_string(index=False))


print("\n" + "=" * 75)
print("CARBON MEASUREMENT ANALYSIS COMPLETED!")
print("=" * 75)
