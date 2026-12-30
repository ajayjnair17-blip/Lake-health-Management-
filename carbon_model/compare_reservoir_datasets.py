
import pandas as pd
from pathlib import Path

# =====================================================
# 1. PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CARBON_DIR = BASE_DIR / "datasets" / "Carbon"

BALBINA_FILE = CARBON_DIR / "processed" / "reservoir_cleaned.csv"
DOUGLAS_FILE = CARBON_DIR / "Douglas" / "processed" / "douglas_cleaned.csv"

OUTPUT_DIR = BASE_DIR / "carbon_model" / "evaluation"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. LOAD DATASETS
# =====================================================

print("\nRESERVOIR SCIENTIFIC COMPATIBILITY ASSESSMENT")
print("=" * 70)

if not BALBINA_FILE.exists():
    raise FileNotFoundError(BALBINA_FILE)

if not DOUGLAS_FILE.exists():
    raise FileNotFoundError(DOUGLAS_FILE)

balbina = pd.read_csv(BALBINA_FILE)
douglas = pd.read_csv(DOUGLAS_FILE)

print("\nBALBINA")
print("Records:", len(balbina))
print("Columns:", len(balbina.columns))

print("\nDOUGLAS")
print("Records:", len(douglas))
print("Columns:", len(douglas.columns))


# =====================================================
# 3. CARBON TARGET COMPATIBILITY
# =====================================================

target_mapping = [
    {
        "Carbon_Target": "CO2 diffusion",
        "Balbina_Column": "Flux_CO2_diffusive",
        "Douglas_Column": "CO2_diffusion",
        "Balbina_Unit": "mg C/m2/day",
        "Douglas_Unit": "mg C/m2/day",
        "Compatibility": "Potentially comparable",
        "Notes": "Verify flux calculation and measurement protocols."
    },
    {
        "Carbon_Target": "CH4 diffusion",
        "Balbina_Column": "Flux_CH4_diffusive",
        "Douglas_Column": "CH4_diffusion",
        "Balbina_Unit": "mg C/m2/day",
        "Douglas_Unit": "mg C/m2/day",
        "Compatibility": "Potentially comparable",
        "Notes": "Verify flux calculation and measurement protocols."
    },
    {
        "Carbon_Target": "CH4 ebullition",
        "Balbina_Column": "Flux_CH4_funnel",
        "Douglas_Column": "CH4_ebullition",
        "Balbina_Unit": "mg C/m2/day",
        "Douglas_Unit": "mg C/m2/day",
        "Compatibility": "Requires methodology verification",
        "Notes": "Verify funnel and ebullition measurement equivalence."
    },
    {
        "Carbon_Target": "CO2 total flux",
        "Balbina_Column": "Flux_CO2_total",
        "Douglas_Column": None,
        "Balbina_Unit": "mg C/m2/day",
        "Douglas_Unit": "Not available",
        "Compatibility": "Not directly comparable",
        "Notes": "Douglas CO2 diffusion is not total CO2 flux."
    },
    {
        "Carbon_Target": "CH4 total flux",
        "Balbina_Column": "Flux_CH4_total",
        "Douglas_Column": None,
        "Balbina_Unit": "mg C/m2/day",
        "Douglas_Unit": "Not available",
        "Compatibility": "Not directly comparable",
        "Notes": "Do not assume diffusion plus ebullition equals comparable total flux."
    }
]

target_results = []

for item in target_mapping:

    b_col = item["Balbina_Column"]
    d_col = item["Douglas_Column"]

    b_exists = b_col in balbina.columns
    d_exists = d_col is not None and d_col in douglas.columns

    b_values = (
        pd.to_numeric(balbina[b_col], errors="coerce").dropna()
        if b_exists else pd.Series(dtype=float)
    )

    d_values = (
        pd.to_numeric(douglas[d_col], errors="coerce").dropna()
        if d_exists else pd.Series(dtype=float)
    )

    result = item.copy()

    result.update({
        "Balbina_Column_Available": b_exists,
        "Douglas_Column_Available": d_exists,
        "Balbina_Valid_Records": len(b_values),
        "Douglas_Valid_Records": len(d_values),
        "Balbina_Missing": len(balbina) - len(b_values),
        "Douglas_Missing": len(douglas) - len(d_values)
    })

    for prefix, values in [
        ("Balbina", b_values),
        ("Douglas", d_values)
    ]:
        result[f"{prefix}_Minimum"] = values.min() if len(values) else None
        result[f"{prefix}_Maximum"] = values.max() if len(values) else None
        result[f"{prefix}_Mean"] = values.mean() if len(values) else None
        result[f"{prefix}_Median"] = values.median() if len(values) else None
        result[f"{prefix}_Standard_Deviation"] = (
            values.std() if len(values) > 1 else None
        )

    target_results.append(result)

target_df = pd.DataFrame(target_results)

target_df.to_csv(
    OUTPUT_DIR / "reservoir_target_compatibility.csv",
    index=False
)

print("\n1. CARBON TARGET COMPARISON")
print(target_df[
    [
        "Carbon_Target",
        "Balbina_Valid_Records",
        "Douglas_Valid_Records",
        "Compatibility"
    ]
].to_string(index=False))


# =====================================================
# 4. ENVIRONMENTAL PREDICTOR COMPATIBILITY
# =====================================================

predictor_mapping = [
    {
        "Environmental_Variable": "Surface dissolved oxygen",
        "Balbina_Column": "Conc_O2_surface",
        "Douglas_Column": "surface_DO_mgL",
        "Balbina_Unit": "mg/L - verify source",
        "Douglas_Unit": "mg/L"
    },
    {
        "Environmental_Variable": "Bottom dissolved oxygen",
        "Balbina_Column": "Conc_O2_bottom",
        "Douglas_Column": "bottom_DO_mgL",
        "Balbina_Unit": "mg/L - verify source",
        "Douglas_Unit": "mg/L"
    },
    {
        "Environmental_Variable": "Surface temperature",
        "Balbina_Column": "T_water_surface",
        "Douglas_Column": "surface_Temperature_degC",
        "Balbina_Unit": "degrees C - verify source",
        "Douglas_Unit": "degrees C"
    },
    {
        "Environmental_Variable": "Bottom temperature",
        "Balbina_Column": "T_water_bottom",
        "Douglas_Column": "bottom_Temperature_degC",
        "Balbina_Unit": "degrees C - verify source",
        "Douglas_Unit": "degrees C"
    },
    {
        "Environmental_Variable": "Water depth",
        "Balbina_Column": "Depth_water",
        "Douglas_Column": "StationWaterDepth_m",
        "Balbina_Unit": "m - verify source",
        "Douglas_Unit": "m"
    }
]

predictor_results = []

for item in predictor_mapping:

    b_col = item["Balbina_Column"]
    d_col = item["Douglas_Column"]

    b_exists = b_col in balbina.columns
    d_exists = d_col in douglas.columns

    result = item.copy()

    result.update({
        "Balbina_Column_Available": b_exists,
        "Douglas_Column_Available": d_exists,
        "Balbina_Valid_Records": (
            int(balbina[b_col].notna().sum()) if b_exists else 0
        ),
        "Douglas_Valid_Records": (
            int(douglas[d_col].notna().sum()) if d_exists else 0
        ),
        "Compatibility": (
            "Potentially compatible - verify definitions"
            if b_exists and d_exists
            else "Column unavailable"
        )
    })

    predictor_results.append(result)

predictor_df = pd.DataFrame(predictor_results)

predictor_df.to_csv(
    OUTPUT_DIR / "reservoir_predictor_compatibility.csv",
    index=False
)

predictor_df[
    [
        "Environmental_Variable",
        "Balbina_Valid_Records",
        "Douglas_Valid_Records",
        "Compatibility"
    ]
].to_csv(
    OUTPUT_DIR / "reservoir_predictor_availability.csv",
    index=False
)

print("\n2. ENVIRONMENTAL PREDICTORS")
print(predictor_df[
    ["Environmental_Variable", "Compatibility"]
].to_string(index=False))


# =====================================================
# 5. DATASET STRUCTURE AND SAMPLING
# =====================================================

balbina_dates = pd.to_datetime(
    balbina["Date"], errors="coerce"
).dropna()

if len(balbina_dates):
    balbina_period = (
        str(balbina_dates.min().date())
        + " to "
        + str(balbina_dates.max().date())
    )
    balbina_unique_dates = balbina_dates.nunique()
else:
    balbina_period = "Unavailable"
    balbina_unique_dates = 0

douglas_station_count = douglas["StationName"].nunique()

structure_df = pd.DataFrame([
    {
        "Dataset": "Balbina",
        "Records": len(balbina),
        "Columns": len(balbina.columns),
        "Sampling_Type": "Repeated reservoir sampling",
        "Temporal_Coverage": balbina_period,
        "Unique_Sampling_Dates": balbina_unique_dates,
        "Unique_Stations": "Not available"
    },
    {
        "Dataset": "Douglas",
        "Records": len(douglas),
        "Columns": len(douglas.columns),
        "Sampling_Type": "Spatial reservoir survey",
        "Temporal_Coverage": "Single survey - July/August 2024",
        "Unique_Sampling_Dates": "Single survey",
        "Unique_Stations": douglas_station_count
    }
])

structure_df.to_csv(
    OUTPUT_DIR / "reservoir_dataset_structure.csv",
    index=False
)


# =====================================================
# 6. MISSING VALUE ASSESSMENT
# =====================================================

missing_records = []

for dataset_name, df in [
    ("Balbina", balbina),
    ("Douglas", douglas)
]:

    for column in df.columns:

        missing = int(df[column].isna().sum())

        missing_records.append({
            "Dataset": dataset_name,
            "Variable": column,
            "Total_Records": len(df),
            "Valid_Records": len(df) - missing,
            "Missing_Records": missing,
            "Missing_Percentage": round(
                (missing / len(df)) * 100, 2
            ) if len(df) else 0
        })

missing_df = pd.DataFrame(missing_records)

missing_df.to_csv(
    OUTPUT_DIR / "reservoir_missing_value_assessment.csv",
    index=False
)

print("\n3. MISSING VALUE SUMMARY")

for dataset_name in ["Balbina", "Douglas"]:

    subset = missing_df[
        missing_df["Dataset"] == dataset_name
    ]

    print(
        dataset_name,
        "- variables with missing values:",
        int((subset["Missing_Records"] > 0).sum())
    )


# =====================================================
# 7. REPEATED STATION ASSESSMENT
# =====================================================

station_counts = douglas["StationName"].value_counts()

repeated_stations = station_counts[
    station_counts > 1
]

duplicate_summary = pd.DataFrame([
    {
        "Total_Records": len(douglas),
        "Unique_Stations": douglas_station_count,
        "Repeated_Station_Names": len(repeated_stations),
        "Repeated_Station_Records": int(
            repeated_stations.sum()
        ),
        "Repeated_Station_List": "; ".join(
            repeated_stations.index.astype(str)
        ) if len(repeated_stations) else "None",
        "Action": (
            "Keep repeated station records together during grouped validation."
        )
    }
])

duplicate_summary.to_csv(
    OUTPUT_DIR / "reservoir_repeated_station_assessment.csv",
    index=False
)


# =====================================================
# 8. DEPTH STRATA
# =====================================================

depth_summary = (
    douglas["DepthStrata"]
    .value_counts(dropna=False)
    .rename_axis("Depth_Stratum")
    .reset_index(name="Record_Count")
)

depth_summary.to_csv(
    OUTPUT_DIR / "douglas_depth_strata_summary.csv",
    index=False
)


# =====================================================
# 9. CONSOLIDATED SCIENTIFIC ASSESSMENT
# =====================================================

report_path = OUTPUT_DIR / "reservoir_scientific_assessment.txt"

with open(report_path, "w", encoding="utf-8") as report:

    report.write("RESERVOIR SCIENTIFIC DATA ASSESSMENT\n")
    report.write("=" * 70 + "\n\n")

    report.write("1. DATASET OVERVIEW\n")
    report.write("-" * 70 + "\n")
    report.write(f"Balbina records: {len(balbina)}\n")
    report.write(f"Balbina columns: {len(balbina.columns)}\n")
    report.write(f"Balbina sampling period: {balbina_period}\n")
    report.write(f"Balbina unique dates: {balbina_unique_dates}\n\n")

    report.write(f"Douglas records: {len(douglas)}\n")
    report.write(f"Douglas columns: {len(douglas.columns)}\n")
    report.write(f"Douglas unique stations: {douglas_station_count}\n\n")

    report.write("2. CARBON TARGET COMPARISON\n")
    report.write("-" * 70 + "\n")

    for _, row in target_df.iterrows():

        report.write(f"\n{row['Carbon_Target']}\n")
        report.write(
            f"Balbina valid: {row['Balbina_Valid_Records']}\n"
        )
        report.write(
            f"Douglas valid: {row['Douglas_Valid_Records']}\n"
        )
        report.write(
            f"Balbina mean: {row['Balbina_Mean']}\n"
        )
        report.write(
            f"Douglas mean: {row['Douglas_Mean']}\n"
        )
        report.write(
            f"Assessment: {row['Compatibility']}\n"
        )
        report.write(f"Notes: {row['Notes']}\n")

    report.write("\n\n3. PREDICTOR COMPATIBILITY\n")
    report.write("-" * 70 + "\n")

    for _, row in predictor_df.iterrows():
        report.write(
            f"{row['Environmental_Variable']}: "
            f"{row['Compatibility']}\n"
        )

    report.write("\n\n4. MISSING DATA\n")
    report.write("-" * 70 + "\n")

    for dataset_name in ["Balbina", "Douglas"]:

        subset = missing_df[
            (missing_df["Dataset"] == dataset_name)
            & (missing_df["Missing_Records"] > 0)
        ]

        report.write(f"\n{dataset_name}\n")

        if subset.empty:
            report.write("No missing values found.\n")
        else:
            for _, row in subset.iterrows():
                report.write(
                    f"{row['Variable']}: "
                    f"{row['Missing_Records']} missing\n"
                )

    report.write("\n\n5. DOUGLAS STATION ASSESSMENT\n")
    report.write("-" * 70 + "\n")
    report.write(f"Unique stations: {douglas_station_count}\n")
    report.write(
        f"Repeated station names: {len(repeated_stations)}\n"
    )

    for station, count in repeated_stations.items():
        report.write(f"{station}: {count} records\n")

    report.write(
        "Repeated records must remain in the same validation group.\n"
    )

    report.write("\n\n6. DEPTH STRATA\n")
    report.write("-" * 70 + "\n")

    for _, row in depth_summary.iterrows():
        report.write(
            f"{row['Depth_Stratum']}: "
            f"{row['Record_Count']} records\n"
        )

    report.write("\n\n7. SCIENTIFIC LIMITATIONS\n")
    report.write("-" * 70 + "\n")
    report.write(
        "- Matching units do not establish matching measurement methods.\n"
    )
    report.write(
        "- CO2 flux distributions differ substantially between datasets.\n"
    )
    report.write(
        "- CH4 diffusion distributions differ substantially.\n"
    )
    report.write(
        "- CH4 ebullition distributions are highly different and skewed.\n"
    )
    report.write(
        "- Balbina and Douglas sampling designs are different.\n"
    )
    report.write(
        "- Douglas missing ebullition values must not be treated as zero.\n"
    )
    report.write(
        "- Do not automatically remove repeated station records.\n"
    )
    report.write(
        "- Do not combine total and pathway-specific flux measurements.\n"
    )
    report.write(
        "- These reservoir datasets are not validated for Kerala lakes.\n"
    )

    report.write("\n\n8. RECOMMENDED MODELLING STRATEGY\n")
    report.write("-" * 70 + "\n")
    report.write(
        "1. Evaluate Balbina and Douglas models separately first.\n"
    )
    report.write(
        "2. Use grouped validation for Douglas station records.\n"
    )
    report.write(
        "3. Use date-aware validation for Balbina.\n"
    )
    report.write(
        "4. Impute missing predictors inside training folds only.\n"
    )
    report.write(
        "5. Compare all models against appropriate baselines.\n"
    )
    report.write(
        "6. Require independent Kerala carbon-flux observations "
        "before claiming Kerala-specific validation.\n"
    )

    report.write("\n\nFINAL CONCLUSION\n")
    report.write("=" * 70 + "\n")
    report.write(
        "The datasets contain useful exploratory carbon-flux "
        "observations, but their sampling designs and observed "
        "distributions differ. Separate modelling is recommended "
        "until measurement compatibility is established.\n"
    )


# =====================================================
# 10. FINAL SUMMARY
# =====================================================

print("\n" + "=" * 70)
print("SCIENTIFIC ASSESSMENT COMPLETED")
print("=" * 70)

print("\nGenerated reports:")

files = [
    "reservoir_target_compatibility.csv",
    "reservoir_predictor_compatibility.csv",
    "reservoir_predictor_availability.csv",
    "reservoir_dataset_structure.csv",
    "reservoir_missing_value_assessment.csv",
    "reservoir_repeated_station_assessment.csv",
    "douglas_depth_strata_summary.csv",
    "reservoir_scientific_assessment.txt"
]

for index, filename in enumerate(files, start=1):
    print(f"{index}. {filename}")

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\nNo datasets were merged.")
print("No machine learning models were trained.")
print("No original observations were modified.")
