HR INTELLIGENT DASHBOARD - MACHINE LEARNING PACKAGE
===================================================

FILES
-----
config.py
  Shared dataset path, output folders, feature names, data loading and checks.

01_eda_visualisation.py
  EDA: Attrition distribution, JobLevel analysis, descriptive statistics,
  group means/medians, boxplots and Spearman correlation.

02_model_training.py
  Train/test and validation split, baseline cross-validation, RandomizedSearchCV
  for Random Forest and Logistic Regression, Gradient Boosting comparator,
  threshold selection on validation data, final test evaluation and model saving.

03_model_interpretation.py
  Logistic Regression coefficients/odds ratios, Random Forest feature importance,
  permutation importance and JobLevel ablation.

SETUP
-----
1. Extract this package into your existing DATA folder.
2. Keep hr_attrition_dataset.csv in the same folder as config.py.
3. Keep your old ML.py as ML_backup.py; do not delete it yet.
4. Open VS Code terminal in this DATA folder and run:

   python -m pip install -r requirements.txt

RUN ORDER
---------
   python 01_eda_visualisation.py
   python 02_model_training.py
   python 03_model_interpretation.py

The training and interpretation scripts create outputs/figures, outputs/reports,
and outputs/models automatically. Run 02 before 03.

DATA EXPECTATIONS
-----------------
CSV separator: semicolon (;)
Expected data: 1,470 rows and the 15 source columns discussed.
EmployeeNumber is an identifier, not a model feature.
JobLevel text such as "level 2" is converted to numeric 2.
Attrition is encoded as No=0 and Yes=1.

METHODOLOGY NOTES
-----------------
- Hyperparameter tuning is performed using only the subtraining partition.
- Threshold is selected using the separate validation partition.
- Test set is reserved for final evaluation and is not used to select the model.
- The saved selected_model.joblib is selected using validation F1, with validation
  precision as a tie-breaker. It is a research candidate, not a production approval.
- Current attrition-positive performance is modest. Do not use predictions for
  automated employment decisions or to label individual employees as likely to leave.
