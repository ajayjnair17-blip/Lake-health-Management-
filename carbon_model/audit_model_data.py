
from pathlib import Path
import pandas as pd

# ==========================================
# ECOLAKE - CARBON MODEL DATA QUALITY AUDIT
# ==========================================

PROJECT_FOLDER = Path(r"C:\Lake_Ecosystem_Project")

DATA_FOLDER = (
    PROJECT_FOLDER
    / "datasets"
    / "Carbon"
    / "model_ready"
)

FILES = {
    "Reservoir CO2": ("reservoir_co2_model_data.csv", "Flux_CO2_total"),
    "Reservoir CH4": ("reservoir_ch4_model_data.csv", "Flux_CH4_total"),
    "Downstream CO2": ("downstream_co2_model_data.csv", "Flux_CO2"),
    "Downstream CH4": ("downstream_ch4_model_data.csv", "Flux_CH4"),
}

results = []

print("\nECOLAKE CARBON DATA QUALITY AUDIT")
print("=" * 55)

for name, (filename, target) in FILES.items():

    file_path = DATA_FOLDER / filename

    df = pd.read_csv(file_path)

    print(f"\nDataset: {name}")
    print("-" * 45)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Duplicate rows:", df.duplicated().sum())
    print("Missing values:", df.isna().sum().sum())

    if target not in df.columns:
        print("ERROR: Target column not found:", target)
        continue

    target_values = pd.to_numeric(
        df[target], errors="coerce"
    )

    print("Target:", target)
    print("Valid target values:", target_values.notna().sum())
    print("Missing target values:", target_values.isna().sum())

    if target_values.notna().any():
        print("Minimum:", target_values.min())
        print("Maximum:", target_values.max())
        print("Mean:", target_values.mean())

    results.append({
        "dataset": name,
        "records": len(df),
        "duplicates": df.duplicated().sum(),
        "missing_values": df.isna().sum().sum(),
        "valid_targets": target_values.notna().sum(),
        "missing_targets": target_values.isna().sum()
    })

summary = pd.DataFrame(results)

summary_path = DATA_FOLDER / "carbon_data_audit_summary.csv"
summary.to_csv(summary_path, index=False)

print("\n" + "=" * 55)
print("AUDIT COMPLETED!")
print(summary.to_string(index=False))
print("\nSummary saved to:", summary_path)
