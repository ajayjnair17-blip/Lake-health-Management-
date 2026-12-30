
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# ECOLAKE - ASHTAMUDI PUBLISHED DATA ANALYSIS
# CH4 AND N2O
# ==========================================

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

DATA_FILE = (
    PROJECT
    / "datasets"
    / "Carbon"
    / "Ashtamudi"
    / "ashtamudi_expanded_published_summary.csv"
)

OUTPUT_FOLDER = (
    PROJECT
    / "carbon_model"
    / "evaluation"
    / "ashtamudi_analysis"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. LOAD DATA
# ==========================================

df = pd.read_csv(DATA_FILE)

print("=" * 65)
print("ASHTAMUDI PUBLISHED DATA ANALYSIS")
print("=" * 65)

print("\nRecords loaded:", len(df))
print("\nAvailable columns:")
print(df.columns.tolist())

# ==========================================
# 2. SEPARATE MEASUREMENT TYPES
# ==========================================

flux = df[
    df["measurement_type"].str.lower() == "flux"
].copy()

concentration = df[
    df["measurement_type"].str.lower()
    == "dissolved_concentration"
].copy()

print("\nFlux records:", len(flux))
print("Concentration records:", len(concentration))

# ==========================================
# 3. SEASONAL FLUX ANALYSIS
# ==========================================

seasonal = flux[
    flux["period_or_statistic"].str.contains(
        "pre-monsoon|monsoon|post-monsoon",
        case=False,
        na=False
    )
].copy()

seasonal_summary = seasonal[
    [
        "gas",
        "period_or_statistic",
        "value",
        "standard_deviation",
        "minimum",
        "maximum",
        "units",
        "notes",
        "source_page"
    ]
]

seasonal_summary.to_csv(
    OUTPUT_FOLDER / "ashtamudi_seasonal_flux_summary.csv",
    index=False
)

print("\nSEASONAL FLUX SUMMARY")
print(seasonal_summary.to_string(index=False))

# ==========================================
# 4. DIURNAL FLUX ANALYSIS
# ==========================================

diurnal = flux[
    flux["period_or_statistic"].str.contains(
        "diurnal",
        case=False,
        na=False
    )
].copy()

diurnal_summary = diurnal[
    [
        "gas",
        "period_or_statistic",
        "value",
        "units",
        "notes",
        "source_page"
    ]
]

diurnal_summary.to_csv(
    OUTPUT_FOLDER / "ashtamudi_diurnal_flux_summary.csv",
    index=False
)

print("\nDIURNAL FLUX SUMMARY")
print(diurnal_summary.to_string(index=False))

# ==========================================
# 5. CONCENTRATION RANGE ANALYSIS
# ==========================================

concentration_summary = concentration[
    [
        "gas",
        "period_or_statistic",
        "minimum",
        "maximum",
        "units",
        "notes",
        "source_page"
    ]
]

concentration_summary.to_csv(
    OUTPUT_FOLDER / "ashtamudi_concentration_summary.csv",
    index=False
)

print("\nDISSOLVED GAS CONCENTRATION RANGES")
print(concentration_summary.to_string(index=False))

# ==========================================
# 6. SEASONAL FLUX CHARTS
# ==========================================

for gas in ["CH4", "N2O"]:

    gas_data = seasonal[
        seasonal["gas"] == gas
    ].copy()

    if gas_data.empty:
        continue

    labels = gas_data["period_or_statistic"].str.replace(
        "_mean", "", regex=False
    )

    plt.figure(figsize=(9, 5))

    plt.bar(
        labels,
        gas_data["value"],
        yerr=gas_data["standard_deviation"],
        capsize=5
    )

    plt.title(f"Ashtamudi Lake - Seasonal {gas} Diffusive Flux")
    plt.xlabel("Season")
    plt.ylabel(gas_data["units"].iloc[0])
    plt.xticks(rotation=15)
    plt.tight_layout()

    chart_file = (
        OUTPUT_FOLDER / f"ashtamudi_{gas.lower()}_seasonal_flux.png"
    )

    plt.savefig(chart_file, dpi=300)
    plt.close()

    print("\nChart saved:", chart_file)

# ==========================================
# 7. SAVE COMPLETE ANALYSIS REPORT
# ==========================================

report = []

report.append("ASHTAMUDI LAKE PUBLISHED DATA ANALYSIS")
report.append("=" * 55)
report.append(f"Source records analysed: {len(df)}")
report.append(f"Flux records: {len(flux)}")
report.append(f"Concentration records: {len(concentration)}")

report.append("\nSCIENTIFIC NOTES:")
report.append(
    "- Published summary statistics, not raw station-level observations."
)
report.append(
    "- CH4 and N2O fluxes represent diffusive air-water exchange."
)
report.append(
    "- Concentrations and fluxes are separate measurements."
)
report.append(
    "- No CO2 measurements are included in this dataset."
)
report.append(
    "- These records are not suitable as direct ML training observations."
)

(OUTPUT_FOLDER / "ashtamudi_analysis_notes.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\n" + "=" * 65)
print("ASHTAMUDI ANALYSIS COMPLETED")
print("=" * 65)

print("\nOutput folder:")
print(OUTPUT_FOLDER)
