# Feature Selection Using Genetic Algorithms to Train Decision Trees and XGBoost

A Genetic Algorithm (GA) searches for a small subset of health indicators that predicts diabetes or prediabetes with a Decision Tree (DT) or XGBoost classifier. Each GA-selected model is compared with the same tuned classifier trained on all 21 features.

**Main result:** both classifiers selected the same 4 features (`HighBP`, `GenHlth`, `Age`, `BMI`), an 80.95% reduction, with a small drop in test performance.

## Results (test set)

| Model        | Features | Accuracy | Precision | Recall | F1     | ROC-AUC |
| ------------ | -------- | -------- | --------- | ------ | ------ | ------- |
| DT baseline  | 21       | 0.7383   | 0.7211    | 0.7909 | 0.7544 | 0.8101  |
| DT + GA      | 4        | 0.7347   | 0.7214    | 0.7789 | 0.7490 | 0.8061  |
| XGB baseline | 21       | 0.7504   | 0.7324    | 0.8017 | 0.7655 | 0.8250  |
| XGB + GA     | 4        | 0.7390   | 0.7213    | 0.7927 | 0.7553 | 0.8101  |

The final notebook cell also compares runtime and computational cost of the four models: training time, prediction time, GA search time, model size and number of tree nodes.

## Dataset

[Diabetes Health Indicators Dataset](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) (CDC BRFSS 2015), file `diabetes_binary_5050split_health_indicators_BRFSS2015.csv`.

- 70,692 records, 21 features, binary target `Diabetes_binary`, no missing values
- 1,635 duplicates removed, leaving 69,057 records
- Stratified 80/20 train/test split and stratified 3-fold CV, seed 42

## Method

1. EDA and preprocessing.
2. Classifier tuning. DT: literature baseline, grid search, Optuna. XGBoost: default, Optuna, randomized search.
3. GA with three fitness functions: **A** = CV accuracy, **B** = `0.9 × accuracy + 0.1 × feature reduction`, **C** = `0.9 × F1 + 0.1 × feature reduction` (best for both). A chromosome is a 21-bit vector and fitness uses training data only.
4. Optuna tuning of the GA, then one-at-a-time (OAT) sensitivity analysis.
5. Final comparison and model saving.

**Final classifiers:** DT `entropy, max_depth=11, min_samples_leaf=79`. XGBoost `n_estimators=350, max_depth=4, learning_rate=0.05, min_child_weight=15, subsample=0.9, colsample_bytree=0.7`.

## Repository

```
FEATURE_SELECTION/
├── Diagrams/                         # flowcharts, block diagrams, UML, use case
├── final project/
│   ├── Diagrams/                     # copy of the project diagrams
│   ├── gui/                          # Streamlit app
│   │   ├── .streamlit/
│   │   │   └── config.toml
│   │   ├── app.py                    # entry point
│   │   ├── charts.py
│   │   ├── components.py
│   │   ├── data.py
│   │   ├── features.py
│   │   ├── ga.py
│   │   ├── theme.py
│   │   └── notebook_result.json      # results exported from the notebook
│   ├── saved_models/
│   │   ├── dt_baseline.joblib
│   │   ├── dt_ga.joblib
│   │   ├── xgb_baseline.joblib
│   │   └── xgb_ga.joblib
│   ├── diabetes_binary_5050split_health_indicators_BRFSS2015.csv
│   ├── ga_optuna_dt.db               # Optuna GA study (Decision Tree)
│   ├── ga_optuna_xgb.db              # Optuna GA study (XGBoost)
│   ├── notebook.ipynb                # full pipeline
│   └── requirements.txt
├── src/
├── AI_Project_Report.docx
├── AI_Project_Report.pdf
└── README.md
```

## Getting started

```bash
git clone https://github.com/sarah-tawfiq/FEATURE_SELECTION.git
cd FEATURE_SELECTION/"final project"
pip install -r requirements.txt
```

Put the dataset CSV in `final project/` and set `DATA_PATH = "diabetes_binary_5050split_health_indicators_BRFSS2015.csv"` in the notebook's constants cell.

**Run the notebook** (the GA runs and XGBoost GA tuning take a long time):
```bash
jupyter notebook notebook.ipynb
```

**Run the GUI:**
```bash
cd gui
python -m streamlit run app.py
```
If the browser does not open, go to http://localhost:8501.

**Use a saved model:**
```python
import joblib
bundle = joblib.load("saved_models/xgb_ga.joblib")
model, features = bundle["model"], bundle["selected_features"]
predictions = model.predict(X_new[features])   # X_new: a DataFrame
```

Existing `.db` studies are resumed, not restarted. Delete them to tune from scratch.

## Limitations

- One dataset, one seed, and the GA was not repeated over multiple seeds.
- The GA OAT analysis reports test-set metrics, so the test set is not fully untouched.
- The data is artificially balanced and self-reported. This is an academic project, not a diagnostic tool.

## Supervisor

**Dr. Amr Ghoneim**.




