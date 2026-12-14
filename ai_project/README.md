# AI project — GA feature selection + decision tree (BRFSS)

Diabetes risk classification on the CDC BRFSS 2015 health indicators. A genetic
algorithm picks a subset of the 21 survey features; a decision tree trained on
that subset makes the prediction.

## Layout

```
ai_project/
├── data/raw/                 # diabetes_binary_health_indicators_BRFSS2015.csv
├── data/processed/
├── notebooks/
│   ├── 01_preprocessing.ipynb
│   ├── 02_baseline.ipynb
│   └── 03_ga.ipynb
├── src/
│   ├── preprocessing.py
│   ├── ga.py
│   └── models.py
├── artifacts/                # everything the GUI reads
├── figures/
├── results/
├── report/
└── gui/
    ├── app.py              # the page: layout order, state, calls into the modules
    ├── artifacts.py        # load_assets / predict, the artifact contract, demo model
    ├── inputs.py           # BRFSS metadata + the form built from the selected features
    ├── charts.py           # gauge, ROC and distribution SVGs
    ├── components.py       # cards, importance bars, case notes, top bar
    ├── theme.py            # palette constants and the stylesheet
    ├── .streamlit/config.toml
    └── static/Inter.woff2
```

The GUI is split by responsibility so each file can be explained on its own:
`app.py` only decides what goes where, and every other file does one job. Modules
import each other directly (`from artifacts import load_assets`), so
`streamlit run app.py` works from inside `gui/` with nothing else to configure.

## Run the GUI

```bash
cd ai_project/gui
pip install -r ../requirements.txt
streamlit run app.py
```

Then open http://localhost:8501. It is built for a 1280x800 screen: the whole
console fits in one view with no page scroll.

**It runs today with no artifacts.** With an empty `artifacts/` folder the app
starts in demo mode: it trains a small decision tree on synthetic BRFSS-shaped
data at startup and labels the top bar `DEMO DATA`, so the layout and every
panel are visible before the notebook exists. Real artifacts take over
automatically the moment `artifacts/selected_features.json` and
`artifacts/model.joblib` are both present.

## Artifact contract

The GUI never hardcodes features. The form is generated at runtime from the
saved feature list, so it adapts to whatever `k` your GA run produces.

| File | Required | What it is |
| --- | --- | --- |
| `selected_features.json` | yes | JSON array of column names, **in the exact order the model expects them**. Example: `["GenHlth", "HighBP", "BMI", "Age"]` |
| `model.joblib` | yes | Fitted scikit-learn estimator with `predict_proba` and `feature_importances_` |
| `preprocessor.joblib` | no | Fitted transformer with `.transform(X)` (e.g. a `ColumnTransformer`). Applied to a one-row DataFrame of the selected features before the model. Omit it if the tree takes the raw columns. |
| `metrics.json` | no | Extra panels. Any key may be omitted; the panel that needs it is hidden cleanly. |

### metrics.json keys

```json
{
  "threshold": 0.5,
  "auc": 0.82,
  "n_total_features": 21,
  "class_names": {"negative": "No diabetes", "positive": "Diabetes"},
  "roc": {"fpr": [0.0, 0.05, 0.2, 1.0], "tpr": [0.0, 0.45, 0.78, 1.0]},
  "distribution": {
    "feature": "BMI",
    "bins": [15, 20, 25, 30, 35],
    "negative": [0.9, 0.7, 0.3, 0.1],
    "positive": [0.2, 0.5, 0.85, 0.4]
  },
  "feature_stats": {
    "BMI": {"type": "numeric", "min": 15, "max": 60, "step": 1, "mean": 28.4},
    "HighBP": {"type": "binary", "labels": ["No", "Yes"]},
    "GenHlth": {"type": "ordinal", "min": 1, "max": 5, "step": 1,
                "labels": ["Excellent", "Very good", "Good", "Fair", "Poor"]}
  }
}
```

- `threshold` — decision cut-off shown under the gauge. Defaults to `0.5`.
- `auc` + `roc` — the ROC card. Hidden unless both are present.
- `distribution` — class-conditional density of one feature (two arrays the same
  length as `bins`, scaled to 0..1; the app normalises anyway). Hidden unless
  the feature is one of the GA-selected ones.
- `feature_stats` — drives the widget type, the slider range and the notes.
  `"numeric"` → slider, `"binary"` → select box, `"ordinal"` → slider with the
  category name shown next to the value. Missing entries fall back to the BRFSS
  2015 codebook ranges built into the app; a feature the app has never heard of
  falls back to a plain numeric input.
- `n_total_features` — used for the `21 → k` label. Defaults to 21.

Two lines in the notebook produce the last two files:

```python
json.dump(list(best_features), open("../artifacts/selected_features.json", "w"))
joblib.dump(tree, "../artifacts/model.joblib")
```

## What the panels mean

- **Risk assessment** — `predict_proba` on the current inputs. The arc, the
  badge and the decision block turn coral above the threshold and mint below.
  It is live: every slider move rescores the case. `Run prediction` stamps the
  case with a `Scored` time.
- **GA-selected features** — `model.feature_importances_`, sorted descending,
  top rows only with a `+ n more` note. This replaces a per-case SHAP panel on
  purpose: a single decision tree gives no per-case contribution, so the panel
  reports the tree's own global importance instead of inventing one.
- **ROC curve / distribution** — read straight from `metrics.json`; both
  disappear if the file is missing.
- **Case notes** — generated from the current inputs in plain English: the two
  highest-importance features, where this case sits against the training mean,
  and the distance to the threshold. No clinical advice.

## Notes

- Feature ranges come from the CDC BRFSS 2015 codebook (the ranges shipped with
  the Kaggle *Diabetes Health Indicators* dataset).
- The demo model is synthetic and only exists so the design can be reviewed
  before the real pipeline finishes. It is never presented as a result.
