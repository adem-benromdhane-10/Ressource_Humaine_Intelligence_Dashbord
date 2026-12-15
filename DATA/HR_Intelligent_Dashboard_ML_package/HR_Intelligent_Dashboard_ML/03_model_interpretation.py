import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.inspection import permutation_importance
from sklearn.base import clone

from config import (load_dataset, prepare_xy, FEATURES, RANDOM_STATE, TEST_SIZE,
                    MODELS_DIR, REPORTS_DIR, FIGURES_DIR)


def main():
    df = load_dataset(); X, y = prepare_xy(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y)
    X_subtrain, X_val, y_subtrain, y_val = train_test_split(
        X_train, y_train, test_size=0.20, random_state=RANDOM_STATE, stratify=y_train)

    lr_path = MODELS_DIR / "logistic_regression.joblib"
    rf_path = MODELS_DIR / "random_forest.joblib"
    if not lr_path.exists() or not rf_path.exists():
        raise FileNotFoundError("Modèles absents. Exécute d'abord 02_model_training.py.")
    lr_model = joblib.load(lr_path)
    rf_model = joblib.load(rf_path)

    # Logistic Regression: standardized coefficients and odds ratios.
    classifier = lr_model.named_steps["classifier"]
    coefficients = classifier.coef_[0]
    lr_table = pd.DataFrame({
        "Feature": FEATURES,
        "Coefficient": coefficients,
        "Odds_Ratio_per_Standard_Deviation": np.exp(coefficients),
    })
    lr_table["Abs_Coefficient"] = lr_table["Coefficient"].abs()
    lr_table = lr_table.sort_values("Abs_Coefficient", ascending=False)
    print("\n===== LOGISTIC REGRESSION EXPLAINABILITY =====")
    print(lr_table[["Feature", "Coefficient", "Odds_Ratio_per_Standard_Deviation"]].round(3).to_string(index=False))
    lr_table.to_csv(REPORTS_DIR / "logistic_regression_coefficients.csv", index=False, sep=";", encoding="utf-8-sig")

    plot_lr = lr_table.sort_values("Coefficient")
    fig, ax = plt.subplots(figsize=(10, 7)); ax.barh(plot_lr["Feature"], plot_lr["Coefficient"])
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set(title="Logistic Regression - Standardized Coefficients", xlabel="Coefficient")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "05_logistic_regression_coefficients.png", dpi=160); plt.show(); plt.close(fig)

    # Random Forest impurity-based feature importance.
    rf_table = pd.DataFrame({"Feature": FEATURES, "Importance": rf_model.feature_importances_}).sort_values("Importance", ascending=False)
    print("\n===== RANDOM FOREST FEATURE IMPORTANCE =====\n", rf_table.round(4).to_string(index=False))
    rf_table.to_csv(REPORTS_DIR / "random_forest_feature_importance.csv", index=False, sep=";", encoding="utf-8-sig")
    plot_rf = rf_table.sort_values("Importance")
    fig, ax = plt.subplots(figsize=(10, 7)); ax.barh(plot_rf["Feature"], plot_rf["Importance"])
    ax.set(title="Random Forest - Impurity-Based Feature Importance", xlabel="Importance")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "06_random_forest_feature_importance.png", dpi=160); plt.show(); plt.close(fig)

    # Permutation importance on validation data; explanatory only, not used to tune/select.
    permutation_tables = []
    for name, model in {"Logistic Regression": lr_model, "Random Forest": rf_model}.items():
        result = permutation_importance(model, X_val, y_val, scoring="roc_auc",
                                        n_repeats=20, random_state=RANDOM_STATE, n_jobs=-1)
        table = pd.DataFrame({"Feature": FEATURES, "Importance_Mean": result.importances_mean,
                              "Importance_Std": result.importances_std, "Model": name})
        table = table.sort_values("Importance_Mean", ascending=False)
        print(f"\n===== {name} PERMUTATION IMPORTANCE (VALIDATION) =====\n",
              table[["Feature", "Importance_Mean", "Importance_Std"]].round(4).to_string(index=False))
        permutation_tables.append(table)
    pd.concat(permutation_tables, ignore_index=True).to_csv(
        REPORTS_DIR / "permutation_importance_validation.csv", index=False, sep=";", encoding="utf-8-sig")

    # JobLevel ablation: same tuned hyperparameters, 5-fold CV, with/without JobLevel.
    print("\n===== JOBLEVEL ABLATION RESULTS =====")
    feature_sets = {
        "With JobLevel": X_train.copy(),
        "Without JobLevel": X_train.drop(columns=["JobLevel_numeric"]),
    }
    models = {"Random Forest": rf_model, "Logistic Regression": lr_model}
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    scoring = {"f1": "f1", "precision": "precision", "recall": "recall", "roc_auc": "roc_auc"}
    rows = []
    for model_name, prototype in models.items():
        for feature_label, X_features in feature_sets.items():
            scores = cross_validate(clone(prototype), X_features, y_train,
                                    cv=cv, scoring=scoring, n_jobs=-1)
            rows.append({"Model": model_name, "Features": feature_label,
                         "F1": scores["test_f1"].mean(),
                         "Precision": scores["test_precision"].mean(),
                         "Recall": scores["test_recall"].mean(),
                         "ROC_AUC": scores["test_roc_auc"].mean()})
    ablation = pd.DataFrame(rows)
    print(ablation.set_index(["Model", "Features"]).round(3))
    ablation.to_csv(REPORTS_DIR / "joblevel_ablation_results.csv", index=False, sep=";", encoding="utf-8-sig")

    # Display selected candidate and threshold metadata saved by training script.
    metadata_path = REPORTS_DIR / "model_metadata.json"
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        print("\nValidation-selected candidate:", metadata.get("selected_model"))
        print("Selected threshold:", metadata.get("selected_threshold"))

    print("\nInterpretability complete. See outputs/reports and outputs/figures.")


if __name__ == "__main__":
    main()
