
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ==========================================
# ECOLAKE - RESERVOIR FOLD STABILITY
# ==========================================

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

DATA_FILE = (
    PROJECT / "datasets" / "Carbon" /
    "model_ready" / "reservoir_co2_model_data.csv"
)

OUTPUT_FOLDER = PROJECT / "carbon_model" / "evaluation"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

EXPERIMENTS = {
    "CO2": {
        "target": "Flux_CO2_total",
        "features": [
            "Conc_O2_surface",
            "Conc_O2_bottom",
            "T_water_surface",
            "T_water_bottom"
        ]
    },
    "CH4": {
        "target": "Flux_CH4_total",
        "features": [
            "Conc_CH4_surface",
            "T_water_surface",
            "Conc_O2_surface"
        ]
    }
}

MODELS = {
    "Mean baseline": DummyRegressor(strategy="mean"),
    "Ridge": Ridge(alpha=10)
}

# ==========================================
# LOAD DATA
# ==========================================

df = pd.read_csv(DATA_FILE)

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

results = []

# ==========================================
# FOLD-BY-FOLD EVALUATION
# ==========================================

for gas, settings in EXPERIMENTS.items():

    target = settings["target"]
    features = settings["features"]

    print("\n" + "=" * 65)
    print(f"FOLD STABILITY: {gas}")
    print("=" * 65)

    data = df.copy()

    data[target] = pd.to_numeric(
        data[target], errors="coerce"
    )

    for feature in features:
        data[feature] = pd.to_numeric(
            data[feature], errors="coerce"
        )

    data = data.dropna(subset=["Date", target])

    X = data[features]
    y = data[target]

    groups = data["Date"].dt.strftime("%Y-%m-%d")

    if groups.nunique() < 3:
        print("Not enough sampling dates.")
        continue

    cv = GroupKFold(
        n_splits=min(5, groups.nunique())
    )

    for model_name, estimator in MODELS.items():

        fold_number = 0

        for train_idx, test_idx in cv.split(X, y, groups):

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

            mae = mean_absolute_error(
                y_test, predictions
            )

            rmse = np.sqrt(
                mean_squared_error(y_test, predictions)
            )

            r2 = (
                r2_score(y_test, predictions)
                if len(y_test) > 1 else np.nan
            )

            test_dates = sorted(
                groups.iloc[test_idx].unique()
            )

            results.append({
                "gas": gas,
                "model": model_name,
                "fold": fold_number,
                "test_dates": ";".join(test_dates),
                "test_records": len(test_idx),
                "MAE": mae,
                "RMSE": rmse,
                "R2": r2
            })

            print(
                f"{model_name:15s} "
                f"Fold={fold_number} "
                f"MAE={mae:.3f} "
                f"RMSE={rmse:.3f} "
                f"R2={r2:.3f}"
            )

# ==========================================
# SAVE FOLD RESULTS
# ==========================================

results_df = pd.DataFrame(results)

output_file = (
    OUTPUT_FOLDER /
    "balbina_fold_stability_results.csv"
)

results_df.to_csv(output_file, index=False)

print("\n" + "=" * 65)
print("FOLD STABILITY ANALYSIS COMPLETED")
print("=" * 65)

if not results_df.empty:

    summary = results_df.groupby(
        ["gas", "model"]
    ).agg(
        mean_MAE=("MAE", "mean"),
        std_MAE=("MAE", "std"),
        mean_RMSE=("RMSE", "mean"),
        std_RMSE=("RMSE", "std"),
        mean_R2=("R2", "mean"),
        std_R2=("R2", "std")
    )

    print("\nFOLD STABILITY SUMMARY:")
    print(summary.to_string())

print("\nResults saved to:")
print(output_file)
