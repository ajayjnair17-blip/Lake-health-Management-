
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.dummy import DummyRegressor

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# =====================================================
# 1. PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "datasets" / "Carbon" / "Douglas" / "processed"

OUTPUT_DIR = BASE_DIR / "carbon_model" / "evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. LOAD DATA
# =====================================================

df = pd.read_csv(DATA_DIR / "douglas_cleaned.csv")

print("\nDOUGLAS SPATIAL VALIDATION")
print("=" * 60)


# =====================================================
# 3. CREATE SPATIAL BLOCK GROUPS
# =====================================================

# Approximately 1 km blocks in this latitude range.
# This is an exploratory spatial grouping, not a
# verified independent geographic validation design.

block_size = 0.01

df["SpatialBlock"] = (
    np.floor(df["lat_WGS84"] / block_size).astype(int).astype(str)
    + "_"
    + np.floor(df["lon_WGS84"] / block_size).astype(int).astype(str)
)

print("Total observations:", len(df))
print("Unique spatial blocks:", df["SpatialBlock"].nunique())


# =====================================================
# 4. FEATURES AND TARGETS
# =====================================================

targets = [
    "CO2_diffusion",
    "CH4_diffusion",
    "CH4_ebullition"
]

excluded_columns = [
    "StationName",
    "SpatialBlock",
    "CO2_diffusion",
    "CH4_diffusion",
    "CH4_ebullition"
]

feature_columns = [
    col for col in df.columns
    if col not in excluded_columns
]

# Do not use coordinates as predictors here.
# They are used only to create spatial validation groups.
feature_columns = [
    col for col in feature_columns
    if col not in ["lat_WGS84", "lon_WGS84"]
]

numeric_features = [
    col for col in feature_columns
    if pd.api.types.is_numeric_dtype(df[col])
]

categorical_features = [
    col for col in feature_columns
    if col not in numeric_features
]


# =====================================================
# 5. MODELS
# =====================================================

models = {
    "Mean_Baseline": DummyRegressor(strategy="mean"),

    "Random_Forest": RandomForestRegressor(
        n_estimators=300,
        max_depth=4,
        min_samples_leaf=3,
        random_state=42,
        n_jobs=-1
    ),

    "Extra_Trees": ExtraTreesRegressor(
        n_estimators=300,
        max_depth=4,
        min_samples_leaf=3,
        random_state=42,
        n_jobs=-1
    )
}


# =====================================================
# 6. PREPROCESSING
# =====================================================

def build_pipeline(model):

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features)
    ])

    return Pipeline([
        ("preprocessing", preprocessor),
        ("model", model)
    ])


# =====================================================
# 7. SPATIAL GROUP VALIDATION
# =====================================================

results = []

for target in targets:

    print("\n" + "=" * 60)
    print("TARGET:", target)
    print("=" * 60)

    target_df = df[df[target].notna()].copy()

    X = target_df[feature_columns]
    y = target_df[target]

    groups = target_df["SpatialBlock"]

    unique_blocks = groups.nunique()

    print("Records:", len(target_df))
    print("Spatial blocks:", unique_blocks)

    if unique_blocks < 5:
        print("Not enough spatial blocks for five-fold validation.")
        continue

    cv = GroupKFold(n_splits=5)

    for model_name, model in models.items():

        predictions_all = np.full(len(target_df), np.nan)

        fold = 1

        for train_idx, test_idx in cv.split(X, y, groups):

            X_train = X.iloc[train_idx]
            X_test = X.iloc[test_idx]

            y_train = y.iloc[train_idx]

            pipeline = build_pipeline(model)

            pipeline.fit(X_train, y_train)

            predictions = pipeline.predict(X_test)

            predictions_all[test_idx] = predictions

            print(model_name, "Fold", fold, "completed")

            fold += 1

        mae = mean_absolute_error(y, predictions_all)

        rmse = np.sqrt(
            mean_squared_error(y, predictions_all)
        )

        r2 = r2_score(y, predictions_all)

        results.append({
            "Target": target,
            "Model": model_name,
            "Records": len(target_df),
            "Spatial_Blocks": unique_blocks,
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2
        })

        print("\nPerformance:")
        print("MAE:", round(mae, 4))
        print("RMSE:", round(rmse, 4))
        print("R2:", round(r2, 4))


# =====================================================
# 8. SAVE RESULTS
# =====================================================

results_df = pd.DataFrame(results)

output_file = OUTPUT_DIR / "douglas_spatial_validation.csv"

results_df.to_csv(output_file, index=False)

print("\n" + "=" * 60)
print("FINAL SPATIAL VALIDATION RESULTS")
print("=" * 60)

if not results_df.empty:
    print(
        results_df.sort_values(
            ["Target", "MAE"]
        ).round(4).to_string(index=False)
    )

print("\nResults saved to:")
print(output_file)

print("\nSPATIAL VALIDATION COMPLETED")
