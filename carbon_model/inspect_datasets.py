
from pathlib import Path
import pandas as pd

# ==========================================
# ECOLAKE - CARBON DATASET INSPECTION
# ==========================================

# Location of the downloaded datasets
DATA_FOLDER = Path(
    r"C:\Lake_Ecosystem_Project\datasets\Carbon"
)

# Dataset filenames
FILES = [
    "LC07_Reservoir_gas_measurements.csv",
    "LC07_Downstream_gas_measurements.csv",
    "LC07_Depth_profiles_gas_measurements.csv",
]


def find_header_row(file_path):
    """Find the actual data header after metadata rows."""

    with open(file_path, "r", encoding="utf-8-sig") as file:
        for row_number, line in enumerate(file):
            first_cell = (
                line.split(",")[0]
                .strip()
                .strip('"')
                .lower()
            )

            if first_cell in ("date", "day"):
                return row_number

    raise ValueError("Could not find the data header row.")


def inspect_dataset(file_name):

    file_path = DATA_FOLDER / file_name

    print("\n" + "=" * 70)
    print("DATASET:", file_name)
    print("=" * 70)

    if not file_path.exists():
        print("FILE NOT FOUND:", file_path)
        return

    # Find the actual header row
    header_row = find_header_row(file_path)

    # Read CSV and identify missing values
    data = pd.read_csv(
        file_path,
        skiprows=header_row,
        na_values=[-9999, "-9999"],
        encoding="utf-8-sig"
    )

    # Clean column-name spacing
    data.columns = data.columns.str.strip()

    print("\nHeader row:", header_row + 1)
    print("Total records:", len(data))
    print("Total columns:", len(data.columns))

    print("\nCOLUMN NAMES:")

    for column in data.columns:
        print("-", column)

    print("\nMISSING VALUES:")

    print(data.isna().sum())

    print("\nFIRST FIVE RECORDS:")

    print(data.head().to_string(index=False))


def main():

    print("\nECOLAKE CARBON DATASET INSPECTION")
    print("CO2 AND CH4 DATA PREPARATION")

    for file_name in FILES:
        inspect_dataset(file_name)

    print("\nDATASET INSPECTION COMPLETED!")


if __name__ == "__main__":
    main()
