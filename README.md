# Feature Selection Using Genetic Algorithms to Train Decision Trees and XGBoost

A Genetic Algorithm (GA) searches for a small subset of health indicators that can predict diabetes or prediabetes with a Decision Tree (DT) or XGBoost classifier. Each GA-selected model is compared with the same classifier trained on all 21 features.

**Main result:** both classifiers ended up with the same 4 features (`HighBP`, `GenHlth`, `Age`, `BMI`), an 80.95% reduction, with a small drop in test performance.

## Results (test set)

| Model        | Features | Accuracy | Precision | Recall | F1     | ROC-AUC |
|--------------|---------:|---------:|----------:|-------:|-------:|--------:|
| DT baseline  | 21       | 0.7383   | 0.7211    | 0.7909 | 0.7544 | 0.8101  |
| DT + GA      | 4        | 0.7347   | 0.7214    | 0.7789 | 0.7490 | 0.8061  |
| XGB baseline | 21       | 0.7504   | 0.7324    | 0.8017 | 0.7655 | 0.8250  |
| XGB + GA     | 4        | 0.7390   | 0.7213    | 0.7927 | 0.7553 | 0.8101  |

"Baseline" here means the tuned classifier using all features.

## Dataset

[Diabetes Health Indicators Dataset](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) (CDC BRFSS 2015), file `diabetes_binary_5050split_health_indicators_BRFSS2015.csv`.

- 70,692 records, 21 input features and the binary target `Diabetes_binary`
- No missing values
- 1,635 duplicate rows removed, leaving 69,057 records (49.18% / 50.82%)
- Stratified 80/20 train/test split and stratified 3-fold cross-validation, seed 42

## Workflow

```mermaid
flowchart TD
    A[Load BRFSS 2015 dataset<br>70,692 rows] --> B[Remove duplicate rows<br>69,057 rows]
    B --> C[Check missing values: none]
    C --> D[Separate features X = 21<br>and target Diabetes_binary]
    D --> E[Check class balance<br>49.18% / 50.82%]
    E --> F{Stratified 80/20 split}
    F --> G[Training set: 55,245]
    F --> H[Test set: 13,812]
    G --> I[Stratified 3-fold CV<br>each fold is the validation fold once]
    I --> J[Classifier tuning and<br>GA fitness evaluation]
    J --> K[Train final models<br>on the training set]
    K --> L[Final comparison]
    H --> L
```

The validation data is not a separate third split: it is the held-out fold inside 3-fold cross-validation on the training set. The test set is not used to compute GA fitness.

## Method

1. Exploratory data analysis and preprocessing.
2. Classifier tuning:
   - DT: literature baseline, four rounds of grid search, Optuna, one-at-a-time (OAT) analysis.
   - XGBoost: default baseline, Optuna, randomized search, OAT analysis.
3. GA with three fitness functions:
   - **A:** CV accuracy
   - **B:** `0.9 × CV accuracy + 0.1 × feature reduction`
   - **C:** `0.9 × CV F1 + 0.1 × feature reduction` (best for both classifiers)
4. Optuna tuning of the GA itself (50 trials per classifier).
5. OAT analysis of GA parameters and operators.
6. Final comparison and model saving.

A chromosome is a 21-bit vector, where `1` means the feature is selected. Fitness is computed using the training data only.

## Final configurations

**Classifiers**

- DT (grid search): `criterion=entropy`, `max_depth=11`, `min_samples_leaf=79`
- XGBoost (randomized search): `n_estimators=350`, `max_depth=4`, `learning_rate=0.05`, `min_child_weight=15`, `subsample=0.9`, `colsample_bytree=0.7`

**Genetic Algorithm (Optuna)**

| Parameter             | DT           | XGBoost |
|-----------------------|--------------|---------|
| Population size       | 40           | 30      |
| Generations           | 15           | 20      |
| Crossover probability | 0.8          | 0.5     |
| Mutation probability  | 0.05         | 0.09    |
| Selection             | Tournament   | Rank    |
| Crossover             | Single-point | Uniform |
| Mutation              | Swap         | Swap    |
| Tournament size       | 3            | 4 (not used with rank selection) |

## Getting started

### Requirements

The notebook was run with Python 3.14.

```bash
pip install numpy pandas matplotlib seaborn scikit-learn xgboost optuna joblib jupyter ipywidgets
```

### Run

1. Download the dataset CSV from the link above and place it next to the notebook.
2. In the "Global constants" cell, replace the local Windows path with:

   ```python
   DATA_PATH = "diabetes_binary_5050split_health_indicators_BRFSS2015.csv"
   ```

3. Open the notebook and run all cells in order:

   ```bash
   jupyter notebook notebook.ipynb
   ```

The full run takes a long time, especially the XGBoost GA tuning.

## Outputs

| Path | Contents |
|------|----------|
| `saved_models/dt_baseline.joblib` | DT using all features |
| `saved_models/xgb_baseline.joblib` | XGBoost using all features |
| `saved_models/dt_ga.joblib` | DT with GA-selected features |
| `saved_models/xgb_ga.joblib` | XGBoost with GA-selected features |
| `ga_optuna_dt.db`, `ga_optuna_xgb.db` | Optuna GA studies (SQLite) |

Existing `.db` studies are resumed rather than restarted. Delete them to tune from scratch, for example after changing the data or the GA code.

Load a saved model:

```python
import joblib

bundle = joblib.load("saved_models/xgb_ga.joblib")
model = bundle["model"]
features = bundle["selected_features"]
predictions = model.predict(X_new[features])  # X_new: a DataFrame of samples
```

## Limitations

- One dataset only.
- The GA was not evaluated over multiple random seeds.
- The GA OAT analysis reports test-set metrics, so the test set is not completely untouched.
- This is an academic project and is not a medical diagnostic tool.

## Supervised by **Dr. Amr Ghoneim**, Capital University.

