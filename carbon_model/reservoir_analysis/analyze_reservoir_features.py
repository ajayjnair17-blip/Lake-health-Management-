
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
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ==========================================
# ECOLAKE - BALBINA FEATURE USEFULNESS
# CO2 AND CH4
# ==========================================

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

DATA_FILE = (
    PROJECT / "datasets" / "Carbon" /
    "model_ready" / "reservoir_co2_model_data.csv"
)

OUTPUT_FOLDER = PROJECT / "carbon_model" / "evaluation"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

FEATURES = [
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
# LOAD AND VALIDATE DATA
# ==========================================

df = pd.read_csv(DATA_FILE)

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

for column in FEATURES + list(TARGETS.values()):
    df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.dropna(subset=["Date"]).copy()

groups = df["Date"].dt.strftime("%Y-%m-%d")

if groups.nunique() < 3:
    raise ValueError("At least 3 sampling dates are required.")

cv = GroupKFold(n_splits=min(5, groups.nunique()))

comparison_results = []
importance_results = []

# ==========================================
# ANALYSE EACH GAS
# ==========================================

for gas, target in TARGETS.items():

    print("\n" + "=" * 65)
    print(f"FEATURE ANALYSIS: {gas}")
    print("=" * 65)

    valid = df[target].notna()
    data = df.loc[valid].copy()

    X = data[FEATURES]
    y = data[target]
    date_groups = data["Date"].dt.strftime("%Y-%m-%d")

    print("Records:", len(data))
    print("Sampling dates:", date_groups.nunique())

    if date_groups.nunique() < 3:
        print("Insufficient dates. Skipping.")
        continue

    for model_name, estimator in MODELS.items():

        fold_number = 0

        for train_idx, test_idx in cv.split(X, y, date_groups):

            fold_number += 1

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

            mae = mean_absolute_error(y_test, predictions)
            rmse = np.sqrt(mean_squared_error(y_test, predictions))
            r2 = r2_score(y_test, predictions) if len(y_test) > 1 else np.nan

            comparison_results.append({
                "gas": gas,
                "model": model_name,
                "fold": fold_number,
                "MAE": mae,
                "RMSE": rmse,
                "R2": r2,
                "test_records": len(test_idx)
            })

            # Feature importance is calculated only for
            # models with learned input relationships.
            if model_name in ["Ridge", "Random Forest", "Extra Trees"]:

                permutation = permutation_importance(
                    pipeline,
                    X_test,
                    y_test,
                    scoring="neg_mean_absolute_error",
                    n_repeats=30,
                    random_state=42
                )

                for feature, mean_imp, std_imp in zip(
                    FEATURES,
                    permutation.importances_mean,
                    permutation.importances_std
                ):

                    importance_results.append({
                        "gas": gas,
                        "model": model_name,
                        "fold": fold_number,
                        "feature": feature,
                        "importance_mean": mean_imp,
                        "importance_std": std_imp
                    })

        print(f"Completed: {model_name}")

# ==========================================
# SAVE RESULTS
# ==========================================

comparison_df = pd.DataFrame(comparison_results)
importance_df = pd.DataFrame(importance_results)

comparison_file = OUTPUT_FOLDER / "balbina_feature_model_comparison.csv"
importance_file = OUTPUT_FOLDER / "balbina_feature_permutation_importance.csv"

comparison_df.to_csv(comparison_file, index=False)
importance_df.to_csv(importance_file, index=False)

print("\n" + "=" * 65)
print("FEATURE ANALYSIS COMPLETED")
print("=" * 65)

if not comparison_df.empty:
    summary = comparison_df.groupby(
        ["gas", "model"]
    )[["MAE", "RMSE", "R2"]].mean()

    print("\nMODEL PERFORMANCE:")
    print(summary.to_string())

if not importance_df.empty:
    summary = importance_df.groupby(
        ["gas", "model", "feature"]
    )["importance_mean"].mean().reset_index()

    summary = summary.sort_values(
        ["gas", "model", "importance_mean"],
        ascending=[True, True, False]
    )

    print("\nFEATURE IMPORTANCE:")
    print(summary.to_string(index=False))

print("\nSaved files:")
print(comparison_file)
print(importance_file)
