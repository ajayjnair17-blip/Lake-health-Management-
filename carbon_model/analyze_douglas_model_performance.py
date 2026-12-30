
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from pathlib import Path
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# =====================================================
# 1. PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "datasets" / "Carbon" / "Douglas" / "processed"
MODEL_DIR = BASE_DIR / "carbon_model" / "saved_models"
EVALUATION_DIR = BASE_DIR / "carbon_model" / "evaluation"

EVALUATION_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# 2. LOAD DATA
# =====================================================

df = pd.read_csv(DATA_DIR / "douglas_cleaned.csv")

targets = {
    "CO2_diffusion": "random_forest",
    "CH4_diffusion": "extra_trees",
    "CH4_ebullition": "extra_trees"
}

excluded_columns = [
    "StationName",
    "CO2_diffusion",
    "CH4_diffusion",
    "CH4_ebullition"
]

features = [c for c in df.columns if c not in excluded_columns]

importance_results = []

# =====================================================
# 3. FEATURE IMPORTANCE
# =====================================================

print("\nDOUGLAS MODEL PERFORMANCE ANALYSIS")
print("=" * 60)

for target, algorithm in targets.items():

    print("\nTARGET:", target)

    target_df = df[df[target].notna()].copy()

    X = target_df[features]
    y = target_df[target]

    model_file = (
        MODEL_DIR /
        f"douglas_{target.lower()}_{algorithm}.joblib"
    )

    if not model_file.exists():
        print("Model not found:", model_file)
        continue

    model = joblib.load(model_file)

    # Permutation importance on the full data is descriptive,
    # not an independent test of generalisation.
    result = permutation_importance(
        model,
        X,
        y,
        n_repeats=10,
        random_state=42,
        scoring="neg_mean_absolute_error",
        n_jobs=-1
    )

    importance_df = pd.DataFrame({
        "Feature": features,
        "Importance_Mean": result.importances_mean,
        "Importance_Std": result.importances_std,
        "Target": target
    })

    importance_df = importance_df.sort_values(
        "Importance_Mean",
        ascending=False
    )

    importance_results.append(importance_df)

    print("\nTop 10 influential features:")
    print(
        importance_df.head(10).round(5).to_string(index=False)
    )

    # Save feature importance chart
    top_features = importance_df.head(10).sort_values(
        "Importance_Mean"
    )

    plt.figure(figsize=(10, 6))

    plt.barh(
        top_features["Feature"],
        top_features["Importance_Mean"]
    )

    plt.xlabel("Permutation importance (MAE increase)")
    plt.title(f"Feature Importance - {target}")
    plt.tight_layout()

    plt.savefig(
        EVALUATION_DIR / f"{target}_feature_importance.png",
        dpi=300
    )

    plt.close()

    # Prediction comparison on training data is descriptive only.
    # Do not interpret these as independent test metrics.
    predictions = model.predict(X)

    comparison = pd.DataFrame({
        "Actual": y.values,
        "Predicted": predictions
    })

    comparison.to_csv(
        EVALUATION_DIR / f"{target}_training_predictions.csv",
        index=False
    )

    plt.figure(figsize=(7, 6))

    plt.scatter(
        y,
        predictions,
        alpha=0.7
    )

    lower = min(y.min(), predictions.min())
    upper = max(y.max(), predictions.max())

    plt.plot(
        [lower, upper],
        [lower, upper],
        linestyle="--"
    )

    plt.xlabel("Actual flux (mg C/m²/day)")
    plt.ylabel("Predicted flux (mg C/m²/day)")
    plt.title(f"Training Predictions - {target}")
    plt.tight_layout()

    plt.savefig(
        EVALUATION_DIR / f"{target}_actual_vs_predicted.png",
        dpi=300
    )

    plt.close()

# =====================================================
# 4. SAVE FEATURE IMPORTANCE TABLE
# =====================================================

if importance_results:

    all_importance = pd.concat(
        importance_results,
        ignore_index=True
    )

    all_importance.to_csv(
        EVALUATION_DIR / "douglas_feature_importance.csv",
        index=False
    )

# =====================================================
# 5. FINISH
# =====================================================

print("\nANALYSIS COMPLETED")
print("Results saved in:")
print(EVALUATION_DIR)
