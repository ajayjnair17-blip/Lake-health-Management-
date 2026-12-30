
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ==========================================
# ECOLAKE - REDUCED FEATURE EXPERIMENT
# BALBINA CO2 AND CH4
# ==========================================

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

DATA_FILE = (
    PROJECT / "datasets" / "Carbon" /
    "model_ready" / "reservoir_co2_model_data.csv"
)

OUTPUT_FOLDER = PROJECT / "carbon_model" / "evaluation"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ==========================================
# FEATURE GROUPS
# ==========================================

FEATURE_GROUPS = {
    "All 10 features": [
        "Conc_CO2_surface",
        "Conc_CH4_surface",
        "Conc_CO2_bottom",
        "Conc_CH4_bottom",
        "Conc_O2_surface",
        "Conc_O2_bottom",
        "T_water_surface",
        "T_water_bottom",
        "Depth_water",
        "Transparency"
    ],

    "Oxygen and temperature": [
        "Conc_O2_surface",
        "Conc_O2_bottom",
        "T_water_surface",
        "T_water_bottom"
    ],

    "Oxygen only": [
        "Conc_O2_surface",
        "Conc_O2_bottom"
    ],

    "Gas concentrations": [
        "Conc_CO2_surface",
        "Conc_CH4_surface",
        "Conc_CO2_bottom",
        "Conc_CH4_bottom"
    ],

    "CH4 focused": [
        "Conc_CH4_surface",
        "T_water_surface",
        "Conc_O2_surface"
    ],

    "CO2 focused": [
        "Conc_O2_surface",
        "Conc_O2_bottom",
        "T_water_surface",
        "T_water_bottom"
    ],

    "Temperature and depth": [
        "T_water_surface",
        "T_water_bottom",
        "Depth_water"
    ]
}

TARGETS = {
    "CO2": "Flux_CO2_total",
    "CH4": "Flux_CH4_total"
}

MODELS = {
    "Mean baseline": DummyRegressor(strategy="mean"),
    "Ridge": Ridge(alpha=10),
    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=3,
        min_samples_leaf=3,
        random_state=42
    ),
    "Extra Trees": ExtraTreesRegressor(
        n_estimators=200,
        max_depth=3,
        min_samples_leaf=3,
        random_state=42
    )
}

# ==========================================
# LOAD DATA
# ==========================================

df = pd.read_csv(DATA_FILE)

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

all_features = sorted({
    feature
    for group in FEATURE_GROUPS.values()
    for feature in group
})

for column in all_features + list(TARGETS.values()):
    df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.dropna(subset=["Date"]).copy()

results = []

# ==========================================
# RUN EXPERIMENTS
# ==========================================

for gas, target in TARGETS.items():

    print("\n" + "=" * 65)
    print(f"REDUCED FEATURE EXPERIMENT: {gas}")
    print("=" * 65)

    data = df.loc[df[target].notna()].copy()

    y = data[target]
    groups = data["Date"].dt.strftime("%Y-%m-%d")

    print("Records:", len(data))
    print("Sampling dates:", groups.nunique())

    if groups.nunique() < 3:
        print("Not enough sampling dates.")
        continue

    cv = GroupKFold(n_splits=min(5, groups.nunique()))

    for group_name, features in FEATURE_GROUPS.items():

        X = data[features]

        for model_name, estimator in MODELS.items():

            fold_results = []

            for train_idx, test_idx in cv.split(X, y, groups):

                X_train = X.iloc[train_idx]
                X_test = X.iloc[test_idx]

                y_train = y.iloc[train_idx]
                y_test = y.iloc[test_idx]

                pipeline = Pipeline([
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                    ("model", estimator)
                ])

                pipeline.fit(X_train, y_train)

                predictions = pipeline.predict(X_test)

                fold_results.append({
                    "MAE": mean_absolute_error(y_test, predictions),
                    "RMSE": np.sqrt(
                        mean_squared_error(y_test, predictions)
                    ),
                    "R2": (
                        r2_score(y_test, predictions)
                        if len(y_test) > 1 else np.nan
                    )
                })

            fold_df = pd.DataFrame(fold_results)

            results.append({
                "gas": gas,
                "feature_group": group_name,
                "model": model_name,
                "number_of_features": len(features),
                "features": "; ".join(features),
                "MAE": fold_df["MAE"].mean(),
                "RMSE": fold_df["RMSE"].mean(),
                "R2": fold_df["R2"].mean()
            })

        print("Completed feature group:", group_name)

# ==========================================
# SAVE RESULTS
# ==========================================

results_df = pd.DataFrame(results)

output_file = (
    OUTPUT_FOLDER / "balbina_reduced_feature_comparison.csv"
)

results_df.to_csv(output_file, index=False)

print("\n" + "=" * 65)
print("REDUCED FEATURE EXPERIMENT COMPLETED")
print("=" * 65)

if not results_df.empty:

    for gas in TARGETS:

        print(f"\n{gas} BEST RESULTS BY MAE:")

        gas_results = results_df[
            results_df["gas"] == gas
        ].sort_values("MAE")

        print(
            gas_results[
                ["feature_group", "model", "MAE", "RMSE", "R2"]
            ].to_string(index=False)
        )

print("\nResults saved to:")
print(output_file)
