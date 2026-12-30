

from pathlib import Path
import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold, cross_validate
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor
)

# ==========================================
# ECOLAKE - RESERVOIR MODEL COMPARISON
# CO2 AND CH4
# ==========================================

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

DATA_FILE = (
    PROJECT
    / "datasets"
    / "Carbon"
    / "model_ready"
    / "reservoir_co2_model_data.csv"
)

OUTPUT_FOLDER = PROJECT / "carbon_model" / "evaluation"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE)

# ==========================================
# 1. PREPARE DATA
# ==========================================

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

numeric_features = [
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
]

for col in numeric_features:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Keep only numerical, non-flux predictor columns.
# Habitat is excluded because its values are entirely missing.
features = numeric_features

targets = {
    "CO2": "Flux_CO2_total",
    "CH4": "Flux_CH4_total"
}

models = {
    "Mean baseline": DummyRegressor(strategy="mean"),

    "Ridge Regression": Ridge(alpha=10),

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
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=100,
        learning_rate=0.03,
        max_depth=2,
        random_state=42
    )
}

results = []

# ==========================================
# 2. COMPARE MODELS
# ==========================================

for gas, target in targets.items():

    print("\n" + "=" * 60)
    print(f"MODEL COMPARISON: {gas}")
    print("=" * 60)

    valid = df[target].notna() & df["Date"].notna()

    data = df.loc[valid].copy()

    X = data[features]
    y = pd.to_numeric(data[target], errors="coerce")
    groups = data["Date"].dt.strftime("%Y-%m-%d")

    # Remove records without a valid target or date.
    valid_rows = y.notna() & groups.notna()
    X = X.loc[valid_rows]
    y = y.loc[valid_rows]
    groups = groups.loc[valid_rows]

    number_of_dates = groups.nunique()

    print("Valid records:", len(y))
    print("Sampling dates:", number_of_dates)

    if number_of_dates < 3:
        print("Not enough sampling dates for grouped validation.")
        continue

    cv = GroupKFold(
        n_splits=min(5, number_of_dates)
    )

    # Imputation and scaling happen separately inside
    # each training fold to prevent preprocessing leakage.
    preprocessing = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    for model_name, estimator in models.items():

        pipeline = Pipeline([
            ("preprocessing", preprocessing),
            ("model", estimator)
        ])

        scores = cross_validate(
            pipeline,
            X,
            y,
            groups=groups,
            cv=cv,
            scoring={
                "mae": "neg_mean_absolute_error",
                "rmse": "neg_root_mean_squared_error",
                "r2": "r2"
            },
            error_score="raise"
        )

        mae = -scores["test_mae"].mean()
        rmse = -scores["test_rmse"].mean()
        r2 = scores["test_r2"].mean()

        print(
            f"{model_name:20s} "
            f"MAE={mae:.3f}  "
            f"RMSE={rmse:.3f}  "
            f"R2={r2:.3f}"
        )

        results.append({
            "gas": gas,
            "model": model_name,
            "records": len(y),
            "sampling_dates": number_of_dates,
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2,
            "unit": "mgC/m2/day"
        })

# ==========================================
# 3. SAVE RESULTS
# ==========================================

results_df = pd.DataFrame(results)

output_file = OUTPUT_FOLDER / "reservoir_algorithm_comparison.csv"

results_df.to_csv(output_file, index=False)

print("\n" + "=" * 60)
print("MODEL COMPARISON COMPLETED")
print("=" * 60)

if not results_df.empty:

    for gas in targets:

        print(f"\n{gas} RESULTS:")

        gas_results = results_df[
            results_df["gas"] == gas
        ].sort_values("MAE")

        print(gas_results.to_string(index=False))

print("\nResults saved to:")
print(output_file)
