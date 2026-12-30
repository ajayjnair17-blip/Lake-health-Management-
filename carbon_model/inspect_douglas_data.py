
from pathlib import Path
import pandas as pd

# ==========================================
# ECOLAKE - DOUGLAS DATASET INSPECTION
# ==========================================

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

DATA_FOLDER = (
    PROJECT / "datasets" / "Carbon" / "Douglas"
)

DATA_FILE = DATA_FOLDER / "data_douglas_spatial_survey.csv"
DICTIONARY_FILE = DATA_FOLDER / "data_dictionary.csv"

# ==========================================
# 1. LOAD DATASETS
# ==========================================

print("\nLoading Douglas dataset...")

df = pd.read_csv(
    DATA_FILE,
    encoding="cp1252"
)

print("Main dataset loaded successfully!")

print("\nLoading data dictionary...")

dictionary = pd.read_csv(
    DICTIONARY_FILE,
    encoding="cp1252"
)

print("Data dictionary loaded successfully!")

# ==========================================
# 2. DATASET SIZE
# ==========================================

print("\n" + "=" * 60)
print("DOUGLAS DATASET INSPECTION")
print("=" * 60)

print("\n1. DATASET SIZE")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# ==========================================
# 3. COLUMN NAMES
# ==========================================

print("\n2. COLUMN NAMES")

for column in df.columns:
    print("-", column)

# ==========================================
# 4. FIRST FIVE RECORDS
# ==========================================

print("\n3. FIRST FIVE RECORDS")

print(df.head().to_string(index=False))

# ==========================================
# 5. DATA TYPES
# ==========================================

print("\n4. DATA TYPES")

print(df.dtypes.to_string())

# ==========================================
# 6. MISSING VALUES
# ==========================================

print("\n5. MISSING VALUES")

print(df.isna().sum().to_string())

# ==========================================
# 7. DUPLICATE RECORDS
# ==========================================

print("\n6. DUPLICATE ROWS")

print(df.duplicated().sum())

# ==========================================
# 8. NUMERIC STATISTICS
# ==========================================

print("\n7. NUMERIC COLUMN STATISTICS")

print(df.describe(include="all").to_string())

# ==========================================
# 9. DATA DICTIONARY
# ==========================================

print("\n8. DATA DICTIONARY")

print(dictionary.to_string(index=False))

# ==========================================
# 10. POSSIBLE CARBON FLUX COLUMNS
# ==========================================

print("\n9. POSSIBLE CARBON-RELATED COLUMNS")

for column in df.columns:

    if any(
        keyword in column.lower()
        for keyword in [
            "co2",
            "ch4",
            "methane",
            "carbon",
            "flux"
        ]
    ):

        print("\nColumn:", column)

        if pd.api.types.is_numeric_dtype(df[column]):
            print("Valid values:", df[column].notna().sum())
            print("Minimum:", df[column].min())
            print("Maximum:", df[column].max())

# ==========================================
# 11. COMPLETION
# ==========================================

print("\n" + "=" * 60)
print("DOUGLAS INSPECTION COMPLETED!")
print("=" * 60)

print("\nOriginal dataset files were not modified.")
