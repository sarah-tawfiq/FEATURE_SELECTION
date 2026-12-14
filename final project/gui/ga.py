from __future__ import annotations
import time
from dataclasses import dataclass, field
import numpy as np
from sklearn.metrics import f1_score, make_scorer
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.tree import DecisionTreeClassifier
MODELS = ["Decision Tree", "XGBoost"]
SELECTIONS = ["Tournament", "Roulette", "Rank"]
CROSSOVERS = ["Single-point", "Two-point", "Uniform"]
MUTATIONS = ["Bit-flip", "Swap"]
OPERATOR_PAIRS = [
    ("Tournament", "Two-point"),
    ("Tournament", "Uniform"),
    ("Roulette", "Two-point"),
    ("Roulette", "Uniform"),
]
@dataclass
class GAConfig:
    model: str = "Decision Tree"
    population: int = 40
    generations: int = 15
    mutation_rate: float = 0.05
    alpha: float = 0.9
    beta: float = 0.1
    fitness: str = "C"
    cv_folds: int = 3
    crossover_prob: float = 0.8
    selection: str = "Tournament"
    crossover: str = "Two-point"
    mutation: str = "Bit-flip"
    elitism: int = 1
    tournament_k: int = 3
    seed: int | None = None

@dataclass
class GAResult:
    features: list[str]
    k: int
    n: int
    best_fitness: float
    val_accuracy: float
    test_accuracy: float
    seconds: float
    best_curve: list[float] = field(default_factory=list)
    avg_curve: list[float] = field(default_factory=list)
    generations: int = 0
    model: object | None = None
    stats: dict = field(default_factory=dict)
    model_kind: str = "Decision Tree"
    metrics: dict = field(default_factory=dict)
    ga_params: dict = field(default_factory=dict)
    fitness_name: str = ""

def make_model(kind: str):
    if kind.lower().startswith("xgb"):
        try:
            from xgboost import XGBClassifier
        except ImportError as exc:  
            raise RuntimeError(
                "XGBoost is not installed here. Run: pip install xgboost"
            ) from exc
        return XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.1,subsample=0.9, colsample_bytree=0.9, n_jobs=1,eval_metric="logloss", verbosity=0, random_state=0)
    return DecisionTreeClassifier(criterion="entropy", max_depth=11,min_samples_leaf=79, random_state=0)
def _cv_score(chrom: np.ndarray, X, y, cfg: GAConfig, scoring: str) -> float:
    idx = np.flatnonzero(chrom)
    if idx.size == 0:
        return 0.0
    cv = StratifiedKFold(n_splits=cfg.cv_folds, shuffle=True, random_state=cfg.seed if cfg.seed is not None else 0)
    scores = cross_val_score(make_model(cfg.model), X[:, idx], y, cv=cv,scoring=scoring, n_jobs=-1)
    return float(scores.mean())
def _fitness(chrom: np.ndarray, X_tr, y_tr,
             cfg: GAConfig) -> tuple[float, float]:
    idx = np.flatnonzero(chrom)
    if idx.size == 0:
        return -1.0, 0.0
    reduction = 1.0 - idx.size / chrom.size
    accuracy = _cv_score(chrom, X_tr, y_tr, cfg, "accuracy")
    if cfg.fitness == "A":
        return accuracy, accuracy
    if cfg.fitness == "C":
        f1 = _cv_score(chrom, X_tr, y_tr, cfg, "f1")
        return cfg.alpha * f1 + cfg.beta * reduction, accuracy
    return cfg.alpha * accuracy + cfg.beta * reduction, accuracy
def _tournament(fits: np.ndarray, rng: np.random.Generator, k: int) -> int:
    picks = rng.integers(0, len(fits), size=k)
    return int(picks[np.argmax(fits[picks])])
def _roulette(fits: np.ndarray, rng: np.random.Generator) -> int:
    shifted = fits - fits.min() + 1e-6
    probs = shifted / shifted.sum()
    return int(rng.choice(len(fits), p=probs))
def _crossover(a: np.ndarray, b: np.ndarray, how: str,
               rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    n = a.size
    if how == "Uniform":
        mask = rng.random(n) < 0.5
        return np.where(mask, a, b), np.where(mask, b, a)
    if how == "Single-point":
        cut = int(rng.integers(1, n))
        return (np.concatenate([a[:cut], b[cut:]]),
                np.concatenate([b[:cut], a[cut:]]))
    i, j = sorted(rng.choice(n + 1, size=2, replace=False))
    c1, c2 = a.copy(), b.copy()
    c1[i:j], c2[i:j] = b[i:j], a[i:j]
    return c1, c2
def _mutate(chrom: np.ndarray, rate: float, rng: np.random.Generator) -> np.ndarray:
    flip = rng.random(chrom.size) < rate
    out = chrom.copy()
    out[flip] = 1 - out[flip]
    if not out.any():
        out[int(rng.integers(0, out.size))] = 1
    return out
def run_ga(X_train, y_train, X_test, y_test, features: list[str],
           cfg: GAConfig, progress=None) -> GAResult:
    started = time.perf_counter()
    rng = np.random.default_rng(cfg.seed)
    n = X_train.shape[1]
    pop = rng.random((cfg.population, n)) < 0.5
    pop[~pop.any(axis=1), 0] = True
    best_curve: list[float] = []
    avg_curve: list[float] = []
    best_chrom = pop[0].copy()
    best_fit = -np.inf
    memo: dict[bytes, tuple[float, float]] = {}
    best_acc = 0.0
    def fit_of(chrom: np.ndarray) -> tuple[float, float]:
        key = chrom.tobytes()
        if key not in memo:
            memo[key] = _fitness(chrom, X_train, y_train, cfg)
        return memo[key]
    for gen in range(cfg.generations):
        scored = [fit_of(c) for c in pop]
        fits = np.array([s[0] for s in scored])
        order = np.argsort(fits)[::-1]
        if fits[order[0]] > best_fit:
            best_fit = float(fits[order[0]])
            best_acc = float(scored[order[0]][1])
            best_chrom = pop[order[0]].copy()
        best_curve.append(float(fits[order[0]]))
        avg_curve.append(float(fits.mean()))
        if progress is not None:
            progress(gen + 1, cfg.generations)
        elite = [pop[i].copy() for i in order[:cfg.elitism]]
        children: list[np.ndarray] = list(elite)
        while len(children) < cfg.population:
            if cfg.selection == "Tournament":
                p1 = _tournament(fits, rng, cfg.tournament_k)
                p2 = _tournament(fits, rng, cfg.tournament_k)
            else:
                p1 = _roulette(fits, rng)
                p2 = _roulette(fits, rng)
            if rng.random() < cfg.crossover_prob:
                c1, c2 = _crossover(pop[p1], pop[p2], cfg.crossover, rng)
            else:
                c1, c2 = pop[p1].copy(), pop[p2].copy()
            children.append(_mutate(c1, cfg.mutation_rate, rng))
            if len(children) < cfg.population:
                children.append(_mutate(c2, cfg.mutation_rate, rng))
        pop = np.array(children)
    idx = np.flatnonzero(best_chrom)
    model = make_model(cfg.model).fit(X_train[:, idx], y_train)
    test_acc = float(model.score(X_test[:, idx], y_test))
    stats = {}
    for i in idx:
        col = X_train[:, i]
        uniq = np.unique(col)
        stats[features[i]] = {
            "min": float(col.min()), "max": float(col.max()),
            "median": float(np.median(col)),
            "unique": [float(u) for u in uniq[:12]],
            "n_unique": int(uniq.size),
        }
    return GAResult(
        features=[features[i] for i in idx], k=int(idx.size), n=n,
        best_fitness=best_fit, val_accuracy=best_acc, test_accuracy=test_acc,
        seconds=time.perf_counter() - started,
        best_curve=best_curve, avg_curve=avg_curve, generations=cfg.generations,
        model=model, stats=stats, model_kind=cfg.model,
    )
def result_from_bundle(bundle: dict, features: list[str],X_train=None) -> GAResult:
    kept = list(bundle.get("selected_features") or [])
    metrics = {k: float(v) for k, v in (bundle.get("metrics") or {}).items()}
    stats: dict = {}
    if X_train is not None and set(kept) <= set(features):
        for name in kept:
            col = X_train[:, features.index(name)]
            uniq = np.unique(col)
            stats[name] = {
                "min": float(col.min()), "max": float(col.max()),
                "median": float(np.median(col)),
                "unique": [float(u) for u in uniq[:12]],
                "n_unique": int(uniq.size),
            }
    accuracy = metrics.get("Accuracy", 0.0)
    ga_params = dict(bundle.get("ga_params") or {})
    return GAResult(
        features=kept, k=len(kept), n=len(features), best_fitness=accuracy,
        val_accuracy=accuracy, test_accuracy=accuracy, seconds=0.0,
        generations=int(ga_params.get("generations", 0) or 0),
        model=bundle.get("model"), stats=stats, model_kind="Decision Tree",
        metrics=metrics, ga_params=ga_params,
        fitness_name=str(bundle.get("fitness_function") or ""))
def result_from_payload(payload: dict, features: list[str],
                        X_train=None, y_train=None) -> GAResult:
    kept = [f for f in payload["features"] if f in features]
    model = None
    if X_train is not None and len(kept) == len(payload["features"]):
        idx = [features.index(f) for f in payload["features"]]
        model = make_model(payload.get("model_kind", "Decision Tree")).fit(
            X_train[:, idx], y_train)
    return GAResult(
        features=list(payload["features"]), k=int(payload["k"]),
        n=int(payload["n"]), best_fitness=float(payload["best_fitness"]),
        val_accuracy=float(payload["val_accuracy"]),
        test_accuracy=float(payload["test_accuracy"]),
        seconds=float(payload.get("seconds", 0.0)),
        best_curve=[float(v) for v in payload.get("best_curve", [])],
        avg_curve=[float(v) for v in payload.get("avg_curve", [])],
        generations=int(payload.get("generations", 0)),
        model=model, stats=payload.get("stats", {}),
        model_kind=payload.get("model_kind", "Decision Tree"))

def predict_case(res: GAResult, row: dict) -> tuple[int, float]:
    try:
        import pandas as pd
        x = pd.DataFrame([[float(row[name]) for name in res.features]], columns=res.features)
    except Exception: 
        x = np.array([[float(row[name]) for name in res.features]], dtype=float)
    model = res.model
    pred = int(model.predict(x)[0])
    proba = model.predict_proba(x)[0]
    classes = list(model.classes_)
    prob = float(proba[classes.index(1)]) if 1 in classes else float("nan")
    return pred, prob
def baseline_accuracy(X_train, y_train, X_test, y_test,model_kind: str = "Decision Tree") -> float:
    return float(make_model(model_kind).fit(X_train, y_train).score(X_test, y_test))

def compare_operators(X_train, y_train, X_test, y_test, features: list[str],cfg: GAConfig, runs: int, progress=None) -> list[dict]:
    rows: list[dict] = []
    total = len(OPERATOR_PAIRS) * runs
    done = 0
    for selection, crossover in OPERATOR_PAIRS:
        accs, ks, secs = [], [], []
        for r in range(runs):
            c = GAConfig(**{**cfg.__dict__, "selection": selection,"crossover": crossover, "seed": 1000 + r})
            res = run_ga(X_train, y_train, X_test, y_test, features, c)
            accs.append(res.test_accuracy)
            ks.append(res.k)
            secs.append(res.seconds)
            done += 1
            if progress is not None:
                progress(done, total)
        rows.append({
            "selection": selection, "crossover": crossover,
            "accuracy": float(np.mean(accs)), "k": float(np.mean(ks)),
            "seconds": float(np.mean(secs)), "runs": runs,
        })
    return rows
