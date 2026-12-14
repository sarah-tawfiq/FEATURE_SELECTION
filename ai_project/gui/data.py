from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
TEST_SIZE = 0.20
VAL_SIZE = 0.25        
RANDOM_STATE = 42

class DataError(Exception):
    """Raised when the uploaded CSV cannot be used."""
@dataclass
class Dataset:
    X_train: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray
    features: list[str]
    target: str
    n_rows: int
    class_balance: tuple[int, int]

def read_csv(file) -> pd.DataFrame:
    try:
        df = pd.read_csv(file)
    except Exception as exc:  
        raise DataError(f"Could not read that CSV: {exc}") from exc
    if df.empty:
        raise DataError("That CSV has no rows.")
    return df

def prepare(df: pd.DataFrame, target: str) -> Dataset:
    if target not in df.columns:
        raise DataError(f"Column '{target}' is not in the file.")
    df = df.drop_duplicates()
    X = df.drop(columns=[target]).copy()
    y = df[target].copy()
    drop = X.columns[X.isna().any()].tolist()
    if drop:
        X = X.drop(columns=drop)
    keep = pd.to_numeric(X.stack(), errors="coerce").notna().groupby(level=1).all()
    keep = keep.reindex(X.columns, fill_value=False)
    X = X[keep[keep].index]
    y = pd.to_numeric(y, errors="coerce")
    mask = y.notna()
    X, y = X[mask], y[mask]
    if X.shape[1] == 0:
        raise DataError("No usable feature columns were left after cleaning.")
    if y.nunique() != 2:
        raise DataError("The target needs exactly two classes.")
    if len(y) < 40:
        raise DataError("Too few rows to train on (need at least 40).")
    y = (y == y.max()).astype(int)
    X = X.astype(float).reset_index(drop=True)
    y = y.reset_index(drop=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X.to_numpy(), y.to_numpy(), test_size=TEST_SIZE, stratify=y.to_numpy(),
        random_state=RANDOM_STATE)
    counts = np.bincount(y.to_numpy(), minlength=2)
    return Dataset(
        X_train=X_train, X_test=X_test, y_train=y_train, y_test=y_test,
        features=list(X.columns), target=target, n_rows=len(y),
        class_balance=(int(counts[0]), int(counts[1])),
    )
