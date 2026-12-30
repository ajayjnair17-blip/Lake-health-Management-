
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.model_selection import GroupKFold
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

from sklearn.dummy import DummyRegressor, DummyClassifier
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    RandomForestClassifier
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score
)


# =====================================================
# 1. PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    BASE_DIR / "datasets" / "Carbon" / "Douglas" / "processed"
)

MODEL_DIR = BASE_DIR / "carbon_model" / "saved_models"

EVALUATION_DIR = BASE_DIR / "carbon_model" / "evaluation"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
EVALUATION_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. LOAD CLEANED DATA
# =====================================================

df = pd.read_csv(DATA_DIR / "douglas_cleaned.csv")

print("\nDOUGLAS CARBON MODEL TRAINING")
print("=" * 60)

print("Original records:", len(df))
print("Unique stations:", df["StationName"].nunique())


# =====================================================
# 3. DEFINE TARGETS AND PREDICTORS
# =====================================================

targets = [
    "CO2_diffusion",
    "CH4_diffusion",
    "CH4_ebullition"
]

# Carbon flux targets and station identifiers are excluded
# from the predictors to prevent data leakage.

excluded_columns = [
    "StationName",
    "CO2_diffusion",
    "CH4_diffusion",
    "CH4_ebullition"
]

feature_columns = [
    column for column in df.columns
    if column not in excluded_columns
]

numeric_features = [
    column for column in feature_columns
    if pd.api.types.is_numeric_dtype(df[column])
]

categorical_features = [
    column for column in feature_columns
    if column not in numeric_features
]

print("\nNumeric predictors:", len(numeric_features))
print("Categorical predictors:", categorical_features)


# =====================================================
# 4. ORIGINAL REGRESSION ALGORITHMS
# =====================================================

algorithms = {
    "Mean_Baseline": DummyRegressor(strategy="mean"),

    "Ridge": Ridge(alpha=10),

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
# 5. PREPROCESSING PIPELINE
# =====================================================

def create_pipeline(model):

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessing = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features)
    ])

    return Pipeline([
        ("preprocessing", preprocessing),
        ("model", model)
    ])


# =====================================================
# 6. ORIGINAL GROUPED REGRESSION
#    CO2 DIFFUSION, CH4 DIFFUSION, CH4 EBULLITION
# =====================================================

all_results = []
all_predictions = []

for target in targets:

    print("\n" + "=" * 60)
    print("ORIGINAL REGRESSION TARGET:", target)
    print("=" * 60)

    target_df = df[df[target].notna()].copy()

    X = target_df[feature_columns]
    y = target_df[target]

    groups = target_df["StationName"].astype(str)

    unique_groups = groups.nunique()

    if unique_groups < 5:
        print("Not enough unique stations for 5-fold validation.")
        continue

    cv = GroupKFold(n_splits=5)

    print("Available records:", len(target_df))
    print("Unique stations:", unique_groups)

    for algorithm_name, algorithm in algorithms.items():

        oof_predictions = np.full(len(target_df), np.nan)

        fold_number = 1

        for train_index, test_index in cv.split(X, y, groups):

            X_train = X.iloc[train_index]
            X_test = X.iloc[test_index]

            y_train = y.iloc[train_index]

            model = create_pipeline(algorithm)

            model.fit(X_train, y_train)

            predictions = model.predict(X_test)

            oof_predictions[test_index] = predictions

            print(
                algorithm_name,
                "- Fold",
                fold_number,
                "completed"
            )

            fold_number += 1

        mae = mean_absolute_error(y, oof_predictions)

        rmse = np.sqrt(
            mean_squared_error(y, oof_predictions)
        )

        r2 = r2_score(y, oof_predictions)

        all_results.append({
            "Target": target,
            "Algorithm": algorithm_name,
            "Records": len(target_df),
            "Unique_Stations": unique_groups,
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2
        })

        print("\nPerformance:")
        print("MAE:", round(mae, 4))
        print("RMSE:", round(rmse, 4))
        print("R2:", round(r2, 4))

        prediction_df = pd.DataFrame({
            "StationName": groups.values,
            "Actual": y.values,
            "Predicted": oof_predictions,
            "Target": target,
            "Algorithm": algorithm_name
        })

        all_predictions.append(prediction_df)

        # Final model trained on all available records.
        # This is not an independent test model.

        final_model = create_pipeline(algorithm)

        final_model.fit(X, y)

        model_filename = (
            f"douglas_{target.lower()}_"
            f"{algorithm_name.lower()}.joblib"
        )

        joblib.dump(
            final_model,
            MODEL_DIR / model_filename
        )

        print("Saved:", model_filename)


# =====================================================
# 7. TWO-PART CH4 EBULLITION MODEL
# =====================================================

print("\n" + "=" * 60)
print("TWO-PART CH4 EBULLITION MODELLING")
print("=" * 60)

# Missing measurements are unknown.
# They must not be interpreted as zero ebullition.

ebullition_df = df[
    df["CH4_ebullition"].notna()
].copy()

# Stage 1:
# 0 = zero observed ebullition
# 1 = positive observed ebullition

ebullition_df["Ebullition_Occurred"] = (
    ebullition_df["CH4_ebullition"] > 0
).astype(int)

print("\nAvailable ebullition records:", len(ebullition_df))

print(
    "Unique stations:",
    ebullition_df["StationName"].nunique()
)

print("\nOccurrence distribution:")
print(
    ebullition_df["Ebullition_Occurred"].value_counts()
    .rename(index={0: "Zero observed", 1: "Positive observed"})
)

print("\nMissing ebullition measurements excluded:", df[
    "CH4_ebullition"
].isna().sum())


# =====================================================
# 8. STAGE 1: OCCURRENCE CLASSIFICATION
# =====================================================

classification_df = ebullition_df.copy()

X_class = classification_df[feature_columns]

y_class = classification_df["Ebullition_Occurred"]

groups_class = classification_df["StationName"].astype(str)

classification_algorithms = {

    "Prior_Baseline": DummyClassifier(
        strategy="prior"
    ),

    "Logistic_Regression": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ),

    "Random_Forest_Classifier": RandomForestClassifier(
        n_estimators=300,
        max_depth=4,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
}

classification_results = []

classification_predictions = []

cv_class = GroupKFold(n_splits=5)

for algorithm_name, algorithm in classification_algorithms.items():

    print("\nClassification algorithm:", algorithm_name)

    oof_probability = np.full(len(classification_df), np.nan)

    oof_prediction = np.full(len(classification_df), -1)

    fold_number = 1

    for train_index, test_index in cv_class.split(
        X_class,
        y_class,
        groups_class
    ):

        X_train = X_class.iloc[train_index]
        X_test = X_class.iloc[test_index]

        y_train = y_class.iloc[train_index]

        model = create_pipeline(algorithm)

        model.fit(X_train, y_train)

        probabilities = model.predict_proba(X_test)[:, 1]

        predictions = (probabilities >= 0.5).astype(int)

        oof_probability[test_index] = probabilities

        oof_prediction[test_index] = predictions

        print("Fold", fold_number, "completed")

        fold_number += 1

    accuracy = accuracy_score(y_class, oof_prediction)

    balanced_accuracy = balanced_accuracy_score(
        y_class,
        oof_prediction
    )

    precision = precision_score(
        y_class,
        oof_prediction,
        zero_division=0
    )

    recall = recall_score(
        y_class,
        oof_prediction,
        zero_division=0
    )

    f1 = f1_score(
        y_class,
        oof_prediction,
        zero_division=0
    )

    if y_class.nunique() == 2:

        roc_auc = roc_auc_score(
            y_class,
            oof_probability
        )

        pr_auc = average_precision_score(
            y_class,
            oof_probability
        )

    else:

        roc_auc = np.nan
        pr_auc = np.nan

    classification_results.append({
        "Algorithm": algorithm_name,
        "Records": len(classification_df),
        "Zero_Observed": int((y_class == 0).sum()),
        "Positive_Observed": int((y_class == 1).sum()),
        "Accuracy": accuracy,
        "Balanced_Accuracy": balanced_accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "ROC_AUC": roc_auc,
        "PR_AUC": pr_auc
    })

    prediction_df = pd.DataFrame({
        "StationName": groups_class.values,
        "Actual_Occurrence": y_class.values,
        "Predicted_Occurrence": oof_prediction,
        "Predicted_Probability": oof_probability,
        "Algorithm": algorithm_name
    })

    classification_predictions.append(prediction_df)

    print("Accuracy:", round(accuracy, 4))
    print("Balanced accuracy:", round(balanced_accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1:", round(f1, 4))
    print("ROC AUC:", round(roc_auc, 4))
    print("PR AUC:", round(pr_auc, 4))


# =====================================================
# 9. STAGE 2: POSITIVE FLUX REGRESSION
# =====================================================

print("\n" + "=" * 60)
print("STAGE 2: POSITIVE CH4 EBULLITION REGRESSION")
print("=" * 60)

positive_df = ebullition_df[
    ebullition_df["CH4_ebullition"] > 0
].copy()

X_positive = positive_df[feature_columns]

y_positive = positive_df["CH4_ebullition"]

groups_positive = positive_df["StationName"].astype(str)

print("Positive flux records:", len(positive_df))

print(
    "Unique stations:",
    groups_positive.nunique()
)

positive_regression_results = []

positive_regression_predictions = []

cv_positive = GroupKFold(n_splits=5)

for algorithm_name, algorithm in algorithms.items():

    print("\nPositive regression algorithm:", algorithm_name)

    oof_predictions = np.full(len(positive_df), np.nan)

    fold_number = 1

    for train_index, test_index in cv_positive.split(
        X_positive,
        y_positive,
        groups_positive
    ):

        X_train = X_positive.iloc[train_index]
        X_test = X_positive.iloc[test_index]

        y_train = y_positive.iloc[train_index]

        model = create_pipeline(algorithm)

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        # Ebullition magnitude cannot be negative.
        predictions = np.maximum(predictions, 0)

        oof_predictions[test_index] = predictions

        print("Fold", fold_number, "completed")

        fold_number += 1

    mae = mean_absolute_error(
        y_positive,
        oof_predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_positive,
            oof_predictions
        )
    )

    r2 = r2_score(
        y_positive,
        oof_predictions
    )

    positive_regression_results.append({
        "Algorithm": algorithm_name,
        "Records": len(positive_df),
        "Unique_Stations": groups_positive.nunique(),
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    })

    prediction_df = pd.DataFrame({
        "StationName": groups_positive.values,
        "Actual_Positive_Flux": y_positive.values,
        "Predicted_Positive_Flux": oof_predictions,
        "Algorithm": algorithm_name
    })

    positive_regression_predictions.append(prediction_df)

    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))


# =====================================================
# 9A. NESTED GROUPED VALIDATION OF COMPLETE TWO-PART MODEL
# =====================================================

print("\n" + "=" * 60)
print("COMPLETE TWO-PART EBULLITION MODEL EVALUATION")
print("=" * 60)

# Candidate models for inner model selection.
# Selection takes place only inside each outer training fold.

outer_df = ebullition_df.copy()

X_outer = outer_df[feature_columns]
y_outer = outer_df["CH4_ebullition"]
groups_outer = outer_df["StationName"].astype(str)

classifier_candidates = {
    "Prior_Baseline": DummyClassifier(strategy="prior"),

    "Logistic_Regression": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ),

    "Random_Forest_Classifier": RandomForestClassifier(
        n_estimators=300,
        max_depth=4,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
}

regressor_candidates = {
    "Mean_Baseline": DummyRegressor(strategy="mean"),

    "Ridge": Ridge(alpha=10),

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

outer_cv = GroupKFold(n_splits=5)

combined_oof = np.full(len(outer_df), np.nan)
single_stage_oof = np.full(len(outer_df), np.nan)
mean_baseline_oof = np.full(len(outer_df), np.nan)

nested_fold_results = []

for outer_fold, (train_idx, test_idx) in enumerate(
    outer_cv.split(X_outer, y_outer, groups_outer),
    start=1
):

    print("\nOuter fold:", outer_fold)

    train_df = outer_df.iloc[train_idx].copy()
    test_df = outer_df.iloc[test_idx].copy()

    X_train = train_df[feature_columns]
    X_test = test_df[feature_columns]

    y_train = train_df["CH4_ebullition"]
    y_test = test_df["CH4_ebullition"]

    train_groups = train_df["StationName"].astype(str)

    # ---------------------------------------------
    # Inner selection: occurrence classifier
    # ---------------------------------------------

    y_occurrence_train = (y_train > 0).astype(int)

    inner_cv = GroupKFold(n_splits=4)

    classifier_scores = {}

    for name, candidate in classifier_candidates.items():

        inner_probabilities = np.full(len(train_df), np.nan)

        for inner_train_idx, inner_valid_idx in inner_cv.split(
            X_train,
            y_occurrence_train,
            train_groups
        ):

            inner_model = create_pipeline(candidate)

            inner_model.fit(
                X_train.iloc[inner_train_idx],
                y_occurrence_train.iloc[inner_train_idx]
            )

            inner_probabilities[inner_valid_idx] = (
                inner_model.predict_proba(
                    X_train.iloc[inner_valid_idx]
                )[:, 1]
            )

        inner_predictions = (
            inner_probabilities >= 0.5
        ).astype(int)

        classifier_scores[name] = balanced_accuracy_score(
            y_occurrence_train,
            inner_predictions
        )

    selected_classifier_name = max(
        classifier_scores,
        key=classifier_scores.get
    )

    # ---------------------------------------------
    # Inner selection: positive-flux regressor
    # ---------------------------------------------

    positive_train_mask = y_train > 0

    X_positive_train = X_train.loc[positive_train_mask]

    y_positive_train = y_train.loc[positive_train_mask]

    positive_groups_train = train_groups.loc[positive_train_mask]

    regressor_scores = {}

    for name, candidate in regressor_candidates.items():

        inner_predictions = np.full(
            len(X_positive_train),
            np.nan
        )

        for inner_train_idx, inner_valid_idx in inner_cv.split(
            X_positive_train,
            y_positive_train,
            positive_groups_train
        ):

            inner_model = create_pipeline(candidate)

            inner_model.fit(
                X_positive_train.iloc[inner_train_idx],
                y_positive_train.iloc[inner_train_idx]
            )

            inner_predictions[inner_valid_idx] = inner_model.predict(
                X_positive_train.iloc[inner_valid_idx]
            )

        inner_predictions = np.maximum(inner_predictions, 0)

        regressor_scores[name] = mean_absolute_error(
            y_positive_train,
            inner_predictions
        )

    selected_regressor_name = min(
        regressor_scores,
        key=regressor_scores.get
    )

    print("Selected classifier:", selected_classifier_name)
    print("Selected positive regressor:", selected_regressor_name)

    # ---------------------------------------------
    # Fit selected models on complete outer training
    # ---------------------------------------------

    occurrence_model = create_pipeline(
        classifier_candidates[selected_classifier_name]
    )

    occurrence_model.fit(
        X_train,
        y_occurrence_train
    )

    positive_model = create_pipeline(
        regressor_candidates[selected_regressor_name]
    )

    positive_model.fit(
        X_positive_train,
        y_positive_train
    )

    # Probability of positive observed ebullition
    occurrence_probability = occurrence_model.predict_proba(
        X_test
    )[:, 1]

    # Predicted positive flux magnitude
    positive_flux_prediction = np.maximum(
        positive_model.predict(X_test),
        0
    )

    # Complete two-part prediction
    combined_prediction = (
        occurrence_probability * positive_flux_prediction
    )

    combined_oof[test_idx] = combined_prediction

    # ---------------------------------------------
    # Single-stage Extra Trees comparison
    # ---------------------------------------------

    single_stage_model = create_pipeline(
        ExtraTreesRegressor(
            n_estimators=300,
            max_depth=4,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        )
    )

    single_stage_model.fit(X_train, y_train)

    single_stage_prediction = np.maximum(
        single_stage_model.predict(X_test),
        0
    )

    single_stage_oof[test_idx] = single_stage_prediction

    # ---------------------------------------------
    # Mean baseline comparison
    # ---------------------------------------------

    mean_prediction = np.full(
        len(test_df),
        y_train.mean()
    )

    mean_baseline_oof[test_idx] = mean_prediction

    nested_fold_results.append({
        "Outer_Fold": outer_fold,
        "Classifier": selected_classifier_name,
        "Positive_Regressor": selected_regressor_name,
        "Training_Records": len(train_df),
        "Testing_Records": len(test_df)
    })


# =====================================================
# 9B. COMPLETE MODEL PERFORMANCE
# =====================================================

comparison_predictions = {
    "Two_Part_Model": combined_oof,
    "Single_Stage_Extra_Trees": single_stage_oof,
    "Mean_Baseline": mean_baseline_oof
}

complete_model_results = []

for model_name, predictions in comparison_predictions.items():

    mae = mean_absolute_error(y_outer, predictions)

    rmse = np.sqrt(
        mean_squared_error(y_outer, predictions)
    )

    r2 = r2_score(y_outer, predictions)

    complete_model_results.append({
        "Model": model_name,
        "Records": len(y_outer),
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    })

    print("\nModel:", model_name)
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))


# Save complete-model comparison

complete_model_results_df = pd.DataFrame(
    complete_model_results
)

complete_model_results_df.to_csv(
    EVALUATION_DIR / "douglas_ebullition_complete_model_comparison.csv",
    index=False
)

# Save nested fold model selections

pd.DataFrame(nested_fold_results).to_csv(
    EVALUATION_DIR / "douglas_ebullition_nested_fold_selections.csv",
    index=False
)

# Save combined out-of-fold predictions

complete_predictions_df = pd.DataFrame({
    "StationName": groups_outer.values,
    "Actual_CH4_Ebullition": y_outer.values,
    "Two_Part_Prediction": combined_oof,
    "Single_Stage_Extra_Trees": single_stage_oof,
    "Mean_Baseline": mean_baseline_oof
})

complete_predictions_df.to_csv(
    EVALUATION_DIR / "douglas_ebullition_complete_oof_predictions.csv",
    index=False
)

print("\nComplete two-part evaluation files saved.")


# =====================================================
# 10. SELECT MODELS AND TRAIN FINAL TWO-PART MODEL
# =====================================================

classification_results_df = pd.DataFrame(
    classification_results
)

positive_results_df = pd.DataFrame(
    positive_regression_results
)

# Select classifier using balanced accuracy.
# This selection is exploratory and uses the same CV
# results used for reporting.

best_classifier_name = (
    classification_results_df
    .sort_values(
        ["Balanced_Accuracy", "ROC_AUC"],
        ascending=False
    )
    .iloc[0]["Algorithm"]
)

# Select positive-flux regressor using MAE.

best_regressor_name = (
    positive_results_df
    .sort_values("MAE")
    .iloc[0]["Algorithm"]
)

print("\nSelected occurrence classifier:", best_classifier_name)

print("Selected positive regressor:", best_regressor_name)

final_classifier = create_pipeline(
    classification_algorithms[best_classifier_name]
)

final_regressor = create_pipeline(
    algorithms[best_regressor_name]
)

final_classifier.fit(
    X_class,
    y_class
)

final_regressor.fit(
    X_positive,
    y_positive
)

two_part_model = {
    "classifier": final_classifier,
    "regressor": final_regressor,
    "feature_columns": feature_columns,
    "target": "CH4_ebullition",
    "occurrence_rule": "CH4_ebullition > 0",
    "positive_flux_unit": "mg C m^-2 day^-1",
    "classifier_name": best_classifier_name,
    "regressor_name": best_regressor_name,
    "validation": "5-fold GroupKFold by StationName"
}

two_part_model_path = (
    MODEL_DIR / "douglas_ch4_ebullition_two_part.joblib"
)

joblib.dump(
    two_part_model,
    two_part_model_path
)

print("\nSaved two-part model:")
print(two_part_model_path)


# =====================================================
# 11. SAVE ORIGINAL MODEL RESULTS
# =====================================================

results_df = pd.DataFrame(all_results)

results_df.to_csv(
    EVALUATION_DIR / "douglas_model_comparison.csv",
    index=False
)

predictions_df = pd.concat(
    all_predictions,
    ignore_index=True
)

predictions_df.to_csv(
    EVALUATION_DIR / "douglas_oof_predictions.csv",
    index=False
)


# =====================================================
# 12. SAVE TWO-PART MODEL EVALUATION RESULTS
# =====================================================

classification_results_df.to_csv(
    EVALUATION_DIR / "douglas_ebullition_occurrence_results.csv",
    index=False
)

classification_predictions_df = pd.concat(
    classification_predictions,
    ignore_index=True
)

classification_predictions_df.to_csv(
    EVALUATION_DIR / "douglas_ebullition_occurrence_oof.csv",
    index=False
)

positive_results_df.to_csv(
    EVALUATION_DIR / "douglas_ebullition_positive_regression_results.csv",
    index=False
)

positive_predictions_df = pd.concat(
    positive_regression_predictions,
    ignore_index=True
)

positive_predictions_df.to_csv(
    EVALUATION_DIR / "douglas_ebullition_positive_regression_oof.csv",
    index=False
)


# =====================================================
# 13. DISPLAY FINAL RESULTS
# =====================================================

print("\n" + "=" * 60)
print("ORIGINAL DOUGLAS MODEL COMPARISON")
print("=" * 60)

print(
    results_df.sort_values(
        ["Target", "MAE"]
    ).round(4).to_string(index=False)
)

print("\n" + "=" * 60)
print("EBULLITION OCCURRENCE CLASSIFICATION")
print("=" * 60)

print(
    classification_results_df.round(4).to_string(index=False)
)

print("\n" + "=" * 60)
print("POSITIVE EBULLITION FLUX REGRESSION")
print("=" * 60)

print(
    positive_results_df.sort_values(
        "MAE"
    ).round(4).to_string(index=False)
)

print("\nMODEL DIRECTORY:")
print(MODEL_DIR)

print("\nEVALUATION DIRECTORY:")
print(EVALUATION_DIR)
print("\nDOUGLAS MODEL TRAINING COMPLETED")
