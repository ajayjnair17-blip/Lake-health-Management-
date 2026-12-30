
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FOLDER = (
    PROJECT_ROOT
    / "datasets"
    / "Carbon"
    / "model_ready"
)

OUTPUT_FOLDER = (
    PROJECT_ROOT
    / "carbon_model"
    / "evaluation"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Target datasets
# --------------------------------------------------

DATASETS = {
    "CO2": {
        "file": "reservoir_co2_model_data.csv",
        "target": "Flux_CO2_total",
    },
    "CH4": {
        "file": "reservoir_ch4_model_data.csv",
        "target": "Flux_CH4_total",
    },
}


# --------------------------------------------------
# 3. Predictor groups
# --------------------------------------------------

# These predictors exclude all measured gas concentrations.
# They are useful for checking whether the model depends
# heavily on gas concentrations.

CONTEXT_FEATURES = [
    "Latitude",
    "Longitude",
    "Conc_O2_surface",
    "Conc_O2_bottom",
    "T_water_surface",
    "T_water_bottom",
    "Depth_water",
    "Transparency",
]

# Expanded predictors include dissolved CO2 and CH4
# concentrations. Their relationship to flux calculations
# must be considered when interpreting model performance.

EXPANDED_FEATURES = CONTEXT_FEATURES + [
    "Conc_CO2_surface",
    "Conc_CH4_surface",
    "Conc_CO2_bottom",
    "Conc_CH4_bottom",
]


# --------------------------------------------------
# 4. Models
# --------------------------------------------------

def create_models():

    return {
        "Mean Baseline": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", DummyRegressor(strategy="mean")),
        ]),

        "Ridge Regression": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", Ridge(alpha=10)),
        ]),

        "Random Forest": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", RandomForestRegressor(
                n_estimators=300,
                min_samples_leaf=3,
                random_state=42,
                n_jobs=-1,
            )),
        ]),

        "Extra Trees": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", ExtraTreesRegressor(
                n_estimators=300,
                min_samples_leaf=3,
                random_state=42,
                n_jobs=-1,
            )),
        ]),
    }


# --------------------------------------------------
# 5. Evaluate one dataset
# --------------------------------------------------

def evaluate_dataset(gas_name, settings):

    file_path = DATA_FOLDER / settings["file"]
    target = settings["target"]

    print("\n" + "=" * 65)
    print(f"Evaluating reservoir {gas_name} model")
    print("=" * 65)

    if not file_path.exists():
        print(f"Dataset not found: {file_path}")
        return []

    df = pd.read_csv(file_path)

    required_columns = ["Date", target]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        print(f"Missing required columns: {missing}")
        return []

    df = df.dropna(subset=[target, "Date"]).copy()

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df = df.dropna(subset=["Date"]).copy()

    unique_dates = df["Date"].nunique()

    if unique_dates < 2:
        print("Not enough unique dates for grouped validation.")
        return []

    n_splits = min(5, unique_dates)

    print(f"Valid observations: {len(df)}")
    print(f"Unique sampling dates: {unique_dates}")
    print(f"Grouped validation folds: {n_splits}")

    groups = df["Date"].dt.strftime("%Y-%m-%d")

    cv = GroupKFold(n_splits=n_splits)

    feature_groups = {
        "Context only": CONTEXT_FEATURES,
        "Including gas concentrations": EXPANDED_FEATURES,
    }

    results = []

    for feature_group, features in feature_groups.items():

        available_features = [
            feature for feature in features
            if feature in df.columns
        ]

        if not available_features:
            print(f"No available predictors for {feature_group}")
            continue

        X = df[available_features].apply(
            pd.to_numeric,
            errors="coerce"
        )

        y = pd.to_numeric(
            df[target],
            errors="coerce"
        )

        valid = y.notna()

        X = X.loc[valid]
        y = y.loc[valid]
        valid_groups = groups.loc[valid]

        print(f"\nPredictor group: {feature_group}")
        print(f"Features: {available_features}")

        for model_name, model in create_models().items():

            predictions = cross_val_predict(
                model,
                X,
                y,
                groups=valid_groups,
                cv=cv,
                n_jobs=1,
            )

            mae = mean_absolute_error(y, predictions)

            rmse = np.sqrt(
                mean_squared_error(y, predictions)
            )

            r2 = r2_score(y, predictions)

            print(
                f"{model_name}: "
                f"MAE={mae:.3f}, "
                f"RMSE={rmse:.3f}, "
                f"R2={r2:.3f}"
            )

            results.append({
                "Gas": gas_name,
                "Predictor_Group": feature_group,
                "Model": model_name,
                "Observations": len(y),
                "Unique_Dates": unique_dates,
                "CV_Folds": n_splits,
                "Features": ", ".join(available_features),
                "MAE": mae,
                "RMSE": rmse,
                "R2": r2,
            })

    return results


# --------------------------------------------------
# 6. Run evaluation
# --------------------------------------------------

def main():

    all_results = []

    for gas_name, settings in DATASETS.items():

        results = evaluate_dataset(
            gas_name,
            settings
        )

        all_results.extend(results)

    if not all_results:
        print("\nNo evaluation results were generated.")
        return

    results_df = pd.DataFrame(all_results)

    output_file = (
        OUTPUT_FOLDER
        / "reservoir_model_evaluation.csv"
    )

    results_df.to_csv(
        output_file,
        index=False
    )

    print("\n" + "=" * 65)
    print("EVALUATION COMPLETED")
    print("=" * 65)

    print(results_df[
        ["Gas", "Predictor_Group", "Model", "MAE", "RMSE", "R2"]
    ].to_string(index=False))

    print(f"\nResults saved to:\n{output_file}")


if __name__ == "__main__":
    main()
