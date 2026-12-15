import matplotlib.pyplot as plt
import pandas as pd
from config import load_dataset, FEATURES, FIGURES_DIR, REPORTS_DIR


def main():
    df = load_dataset()
    print("\n===== DATASET OVERVIEW =====")
    print("Shape:", df.shape)
    print("\nMissing values:\n", df.isna().sum())
    print("Duplicate EmployeeNumber:", df["EmployeeNumber"].duplicated().sum())

    # Attrition distribution
    counts = df["Attrition"].value_counts().reindex(["No", "Yes"], fill_value=0)
    distribution = pd.DataFrame({"Count": counts, "Percentage": (counts / counts.sum() * 100).round(2)})
    print("\n===== ATTRITION DISTRIBUTION =====\n", distribution)
    distribution.to_csv(REPORTS_DIR / "attrition_distribution.csv", sep=";", encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(7, 5))
    counts.plot(kind="bar", ax=ax)
    ax.set(title="Employee Attrition Distribution", xlabel="Attrition", ylabel="Number of Employees")
    ax.set_xticklabels(["No", "Yes"], rotation=0)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "01_attrition_distribution.png", dpi=160); plt.show(); plt.close(fig)

    # JobLevel
    level_counts = df["JobLevel"].value_counts().sort_index()
    level_rate = pd.crosstab(df["JobLevel"], df["Attrition"], normalize="index").reindex(columns=["No", "Yes"], fill_value=0) * 100
    print("\n===== JOB LEVEL DISTRIBUTION =====\n", level_counts)
    print("\n===== ATTRITION BY JOB LEVEL (%) =====\n", level_rate.round(2))
    level_counts.to_csv(REPORTS_DIR / "joblevel_distribution.csv", sep=";", encoding="utf-8-sig")
    level_rate.to_csv(REPORTS_DIR / "attrition_by_joblevel.csv", sep=";", encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(8, 5)); level_rate["Yes"].plot(kind="bar", ax=ax)
    ax.set(title="Attrition Rate by Job Level", xlabel="Job Level", ylabel="Attrition (%)")
    ax.tick_params(axis="x", rotation=0); ax.grid(axis="y", alpha=0.25)
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "02_attrition_by_joblevel.png", dpi=160); plt.show(); plt.close(fig)

    # Statistics
    numeric_features = [c for c in FEATURES if c != "JobLevel_numeric"]
    desc = df[numeric_features].describe().T.round(2)
    means = df.groupby("Attrition")[numeric_features].mean().T.round(2)
    medians = df.groupby("Attrition")[numeric_features].median().T.round(2)
    print("\n===== STATISTICAL DESCRIPTION =====\n", desc)
    print("\n===== MEAN COMPARISON =====\n", means)
    print("\n===== MEDIAN COMPARISON =====\n", medians)
    desc.to_csv(REPORTS_DIR / "statistical_description.csv", sep=";", encoding="utf-8-sig")
    means.to_csv(REPORTS_DIR / "mean_comparison_by_attrition.csv", sep=";", encoding="utf-8-sig")
    medians.to_csv(REPORTS_DIR / "median_comparison_by_attrition.csv", sep=";", encoding="utf-8-sig")

    # Boxplots
    box_features = ["MonthlyIncome", "TotalWorkingYears", "YearsInCurrentRole", "NumCompaniesWorked", "DailyRate", "YearsSinceLastPromotion"]
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    for ax, feature in zip(axes.flat, box_features):
        data = [df.loc[df["Attrition"] == label, feature] for label in ["No", "Yes"]]
        ax.boxplot(data); ax.set_xticks([1, 2]); ax.set_xticklabels(["No", "Yes"])
        ax.set(title=feature, xlabel="Attrition", ylabel=feature); ax.grid(axis="y", alpha=0.25)
    fig.suptitle("Numerical Features Distribution by Attrition")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "03_numerical_boxplots.png", dpi=160); plt.show(); plt.close(fig)

    # Spearman
    corr_df = df[FEATURES].copy()
    corr_df["Attrition_binary"] = df["Attrition"].map({"No": 0, "Yes": 1})
    corr = corr_df.corr(method="spearman")
    print("\n===== SPEARMAN CORRELATION MATRIX =====\n", corr.round(3))
    print("\n===== CORRELATION WITH ATTRITION =====\n", corr["Attrition_binary"].drop("Attrition_binary").sort_values().round(3))
    corr.to_csv(REPORTS_DIR / "spearman_correlation.csv", sep=";", encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(13, 10)); image = ax.imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
    ax.set_xticks(range(len(corr.columns))); ax.set_yticks(range(len(corr.index)))
    ax.set_xticklabels(corr.columns, rotation=90); ax.set_yticklabels(corr.index)
    for i in range(len(corr.index)):
        for j in range(len(corr.columns)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7)
    ax.set_title("HR Features - Spearman Correlation Matrix")
    fig.colorbar(image, ax=ax, label="Spearman correlation")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "04_spearman_correlation.png", dpi=160); plt.show(); plt.close(fig)
    print("\nEDA terminée. Figures :", FIGURES_DIR, "Reports :", REPORTS_DIR)


if __name__ == "__main__":
    main()
