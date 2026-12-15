import json
import warnings
import joblib
import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.model_selection import train_test_split, StratifiedKFold, RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, classification_report)

from config import (load_dataset, prepare_xy, FEATURES, RANDOM_STATE, TEST_SIZE,
                    VALIDATION_SIZE, N_SPLITS, MODELS_DIR, REPORTS_DIR)


def fit_model(name, model, X_fit, y_fit):
    if name == "Gradient Boosting":
        model.fit(X_fit, y_fit, sample_weight=compute_sample_weight("balanced", y_fit))
    else:
        model.fit(X_fit, y_fit)
    return model


def select_threshold(y_true, probabilities):
    best = None
    for threshold in np.round(np.arange(0.20, 0.81, 0.01), 2):
        pred = (probabilities >= threshold).astype(int)
        precision = precision_score(y_true, pred, zero_division=0)
        recall = recall_score(y_true, pred, zero_division=0)
        f1 = f1_score(y_true, pred, zero_division=0)
        candidate = (f1, precision, float(threshold), recall)
        if best is None or candidate[:2] > best[:2]:
            best = candidate
    return {"threshold": best[2], "f1": best[0], "precision": best[1], "recall": best[3]}


def baseline_cv(models, X, y):
    cv = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=RANDOM_STATE)
    rows = []
    for name, prototype in models.items():
        print(f"\nBaseline CV: {name}")
        for fold, (tr, va) in enumerate(cv.split(X, y), 1):
            model = clone(prototype)
            Xtr, Xva = X.iloc[tr], X.iloc[va]
            ytr, yva = y.iloc[tr], y.iloc[va]
            fit_model(name, model, Xtr, ytr)
            prob = model.predict_proba(Xva)[:, 1]
            pred = (prob >= 0.50).astype(int)
            rows.append({"Model": name, "Fold": fold,
                         "Precision": precision_score(yva, pred, zero_division=0),
                         "Recall": recall_score(yva, pred, zero_division=0),
                         "F1-Score": f1_score(yva, pred, zero_division=0),
                         "ROC-AUC": roc_auc_score(yva, prob)})
    details = pd.DataFrame(rows)
    summary = details.groupby("Model").agg(
        F1_mean=("F1-Score", "mean"), F1_std=("F1-Score", "std"),
        Precision_mean=("Precision", "mean"), Recall_mean=("Recall", "mean"),
        ROC_AUC_mean=("ROC-AUC", "mean")).sort_values("F1_mean", ascending=False)
    details.to_csv(REPORTS_DIR / "baseline_cross_validation_folds.csv", index=False)
    summary.to_csv(REPORTS_DIR / "baseline_cross_validation_summary.csv")
    return summary


def main():
    warnings.filterwarnings("ignore", category=UserWarning)
    df = load_dataset(); X, y = prepare_xy(df)
    print("\n===== DATASET =====\nX:", X.shape, "\nTarget counts:\n", y.value_counts().sort_index())

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y)
    X_subtrain, X_val, y_subtrain, y_val = train_test_split(
        X_train, y_train, test_size=VALIDATION_SIZE,
        random_state=RANDOM_STATE, stratify=y_train)
    print("\n===== DATA SPLIT =====")
    print("Subtraining:", X_subtrain.shape, "Validation:", X_val.shape, "Testing:", X_test.shape)

    baseline_models = {
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(class_weight="balanced", max_iter=3000, random_state=RANDOM_STATE))]),
        "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=5,
            class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, learning_rate=0.05,
            max_depth=2, min_samples_leaf=10, random_state=RANDOM_STATE),
    }

    print("\n===== BASELINE CROSS-VALIDATION =====")
    baseline_summary = baseline_cv(baseline_models, X_subtrain, y_subtrain)
    print(baseline_summary.round(3))

    # Hyperparameter tuning is limited to subtraining data; validation is reserved for threshold choice.
    tuning_cv = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=RANDOM_STATE)
    rf_params = {
        "n_estimators": [200, 300, 500, 700],
        "max_depth": [None, 4, 6, 8, 10, 12],
        "min_samples_split": [2, 5, 10, 15],
        "min_samples_leaf": [1, 2, 4, 6, 8],
        "max_features": ["sqrt", "log2", 0.5],
        "class_weight": [None, "balanced", "balanced_subsample"],
    }
    lr_params = {
        "classifier__C": [0.01, 0.03, 0.1, 0.3, 1, 3, 10],
        "classifier__class_weight": [None, "balanced"],
    }
    rf_search = RandomizedSearchCV(
        RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=1), rf_params,
        n_iter=30, scoring="f1", cv=tuning_cv, random_state=RANDOM_STATE,
        n_jobs=-1, refit=True, verbose=1)
    lr_pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(max_iter=3000, random_state=RANDOM_STATE))])
    lr_search = RandomizedSearchCV(
        lr_pipeline, lr_params, n_iter=14, scoring="f1", cv=tuning_cv,
        random_state=RANDOM_STATE, n_jobs=-1, refit=True, verbose=1)

    print("\n===== RANDOM FOREST TUNING =====")
    rf_search.fit(X_subtrain, y_subtrain)
    print("Best RF parameters:", rf_search.best_params_)
    print("Best RF CV F1:", round(rf_search.best_score_, 3))
    print("\n===== LOGISTIC REGRESSION TUNING =====")
    lr_search.fit(X_subtrain, y_subtrain)
    print("Best LR parameters:", lr_search.best_params_)
    print("Best LR CV F1:", round(lr_search.best_score_, 3))

    gb_model = clone(baseline_models["Gradient Boosting"])
    fit_model("Gradient Boosting", gb_model, X_subtrain, y_subtrain)
    candidates = {
        "Random Forest": rf_search.best_estimator_,
        "Logistic Regression": lr_search.best_estimator_,
        "Gradient Boosting": gb_model,
    }

    print("\n===== VALIDATION THRESHOLD OPTIMIZATION =====")
    thresholds = {}; validation_rows = []
    for name, model in candidates.items():
        choice = select_threshold(y_val, model.predict_proba(X_val)[:, 1])
        thresholds[name] = choice
        validation_rows.append({"Model": name, "Threshold": choice["threshold"],
                                "Precision": choice["precision"], "Recall": choice["recall"],
                                "F1-Score": choice["f1"]})
    validation_df = pd.DataFrame(validation_rows).set_index("Model")
    print(validation_df.round(3))
    validation_df.to_csv(REPORTS_DIR / "validation_threshold_results.csv")

    # Refit each candidate on all training data; never refit on the test set.
    print("\n===== FINAL TRAINING ON FULL TRAIN SET =====")
    final_models = {}
    for name, prototype in candidates.items():
        model = clone(prototype)
        fit_model(name, model, X_train, y_train)
        final_models[name] = model
        print(name, ": trained")
        joblib.dump(model, MODELS_DIR / f"{name.lower().replace(' ', '_')}.joblib")

    print("\n===== FINAL TEST EVALUATION =====")
    final_rows = []; test_reports = {}
    for name, model in final_models.items():
        threshold = thresholds[name]["threshold"]
        probabilities = model.predict_proba(X_test)[:, 1]
        predictions = (probabilities >= threshold).astype(int)
        metrics = {
            "Accuracy": accuracy_score(y_test, predictions),
            "Precision": precision_score(y_test, predictions, zero_division=0),
            "Recall": recall_score(y_test, predictions, zero_division=0),
            "F1-Score": f1_score(y_test, predictions, zero_division=0),
            "ROC-AUC": roc_auc_score(y_test, probabilities),
        }
        final_rows.append({"Model": name, "Threshold": threshold, **metrics})
        cm = confusion_matrix(y_test, predictions, labels=[0, 1])
        report = classification_report(y_test, predictions, target_names=["No", "Yes"],
                                       output_dict=True, zero_division=0)
        test_reports[name] = {"confusion_matrix": cm.tolist(), "classification_report": report}
        print(f"\n===== {name} | threshold={threshold:.2f} =====")
        print("Confusion Matrix:\n", cm)
        print(classification_report(y_test, predictions, target_names=["No", "Yes"], zero_division=0))

    final_df = pd.DataFrame(final_rows).set_index("Model")
    print("\n===== FINAL MODEL COMPARISON =====\n", final_df.round(3))
    final_df.to_csv(REPORTS_DIR / "final_test_comparison.csv")

    # Select the deployment candidate by validation F1 only (not by test metrics).
    selected_name = max(thresholds, key=lambda n: (thresholds[n]["f1"], thresholds[n]["precision"]))
    joblib.dump(final_models[selected_name], MODELS_DIR / "selected_model.joblib")
    metadata = {
        "selected_model": selected_name,
        "selection_basis": "Highest validation F1; validation precision breaks ties; test metrics are not used for selection.",
        "selected_threshold": thresholds[selected_name]["threshold"],
        "features": FEATURES,
        "target_mapping": {"No": 0, "Yes": 1},
        "random_state": RANDOM_STATE,
        "validation_metrics": thresholds,
        "tuning_best_params": {
            "Random Forest": rf_search.best_params_,
            "Logistic Regression": lr_search.best_params_,
        },
        "test_metrics": {
            row["Model"]: {k: float(v) for k, v in row.items() if k != "Model"}
            for row in final_rows
        },
        "warning": "Research prototype only; not validated for individual employment decisions.",
    }
    with open(REPORTS_DIR / "model_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=4)
    with open(REPORTS_DIR / "test_classification_reports.json", "w", encoding="utf-8") as f:
        json.dump(test_reports, f, ensure_ascii=False, indent=4)

    print("\n===== SAVED MODEL =====")
    print("Validation-selected candidate:", selected_name)
    print("Selected threshold:", thresholds[selected_name]["threshold"])
    print("Models saved to:", MODELS_DIR)
    print("Reports saved to:", REPORTS_DIR)


if __name__ == "__main__":
    main()
