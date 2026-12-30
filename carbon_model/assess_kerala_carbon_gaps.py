
from pathlib import Path
import pandas as pd

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

INVENTORY = (
    PROJECT / "datasets" / "Carbon" /
    "carbon_data_inventory.csv"
)

OUTPUT_FOLDER = PROJECT / "carbon_model" / "evaluation"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

inventory = pd.read_csv(INVENTORY)

# Existing Kerala-related sources
kerala_sources = inventory[
    inventory["location"].str.contains(
        "Kerala|Cochin|Vembanad|Ashtamudi",
        case=False,
        na=False
    )
].copy()

print("\nKERALA CARBON SOURCE REVIEW")
print("=" * 65)

print("\nKerala-related inventory records:")
print(
    kerala_sources[
        ["source_id", "source_name", "gas",
         "measurement_type", "availability"]
    ].to_string(index=False)
)

# Data requirements and current evidence
gaps = pd.DataFrame([
    {
        "gas": "CO2",
        "measurement": "Diffusive air-water flux",
        "current_evidence": "Cochin research identified; published summaries",
        "raw_station_data": "Not obtained",
        "next_action": "Find accessible station-level Kerala observations"
    },
    {
        "gas": "CH4",
        "measurement": "Diffusive flux",
        "current_evidence": "Ashtamudi and Cochin published summaries",
        "raw_station_data": "Not obtained",
        "next_action": "Seek station-level observations"
    },
    {
        "gas": "CH4",
        "measurement": "Ebullitive flux",
        "current_evidence": "No verified Kerala dataset in current inventory",
        "raw_station_data": "Not available",
        "next_action": "Search for pathway-specific measurements"
    },
    {
        "gas": "N2O",
        "measurement": "Diffusive flux",
        "current_evidence": "Ashtamudi and Cochin published summaries",
        "raw_station_data": "Not obtained",
        "next_action": "Seek station-level observations"
    }
])

print("\nUPDATED KERALA CARBON DATA GAPS")
print("=" * 65)
print(gaps.to_string(index=False))

source_output = (
    OUTPUT_FOLDER / "kerala_carbon_sources_review.csv"
)

gap_output = (
    OUTPUT_FOLDER / "kerala_carbon_data_gaps_updated.csv"
)

kerala_sources.to_csv(source_output, index=False)
gaps.to_csv(gap_output, index=False)

print("\nSaved files:")
print(source_output)
print(gap_output)

print("\nKERALA DATA ASSESSMENT COMPLETED")
