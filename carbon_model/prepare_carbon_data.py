
from pathlib import Path
import pandas as pd

# ==========================================
# ECOLAKE - CARBON DATA PREPARATION
# CO2 AND CH4 DATA CLEANING
# ==========================================

PROJECT_FOLDER = Path(r"C:\Lake_Ecosystem_Project")

DATA_FOLDER = PROJECT_FOLDER / "datasets" / "Carbon"

OUTPUT_FOLDER = DATA_FOLDER / "processed"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Dataset filenames and their actual header row numbers
DATASETS = {
    "reservoir": {
        "file": "LC07_Reservoir_gas_measurements.csv",
        "header_row": 28
    },
    "downstream": {
        "file": "LC07_Downstream_gas_measurements.csv",
        "header_row": 16
    },
    "depth_profiles": {
        "file": "LC07_Depth_profiles_gas_measurements.csv",
        "header_row": 16
    }
}


def clean_dataset(dataset_name, settings):

    file_path = DATA_FOLDER / settings["file"]

    print("\n" + "=" * 65)
    print("PROCESSING:", dataset_name.upper())
    print("=" * 65)

    if not file_path.exists():
        print("FILE NOT FOUND:", file_path)
        return

    # Read CSV using the documented header row
    df = pd.read_csv(
        file_path,
        skiprows=settings["header_row"] - 1,
        header=0,
        na_values=["-9999", -9999, ""]
    )

    # Clean column names
    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    # Remove completely empty rows and columns
    df = df.dropna(how="all")
    df = df.dropna(axis=1, how="all")

    # Convert date columns where available
    for column in df.columns:
        if column.lower() in ["date", "day"]:
            date_values = (
                df[column]
                .astype("string")
                .str.replace(r"\.0$", "", regex=True)
                .str.strip()
            )

            df[column] = pd.to_datetime(
                date_values,
                format="%Y%m%d",
                errors="coerce"
            )

    # Convert measurement columns to numeric where possible.
    # Keep categorical fields such as Habitat unchanged.
    for column in df.columns:
        if column.lower() not in ["date", "day", "habitat**"]:
            converted = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            # Only replace the column when it is numeric
            # or contains no non-empty text values.
            nonempty = df[column].notna().sum()

            if converted.notna().sum() == nonempty:
                df[column] = converted

    # Remove duplicate records
    original_count = len(df)
    df = df.drop_duplicates()
    duplicates_removed = original_count - len(df)

    # Missing-value report
    missing = df.isna().sum()

    print("Records after cleaning:", len(df))
    print("Columns:", len(df.columns))
    print("Duplicates removed:", duplicates_removed)

    print("\nMissing values:")
    print(missing[missing > 0].to_string())

    # Save cleaned dataset
    output_file = OUTPUT_FOLDER / (
        dataset_name + "_cleaned.csv"
    )

    df.to_csv(output_file, index=False)

    print("\nSaved:", output_file)

    return {
        "dataset": dataset_name,
        "records": len(df),
        "columns": len(df.columns),
        "duplicates_removed": duplicates_removed,
        "missing_values": int(df.isna().sum().sum()),
        "output_file": str(output_file)
    }


# ==========================================
# PROCESS ALL DATASETS
# ==========================================

print("\nECOLAKE CARBON DATA PREPARATION")
print("CO2 AND CH4 DATA CLEANING")

results = []

for dataset_name, settings in DATASETS.items():

    result = clean_dataset(dataset_name, settings)

    if result is not None:
        results.append(result)


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n" + "=" * 65)
print("CARBON DATA PREPARATION SUMMARY")
print("=" * 65)

if results:
    summary = pd.DataFrame(results)

    print(summary.to_string(index=False))

    summary.to_csv(
        OUTPUT_FOLDER / "carbon_cleaning_summary.csv",
        index=False
    )

    print("\nAll available datasets processed.")
    print("Output folder:", OUTPUT_FOLDER)

else:
    print("No datasets were processed. Check the file paths.")

print("\nDATA PREPARATION COMPLETED!")
