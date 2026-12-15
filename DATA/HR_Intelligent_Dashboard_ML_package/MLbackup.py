
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# 1. Charger le dataset
BASE_DIR = Path(__file__).resolve().parent
df = pd.read_csv(BASE_DIR / "hr_attrition_dataset.csv", sep=";")

# Normaliser les textes
df["Attrition"] = df["Attrition"].astype(str).str.strip().str.title()
df["JobLevel"] = df["JobLevel"].astype(str).str.strip().str.lower()

# 2. Distribution des classes
attrition_counts = df["Attrition"].value_counts()
attrition_percentages = df["Attrition"].value_counts(normalize=True) * 100

print("\n===== ATTRITION DISTRIBUTION =====")
print(attrition_counts)

print("\n===== ATTRITION PERCENTAGES =====")
print(attrition_percentages.round(2))

# 3. Visualisation
classes = attrition_counts.reindex(["No", "Yes"], fill_value=0)

plt.figure(figsize=(7, 5))
classes.plot(kind="bar")

plt.title("Employee Attrition Distribution")
plt.xlabel("Attrition")
plt.ylabel("Number of Employees")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()

# 4. Distribution de JobLevel
print("\n===== JOB LEVEL DISTRIBUTION =====")
print(df["JobLevel"].value_counts())

# 5. Répartition de l'attrition selon JobLevel
print("\n===== ATTRITION BY JOB LEVEL (%) =====")

joblevel_attrition = pd.crosstab(
    df["JobLevel"],
    df["Attrition"],
    normalize="index"
) * 100

print(joblevel_attrition.round(2))

# ==========================================
# EDA 2 : ANALYSE DES VARIABLES NUMERIQUES
# ==========================================

# Sélection des variables numériques
numeric_features = [
    "DailyRate",
    "MonthlyIncome",
    "HourlyRate",
    "PerformanceRating",
    "EnvironmentSatisfaction",
    "JobSatisfaction",
    "JobInvolvement",
    "RelationshipSatisfaction",
    "TotalWorkingYears",
    "YearsSinceLastPromotion",
    "NumCompaniesWorked",
    "YearsInCurrentRole"
]

# Statistiques descriptives globales
print("\n===== STATISTICAL DESCRIPTION =====")

print(
    df[numeric_features]
    .describe()
    .round(2)
)

# Comparaison des moyennes selon Attrition
print("\n===== MEAN COMPARISON BY ATTRITION =====")

comparison = df.groupby("Attrition")[numeric_features].mean().T

print(comparison.round(2))

# Comparaison des médianes
print("\n===== MEDIAN COMPARISON BY ATTRITION =====")

median_comparison = df.groupby("Attrition")[numeric_features].median().T

print(median_comparison.round(2))


# ==========================================
# EDA 3 : VISUALISATION DES DISTRIBUTIONS
# ==========================================

import matplotlib.pyplot as plt

features_boxplot = [
    "MonthlyIncome",
    "TotalWorkingYears",
    "YearsInCurrentRole",
    "NumCompaniesWorked",
    "DailyRate",
    "YearsSinceLastPromotion"
]

fig, axes = plt.subplots(2, 3, figsize=(16, 9))

for ax, feature in zip(axes.flat, features_boxplot):

    data = [
        df.loc[df["Attrition"] == "No", feature],
        df.loc[df["Attrition"] == "Yes", feature]
    ]

    # Correction : tick_labels au lieu de labels
    ax.boxplot(data, tick_labels=["No", "Yes"])

    ax.set_title(feature)
    ax.set_xlabel("Attrition")
    ax.set_ylabel(feature)
    ax.grid(axis="y", alpha=0.3)

plt.suptitle(
    "Numerical Features Distribution by Attrition",
    fontsize=15
)

plt.tight_layout()
plt.show()

# ==========================================
# EDA 4 : SPEARMAN CORRELATION MATRIX
# ==========================================

import matplotlib.pyplot as plt
import numpy as np

# Convertir JobLevel en valeur ordinale
df["JobLevel_numeric"] = (
    df["JobLevel"]
    .str.extract(r"(\d+)")
    .astype(int)
)

# Convertir Attrition en variable binaire
# No = 0, Yes = 1
df["Attrition_binary"] = df["Attrition"].map({
    "No": 0,
    "Yes": 1
})

# Features utilisées pour la corrélation
correlation_features = [
    "DailyRate",
    "MonthlyIncome",
    "HourlyRate",
    "PerformanceRating",
    "EnvironmentSatisfaction",
    "JobSatisfaction",
    "JobInvolvement",
    "RelationshipSatisfaction",
    "TotalWorkingYears",
    "YearsSinceLastPromotion",
    "NumCompaniesWorked",
    "YearsInCurrentRole",
    "JobLevel_numeric",
    "Attrition_binary"
]

# Calcul de Spearman
correlation_matrix = df[
    correlation_features
].corr(method="spearman")

print("\n===== SPEARMAN CORRELATION MATRIX =====")
print(correlation_matrix.round(2))

# Visualisation
fig, ax = plt.subplots(figsize=(13, 10))

image = ax.imshow(
    correlation_matrix,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

ax.set_xticks(range(len(correlation_features)))
ax.set_yticks(range(len(correlation_features)))

ax.set_xticklabels(
    correlation_features,
    rotation=90
)

ax.set_yticklabels(correlation_features)

# Afficher les coefficients
for i in range(len(correlation_features)):
    for j in range(len(correlation_features)):
        ax.text(
            j, i,
            f"{correlation_matrix.iloc[i, j]:.2f}",
            ha="center",
            va="center",
            fontsize=7
        )

plt.colorbar(image, ax=ax, label="Spearman correlation")

plt.title("HR Features - Spearman Correlation Matrix")
plt.tight_layout()
plt.show()

# Corrélation avec Attrition
print("\n===== CORRELATION WITH ATTRITION =====")

attrition_correlation = (
    correlation_matrix["Attrition_binary"]
    .drop("Attrition_binary")
    .sort_values(ascending=False)
)

print(attrition_correlation.round(3))

# ==========================================
# PHASE 3 : PREPARATION DU DATASET ML
# ==========================================

from sklearn.model_selection import train_test_split

# 1. Encoder JobLevel
df["JobLevel_numeric"] = (
    df["JobLevel"]
    .astype(str)
    .str.extract(r"(\d+)")[0]
    .astype(int)
)

# 2. Encoder la variable cible
# No = 0 / Yes = 1

y = df["Attrition"].map({
    "No": 0,
    "Yes": 1
})

# Vérification de la cible
if y.isna().any():
    raise ValueError("Valeurs Attrition non reconnues.")

# 3. Sélection des 13 Features

features = [
    "DailyRate",
    "MonthlyIncome",
    "HourlyRate",
    "PerformanceRating",
    "EnvironmentSatisfaction",
    "JobSatisfaction",
    "JobInvolvement",
    "RelationshipSatisfaction",
    "TotalWorkingYears",
    "YearsSinceLastPromotion",
    "NumCompaniesWorked",
    "YearsInCurrentRole",
    "JobLevel_numeric"
]

X = df[features].copy()

# 4. Exclure EmployeeNumber
# Il sert uniquement à identifier les employés.

# 5. Division Training / Testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 6. Afficher les résultats

print("\n===== DATASET SPLIT =====")

print("X Train :", X_train.shape)
print("X Test  :", X_test.shape)

print("\n===== TRAINING DISTRIBUTION =====")
print(y_train.value_counts())

print("\n===== TESTING DISTRIBUTION =====")
print(y_test.value_counts())

print("\n===== TRAINING ATTRITION (%) =====")
print((y_train.value_counts(normalize=True) * 100).round(2))

print("\n===== TESTING ATTRITION (%) =====")
print((y_test.value_counts(normalize=True) * 100).round(2))

# ==========================================
# PHASE 4 : MODEL TRAINING
# ==========================================

import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import GradientBoostingClassifier

from sklearn.utils.class_weight import compute_sample_weight

# ==========================================
# 1. INITIALISATION DES MODELES
# ==========================================

# Logistic Regression
lr_model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=2000,
        random_state=42
    ))
])

# Random Forest
rf_model = RandomForestClassifier(
    n_estimators=300,
    max_depth=8,
    min_samples_leaf=5,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

# Gradient Boosting
gb_model = GradientBoostingClassifier(
    n_estimators=100,
    learning_rate=0.05,
    max_depth=2,
    min_samples_leaf=10,
    random_state=42
)


# =====================================================
# HR INTELLIGENT DASHBOARD
# EMPLOYEE ATTRITION PREDICTION
# PHASES 3 TO 7
# =====================================================

import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    RandomizedSearchCV
)

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.base import clone

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)

from sklearn.utils.class_weight import compute_sample_weight

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)


# =====================================================
# PHASE 3 : PREPARATION DU DATASET
# =====================================================

print("\n========== PHASE 3: DATA PREPARATION ==========")

# Encoder JobLevel
df["JobLevel_numeric"] = (
    df["JobLevel"]
    .astype(str)
    .str.extract(r"(\d+)")[0]
    .astype(int)
)

# Encoder Attrition
y = df["Attrition"].map({
    "No": 0,
    "Yes": 1
})

if y.isna().any():
    raise ValueError("Invalid Attrition values.")

# Les 13 variables explicatives
features = [
    "DailyRate",
    "MonthlyIncome",
    "HourlyRate",
    "PerformanceRating",
    "EnvironmentSatisfaction",
    "JobSatisfaction",
    "JobInvolvement",
    "RelationshipSatisfaction",
    "TotalWorkingYears",
    "YearsSinceLastPromotion",
    "NumCompaniesWorked",
    "YearsInCurrentRole",
    "JobLevel_numeric"
]

X = df[features].copy()

# Train / Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Training / Validation Split
X_subtrain, X_val, y_subtrain, y_val = train_test_split(
    X_train,
    y_train,
    test_size=0.20,
    random_state=42,
    stratify=y_train
)

print("Full dataset:", X.shape)
print("Subtraining:", X_subtrain.shape)
print("Validation:", X_val.shape)
print("Testing:", X_test.shape)


# =====================================================
# PHASE 4 : BASELINE MODELS
# =====================================================

print("\n========== PHASE 4: BASELINE MODELS ==========")

baseline_models = {

    "Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=2000,
            random_state=42
        ))
    ]),

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        max_depth=8,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=2,
        min_samples_leaf=10,
        random_state=42
    )
}


# =====================================================
# PHASE 5 : BASELINE CROSS-VALIDATION
# =====================================================

print("\n========== PHASE 5: BASELINE CROSS VALIDATION ==========")

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

cv_results = []

for name, prototype in baseline_models.items():

    print(f"\nModel: {name}")

    for fold, (train_idx, val_idx) in enumerate(
        cv.split(X_subtrain, y_subtrain),
        start=1
    ):

        model = clone(prototype)

        X_fold_train = X_subtrain.iloc[train_idx]
        X_fold_val = X_subtrain.iloc[val_idx]

        y_fold_train = y_subtrain.iloc[train_idx]
        y_fold_val = y_subtrain.iloc[val_idx]

        if name == "Gradient Boosting":

            weights = compute_sample_weight(
                class_weight="balanced",
                y=y_fold_train
            )

            model.fit(
                X_fold_train,
                y_fold_train,
                sample_weight=weights
            )

        else:
            model.fit(X_fold_train, y_fold_train)

        probabilities = model.predict_proba(
            X_fold_val
        )[:, 1]

        predictions = (
            probabilities >= 0.50
        ).astype(int)

        cv_results.append({
            "Model": name,
            "Fold": fold,
            "Precision": precision_score(
                y_fold_val,
                predictions,
                zero_division=0
            ),
            "Recall": recall_score(
                y_fold_val,
                predictions,
                zero_division=0
            ),
            "F1-Score": f1_score(
                y_fold_val,
                predictions,
                zero_division=0
            ),
            "ROC-AUC": roc_auc_score(
                y_fold_val,
                probabilities
            )
        })

cv_df = pd.DataFrame(cv_results)

cv_summary = cv_df.groupby("Model").agg(
    F1_mean=("F1-Score", "mean"),
    F1_std=("F1-Score", "std"),
    Precision_mean=("Precision", "mean"),
    Recall_mean=("Recall", "mean"),
    ROC_AUC_mean=("ROC-AUC", "mean")
).sort_values("F1_mean", ascending=False)

print("\n===== BASELINE CV SUMMARY =====")
print(cv_summary.round(3))


# =====================================================
# PHASE 6 : HYPERPARAMETER TUNING
# =====================================================

print("\n========== PHASE 6: HYPERPARAMETER TUNING ==========")

tuning_cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# -----------------------------------------------------
# A. RANDOM FOREST
# -----------------------------------------------------

rf = RandomForestClassifier(
    random_state=42,
    n_jobs=1
)

rf_params = {
    "n_estimators": [200, 300, 500, 700],
    "max_depth": [None, 4, 6, 8, 10, 12],
    "min_samples_split": [2, 5, 10, 15],
    "min_samples_leaf": [1, 2, 4, 6, 8],
    "max_features": ["sqrt", "log2", 0.5],
    "class_weight": [
        None,
        "balanced",
        "balanced_subsample"
    ]
}

rf_search = RandomizedSearchCV(
    estimator=rf,
    param_distributions=rf_params,
    n_iter=30,
    scoring="f1",
    cv=tuning_cv,
    random_state=42,
    n_jobs=-1,
    refit=True,
    verbose=1
)

print("\n===== RANDOM FOREST TUNING =====")

rf_search.fit(X_subtrain, y_subtrain)

print("Best RF parameters:")
print(rf_search.best_params_)

print("Best RF CV F1:", round(
    rf_search.best_score_, 3
))


# -----------------------------------------------------
# B. LOGISTIC REGRESSION
# -----------------------------------------------------

lr = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=3000,
        random_state=42
    ))
])

lr_params = {
    "classifier__C": [
        0.01, 0.03, 0.1, 0.3, 1, 3, 10
    ],
    "classifier__class_weight": [
        None,
        "balanced"
    ]
}

lr_search = RandomizedSearchCV(
    estimator=lr,
    param_distributions=lr_params,
    n_iter=14,
    scoring="f1",
    cv=tuning_cv,
    random_state=42,
    n_jobs=-1,
    refit=True,
    verbose=1
)

print("\n===== LOGISTIC REGRESSION TUNING =====")

lr_search.fit(X_subtrain, y_subtrain)

print("Best LR parameters:")
print(lr_search.best_params_)

print("Best LR CV F1:", round(
    lr_search.best_score_, 3
))


# =====================================================
# PHASE 7 : THRESHOLD OPTIMIZATION
# =====================================================

print("\n========== PHASE 7: THRESHOLD OPTIMIZATION ==========")

# Meilleurs modèles obtenus après tuning
candidate_models = {
    "Random Forest": rf_search.best_estimator_,
    "Logistic Regression": lr_search.best_estimator_
}

# Gradient Boosting conservé comme référence
gb_model = clone(baseline_models["Gradient Boosting"])

gb_weights = compute_sample_weight(
    class_weight="balanced",
    y=y_subtrain
)

gb_model.fit(
    X_subtrain,
    y_subtrain,
    sample_weight=gb_weights
)

candidate_models["Gradient Boosting"] = gb_model

# Recherche du meilleur seuil sur validation uniquement
threshold_grid = np.round(
    np.arange(0.20, 0.81, 0.01),
    2
)

best_thresholds = {}
validation_results = []

for name, model in candidate_models.items():

    probabilities = model.predict_proba(X_val)[:, 1]

    best_f1 = -1
    best_precision = 0
    best_recall = 0
    best_threshold = 0.50

    for threshold in threshold_grid:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        precision = precision_score(
            y_val,
            predictions,
            zero_division=0
        )

        recall = recall_score(
            y_val,
            predictions,
            zero_division=0
        )

        f1 = f1_score(
            y_val,
            predictions,
            zero_division=0
        )

        if (f1, precision) > (best_f1, best_precision):

            best_f1 = f1
            best_precision = precision
            best_recall = recall
            best_threshold = threshold

    best_thresholds[name] = best_threshold

    validation_results.append({
        "Model": name,
        "Threshold": best_threshold,
        "Precision": best_precision,
        "Recall": best_recall,
        "F1-Score": best_f1
    })

validation_df = pd.DataFrame(validation_results)

print("\n===== BEST VALIDATION THRESHOLDS =====")
print(validation_df.set_index("Model").round(3))


# =====================================================
# PHASE 8 : FINAL TRAINING AND TEST EVALUATION
# =====================================================

print("\n========== PHASE 8: FINAL EVALUATION ==========")

final_models = {}

for name, model in candidate_models.items():

    final_model = clone(model)

    if name == "Gradient Boosting":

        full_weights = compute_sample_weight(
            class_weight="balanced",
            y=y_train
        )

        final_model.fit(
            X_train,
            y_train,
            sample_weight=full_weights
        )

    else:
        final_model.fit(X_train, y_train)

    final_models[name] = final_model

    print(name, ": final training completed")


final_results = []

for name, model in final_models.items():

    threshold = best_thresholds[name]

    probabilities = model.predict_proba(
        X_test
    )[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    accuracy = accuracy_score(
        y_test, predictions
    )

    auc = roc_auc_score(
        y_test, probabilities
    )

    final_results.append({
        "Model": name,
        "Threshold": threshold,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-Score": f1,
        "ROC-AUC": auc
    })

    print(f"\n===== {name} =====")

    print("Threshold:", threshold)

    print("\nConfusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        target_names=["No", "Yes"],
        zero_division=0
    ))


final_df = pd.DataFrame(final_results)

print("\n===== FINAL MODEL COMPARISON =====")

print(
    final_df
    .set_index("Model")
    .round(3)
)


print("\n========== END OF ML EXPERIMENT ==========")

# =====================================================
# PHASE 9A : LOGISTIC REGRESSION EXPLAINABILITY
# =====================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Recuperer le modele final
lr_final = final_models["Logistic Regression"]

# Recuperer le classificateur dans le Pipeline
lr_classifier = lr_final.named_steps["classifier"]

# Extraire les coefficients
coefficients = lr_classifier.coef_[0]

# Creer un tableau d'interpretation
lr_importance = pd.DataFrame({
    "Feature": features,
    "Coefficient": coefficients,
    "Odds_Ratio": np.exp(coefficients)
})

# Importance absolue pour le classement
lr_importance["Abs_Coefficient"] = (
    lr_importance["Coefficient"].abs()
)

lr_importance = lr_importance.sort_values(
    "Abs_Coefficient",
    ascending=False
)

print("\n===== LOGISTIC REGRESSION EXPLAINABILITY =====")

print(
    lr_importance[
        ["Feature", "Coefficient", "Odds_Ratio"]
    ].round(3)
)

# Visualisation des coefficients signes
plot_data = lr_importance.sort_values("Coefficient")

plt.figure(figsize=(10, 7))

plt.barh(
    plot_data["Feature"],
    plot_data["Coefficient"]
)

plt.axvline(0, color="black", linewidth=0.8)

plt.title("Logistic Regression - Feature Coefficients")
plt.xlabel("Standardized Coefficient")
plt.ylabel("Features")

plt.tight_layout()
plt.show()

# =====================================================
# PHASE 9B : RANDOM FOREST FEATURE IMPORTANCE
# =====================================================

# Recuperer le modele final
rf_final = final_models["Random Forest"]

# Extraire les importances
rf_importance = pd.DataFrame({
    "Feature": features,
    "Importance": rf_final.feature_importances_
})

# Trier les variables
rf_importance = rf_importance.sort_values(
    "Importance",
    ascending=False
)

print("\n===== RANDOM FOREST FEATURE IMPORTANCE =====")

print(rf_importance.round(4))

# Visualisation
plt.figure(figsize=(10, 7))

plt.barh(
    rf_importance["Feature"][::-1],
    rf_importance["Importance"][::-1]
)

plt.title("Random Forest - Feature Importance")
plt.xlabel("Importance Score")
plt.ylabel("Features")

plt.tight_layout()
plt.show()

# =====================================================
# PHASE 10 : FEATURE ABLATION - JOBLEVEL
# =====================================================

from sklearn.model_selection import cross_validate, StratifiedKFold
from sklearn.base import clone

# Deux jeux de variables
X_with_joblevel = X_train.copy()

X_without_joblevel = X_train.drop(
    columns=["JobLevel_numeric"]
)

feature_sets = {
    "With JobLevel": X_with_joblevel,
    "Without JobLevel": X_without_joblevel
}

# Modèles optimisés précédemment
models_to_compare = {
    "Random Forest": rf_search.best_estimator_,
    "Logistic Regression": lr_search.best_estimator_
}

cv_ablation = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scoring = {
    "f1": "f1",
    "precision": "precision",
    "recall": "recall",
    "roc_auc": "roc_auc"
}

ablation_results = []

for model_name, prototype in models_to_compare.items():

    for feature_name, X_features in feature_sets.items():

        scores = cross_validate(
            clone(prototype),
            X_features,
            y_train,
            cv=cv_ablation,
            scoring=scoring,
            n_jobs=-1
        )

        ablation_results.append({
            "Model": model_name,
            "Features": feature_name,
            "F1": scores["test_f1"].mean(),
            "Precision": scores["test_precision"].mean(),
            "Recall": scores["test_recall"].mean(),
            "ROC_AUC": scores["test_roc_auc"].mean()
        })

ablation_df = pd.DataFrame(ablation_results)

print("\n===== JOBLEVEL ABLATION RESULTS =====")

print(
    ablation_df
    .set_index(["Model", "Features"])
    .round(3)
)
