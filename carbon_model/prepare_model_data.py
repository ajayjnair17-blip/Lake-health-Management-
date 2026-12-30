
from pathlib import Path
import pandas as pd

# ==========================================
# ECOLAKE - CARBON MODEL DATA PREPARATION
# Separate CO2 and CH4 flux datasets
# ==========================================

PROJECT_FOLDER = Path(r"C:\Lake_Ecosystem_Project")

PROCESSED_FOLDER = (
    PROJECT_FOLDER
    / "datasets"
    / "Carbon"
    / "processed"
)

OUTPUT_FOLDER = (
    PROJECT_FOLDER
    / "datasets"
    / "Carbon"
    / "model_ready"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Load cleaned datasets
reservoir = pd.read_csv(
    PROCESSED_FOLDER / "reservoir_cleaned.csv"
)

downstream = pd.read_csv(
    PROCESSED_FOLDER / "downstream_cleaned.csv"
)

# Convert missing-value markers to NaN
reservoir = reservoir.replace(-9999, pd.NA)
downstream = downstream.replace(-9999, pd.NA)

# Convert numeric columns safely
for column in reservoir.columns:
    if column not in ["Date", "Habitat"]:
        reservoir[column] = pd.to_numeric(
            reservoir[column], errors="coerce"
        )

for column in downstream.columns:
    if column != "Day":
        downstream[column] = pd.to_numeric(
            downstream[column], errors="coerce"
        )

# Remove rows without the required target measurements
reservoir_co2 = reservoir.dropna(
    subset=["Flux_CO2_total"]
).copy()

reservoir_ch4 = reservoir.dropna(
    subset=["Flux_CH4_total"]
).copy()

downstream_co2 = downstream.dropna(
    subset=["Flux_CO2"]
).copy()

downstream_ch4 = downstream.dropna(
    subset=["Flux_CH4"]
).copy()

# Save separate datasets.
# Reservoir flux units: mgC/m2/day
# Downstream flux units: mgC/m2/hour

reservoir_co2.to_csv(
    OUTPUT_FOLDER / "reservoir_co2_model_data.csv",
    index=False
)

reservoir_ch4.to_csv(
    OUTPUT_FOLDER / "reservoir_ch4_model_data.csv",
    index=False
)

downstream_co2.to_csv(
    OUTPUT_FOLDER / "downstream_co2_model_data.csv",
    index=False
)

downstream_ch4.to_csv(
    OUTPUT_FOLDER / "downstream_ch4_model_data.csv",
    index=False
)

# Save a preparation summary
summary = pd.DataFrame([
    {
        "dataset": "Reservoir CO2",
        "target": "Flux_CO2_total",
        "unit": "mgC/m2/day",
        "records": len(reservoir_co2)
    },
    {
        "dataset": "Reservoir CH4",
        "target": "Flux_CH4_total",
        "unit": "mgC/m2/day",
        "records": len(reservoir_ch4)
    },
    {
        "dataset": "Downstream CO2",
        "target": "Flux_CO2",
        "unit": "mgC/m2/hour",
        "records": len(downstream_co2)
    },
    {
        "dataset": "Downstream CH4",
        "target": "Flux_CH4",
        "unit": "mgC/m2/hour",
        "records": len(downstream_ch4)
    }
])

summary.to_csv(
    OUTPUT_FOLDER / "model_data_summary.csv",
    index=False
)

print("\nCARBON MODEL DATA PREPARATION COMPLETED")
print("----------------------------------------")
print(summary.to_string(index=False))
print("\nOutput folder:")
print(OUTPUT_FOLDER)
