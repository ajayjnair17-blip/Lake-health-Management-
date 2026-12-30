
from pathlib import Path
import pandas as pd
import numpy as np
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import KFold, cross_validate
from sklearn.metrics import make_scorer, mean_absolute_error, mean_squared_error, r2_score

# ==========================================
# ECOLAKE - RESERVOIR CARBON MODELS
# Separate CO2 and CH4 prediction
# ==========================================

PROJECT = Path(r"C:\Lake_Ecosystem_Project")

DATA_FOLDER = PROJECT / "datasets" / "Carbon" / "model_ready"
MODEL_FOLDER = PROJECT / "carbon_model" / "saved_models"
MODEL_FOLDER.mkdir(parents=True, exist_ok=True)

DATA_FILE = DATA_FOLDER / "reservoir_co2_model_data.csv"

df = pd.read_csv(DATA_FILE)

# Features available without using other flux measurements.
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

# Use only documented predictor columns and target.
for col in FEATURES + list(TARGETS.values()):
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Habitat is categorical; encode it using one-hot encoding.
if "Habitat" in df.columns:
    habitat = pd.get_dummies(
        df["Habitat"].fillna("Unknown"),
        prefix="Habitat",
        dtype=int
    )
    X = pd.concat([df[FEATURES], habitat], axis=1)
else:
    X = df[FEATURES].copy()

# Remove completely empty predictor columns.
X = X.dropna(axis=1, how="all")

# Cross-validation configuration.
cv = KFold(n_splits=5, shuffle=True, random_state=42)

results = []

for gas, target in TARGETS.items():

    print("\n" + "=" * 55)
    print(f"TRAINING {gas} RESERVOIR MODEL")
    print("=" * 55)

    y = df[target]

    valid = y.notna()
    X_gas = X.loc[valid].copy()
    y_gas = y.loc[valid].copy()

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("regressor", RandomForestRegressor(
            n_estimators=200,
            max_depth=3,
            min_samples_leaf=3,
            random_state=42
        ))
    ])

    scoring = {
        "mae": "neg_mean_absolute_error",
        "rmse": "neg_root_mean_squared_error",
        "r2": "r2"
    }

    scores = cross_validate(
        model,
        X_gas,
        y_gas,
        cv=cv,
        scoring=scoring
    )

    print("Records:", len(y_gas))
    print("Mean CV MAE:", round(-scores["test_mae"].mean(), 3))
    print("Mean CV RMSE:", round(-scores["test_rmse"].mean(), 3))
    print("Mean CV R2:", round(scores["test_r2"].mean(), 3))

    # Fit final model on all available reservoir records.
    model.fit(X_gas, y_gas)

    model_path = MODEL_FOLDER / f"reservoir_{gas.lower()}_model.joblib"
    joblib.dump({
        "model": model,
        "features": list(X_gas.columns),
        "target": target,
        "unit": "mgC/m2/day",
        "gas": gas
    }, model_path)

    print("Saved model:", model_path)

    results.append({
        "gas": gas,
        "records": len(y_gas),
        "unit": "mgC/m2/day",
        "cv_mae": -scores["test_mae"].mean(),
        "cv_rmse": -scores["test_rmse"].mean(),
        "cv_r2": scores["test_r2"].mean()
    })

results_df = pd.DataFrame(results)
results_df.to_csv(
    MODEL_FOLDER / "reservoir_model_evaluation.csv",
    index=False
)

print("\n" + "=" * 55)
print("RESERVOIR MODEL TRAINING COMPLETED")
print("=" * 55)
print(results_df.to_string(index=False))
print("\nModels saved in:", MODEL_FOLDER)
