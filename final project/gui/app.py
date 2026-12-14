from __future__ import annotations
import io
import json
from pathlib import Path
import joblib
import pandas as pd
import streamlit as st
from charts import convergence_svg
from components import (compare_table_html, features_html, kpis_html, md,section_label, topbar_html)
from data import DataError, prepare, read_csv
from features import label_for, ordinal_text, widget_spec
from ga import (CROSSOVERS, MODELS, MUTATIONS, SELECTIONS, GAConfig, baseline_accuracy,compare_operators, predict_case, result_from_bundle,result_from_payload, run_ga)
from theme import BORDER, CORAL, DIM, FIELD, MINT, MUTED, TEXT, css

PRODUCT = "GA Feature Selection"
SUBTITLE = "Diabetes"
SAVED_RESULT = Path(__file__).with_name("notebook_result.json")

BUNDLE_DIRS = [Path(__file__).resolve().parent / "saved_models",
               Path(__file__).resolve().parent.parent / "saved_models",
               Path(__file__).resolve().parent.parent / "notebook" / "saved_models",
               Path(__file__).resolve().parent]

FITNESSES = ["A", "B", "C"]
FITNESS_LABELS = {"A": "A · accuracy", "B": "B · accuracy + reduction",
                  "C": "C · F1 + reduction"}

def find_bundle(name: str):
    for folder in BUNDLE_DIRS:
        path = folder / name
        if path.exists():
            return path
    return None

def load_notebook_bundles(dataset):
    path = find_bundle("dt_ga.joblib")
    if path is None:
        return None, None
    try:
        bundle = joblib.load(path)
    except Exception:  
        return None, None
    if not set(bundle.get("selected_features") or []) <= set(dataset.features):
        return None, None
    result = result_from_bundle(bundle, dataset.features, dataset.X_train)
    try:
        payload = json.loads(SAVED_RESULT.read_text())
        if payload.get("features") == result.features:
            result.best_curve = [float(v) for v in payload.get("best_curve", [])]
            result.avg_curve = [float(v) for v in payload.get("avg_curve", [])]
            result.generations = result.generations or int(payload.get("generations", 0))
    except Exception:  
        pass
    baseline = None
    base_path = find_bundle("dt_baseline.joblib")
    if base_path is not None:
        try:
            baseline = float(joblib.load(base_path)["metrics"]["Accuracy"])
        except Exception:  
            baseline = None
    return result, baseline

def default_target(columns: list[str], df) -> str:
    if not columns:
        return ""
    if "Outcome" in columns:
        return "Outcome"
    if df is not None:
        keys = ("target", "outcome", "label", "class", "diabetes", "default","result")
        for name in columns:
            if any(k in name.lower() for k in keys) and df[name].nunique() == 2:
                return name
        for name in columns:
            if df[name].nunique() == 2:
                return name
    return columns[-1]

def card():
    try:
        return st.container(border=True)
    except TypeError:  
        return st.container()

@st.cache_data(show_spinner=False)
def load_frame(name: str, raw: bytes) -> pd.DataFrame:
    return read_csv(io.BytesIO(raw))

def settings_block(nonce: int, columns: list[str], file_name: str,target_default: str, n_rows: int) -> dict:
    md(section_label("Settings", "(Inputs)"))
    cfg: dict = {}
    with card():
        c1, c2, c3 = st.columns([0.95, 3.0, 1.05], vertical_alignment="center")
        with c1:
            md('<div class="flabel">Dataset CSV:</div>')
        with c2:
            name = file_name or "diabetes.csv"
            tone = "" if file_name else f' style="color:{DIM}"'
            md(f'<div class="dsfield"><span{tone}>{name}</span></div>')
        with c3:
            cfg["upload"] = st.file_uploader(
                "Browse", type=["csv"], label_visibility="collapsed",
                key=f"ds_file_{nonce}")
        r2 = st.columns([0.75, 1.7, 0.65, 1.7], vertical_alignment="center")
        with r2[0]:
            md('<div class="flabel">Model:</div>')
        with r2[1]:
            cfg["model"] = st.selectbox("model", MODELS,label_visibility="collapsed", key=f"model_{nonce}")
        with r2[2]:
            md('<div class="flabel">Target:</div>')
        with r2[3]:
            options = columns or ["Outcome"]
            default = (target_default if target_default in options
                       else ("Outcome" if "Outcome" in options else options[-1]))
            cfg["target"] = st.selectbox("target", options,index=options.index(default),label_visibility="collapsed",key=f"target_{nonce}")
        r3 = st.columns([0.75, 1.7, 0.65, 1.7], vertical_alignment="center")
        with r3[0]:
            md('<div class="flabel">Selection:</div>')
        with r3[1]:
            cfg["selection"] = st.selectbox("selection", SELECTIONS, label_visibility="collapsed",key=f"selection_{nonce}")
        with r3[2]:
            md('<div class="flabel">Crossover:</div>')
        with r3[3]:
            cfg["crossover"] = st.selectbox(
                "crossover", CROSSOVERS, index=CROSSOVERS.index("Two-point"),
                label_visibility="collapsed", key=f"crossover_{nonce}")
        r4 = st.columns([0.75, 1.7, 0.65, 1.7], vertical_alignment="center")
        with r4[0]:
            md('<div class="flabel">Mutation rate:</div>')
        with r4[1]:
            cfg["mutation"] = st.number_input(
                "mutation", min_value=0.0, max_value=1.0, value=0.05, step=0.01,
                format="%.2f", label_visibility="collapsed",
                key=f"mutation_{nonce}")
        with r4[2]:
            md('<div class="flabel">Fitness:</div>')
        with r4[3]:
            cfg["fitness"] = st.selectbox(
                "fitness", options=FITNESSES, index=2,
                format_func=lambda f: FITNESS_LABELS[f],
                label_visibility="collapsed", key=f"fitness_{nonce}")
        md('<div class="hint">A: CV accuracy · B: 0.9 x CV accuracy + 0.1 x '
           '(1 - k / n) · C: 0.9 x CV F1 + 0.1 x (1 - k / n)</div>')
        r4b = st.columns([0.75, 1.7, 0.65, 1.7], vertical_alignment="center")
        with r4b[0]:
            md('<div class="flabel">Mutation:</div>')
            with r4b[1]:
                cfg["mutation_kind"] = st.selectbox(
                    "mutation type", MUTATIONS, index=MUTATIONS.index("Bit-flip"),
                    label_visibility="collapsed", key=f"mutkind_{nonce}")
        r5 = st.columns([0.75, 1.0, 0.85, 1.0, 0.55, 0.85],vertical_alignment="center")
        with r5[0]:
            md('<div class="flabel">Population:</div>')
        with r5[1]:
            cfg["population"] = st.number_input(
                "population", min_value=10, max_value=300, value=40, step=10,
                label_visibility="collapsed", key=f"population_{nonce}")
        with r5[2]:
            md('<div class="flabel">Generations:</div>')
        with r5[3]:
            cfg["generations"] = st.number_input(
                "generations", min_value=5, max_value=300, value=15 , step=5,
                label_visibility="collapsed", key=f"generations_{nonce}")
        with r5[4]:
            md('<div class="flabel">Runs:</div>')
        with r5[5]:
            cfg["runs"] = st.number_input(
                "runs", min_value=1, max_value=50, value=3, step=1,
                label_visibility="collapsed", key=f"runs_{nonce}")
        b1, b2, b3 = st.columns(3, gap="small")
        with b1:
            cfg["run"] = st.button("Run GA", key=f"run_ga_{nonce}",
                                   use_container_width=True,disabled=not columns)
        with b2:
            cfg["compare"] = st.button("Compare All", key=f"cmp_all_{nonce}",use_container_width=True, disabled=not columns)
        with b3:
            cfg["reset"] = st.button("Reset", key=f"reset_{nonce}",
                                     use_container_width=True)
        if not columns:
            md('<div class="hint">Browse a CSV to enable the buttons - the '
               'target column defaults to Outcome.</div>')
        else:
            factor = 10.0 if cfg["model"] != MODELS[0] else 1.0
            est = (factor * 1.6 * (n_rows / 800) ** 0.7
                   * (int(cfg["population"]) / 30)
                   * (int(cfg["generations"]) / 20))
            note = f"About {est:.0f} s per run at {n_rows} rows."
            if est >= 45:
                note += (" Lower Generations or Population for a quick look; "
                         f"Compare All repeats the run {int(cfg['runs'])} times "
                         "per operator pair.")
            md(f'<div class="hint">{note}</div>')
        cfg["progress_slot"] = st.empty()
    return cfg
def results_block(res, baseline, compare, features: list[str], n_rows: int,fitness: str, saved: bool = False) -> None:
    md(section_label("Results", "(Outputs)"))
    box = (f'border:1px solid {BORDER};border-radius:10px;padding:12px 14px;'
           f'background:{FIELD};box-sizing:border-box;')
    with card():
        if res is None:
            kpis = [("Baseline Acc", "--", "", MUTED),
                    ("GA Acc", "--", "", MUTED),
                    ("Features k / n", "--", "", MUTED),
                    ("Reduction", "--", "", MUTED),
                    ("Time", "--", "", MUTED)]
        else:
            reduction = (1 - res.k / res.n) * 100
            kpis = [
                ("Baseline Acc", f"{(baseline or 0) * 100:.1f}", "%", TEXT),
                ("GA Acc", f"{res.test_accuracy * 100:.1f}", "%", MINT),
                ("Features k / n", f"{res.k}", f" / {res.n}", TEXT),
                ("Reduction", f"{reduction:.0f}", "%",
                 MINT if reduction > 0 else CORAL),
                ("Time", f"{res.seconds:.1f}" if res.seconds else "--",
                 "s" if res.seconds else "", TEXT),
            ]
        md(kpis_html(kpis))
        left, right = st.columns([1.55, 1.0], gap="small")
        with left:
            if res is None:
                chart = ('<div class="empty" style="padding:88px 0">Run the GA to '
                         'plot the convergence curve</div>')
            else:
                chart = convergence_svg(res.best_curve, res.avg_curve)
            md(f'<div style="{box}">'
               f'<div class="chart-title">Convergence curve (fitness per generation)'
               f'</div>{chart}</div>')
        with right:
            sub = f"k = {res.k}" if res is not None else ""
            md(f'<div style="{box}">'
               f'{features_html(features, res.features if res else [], sub)}</div>')
        md('<div class="chart-title" style="margin-top:4px">Operator comparison '
           '(mean over runs)</div>')
        md(compare_table_html(compare))
        if res is None:
            foot = ("Fitness on a 3-fold CV of the training data; the test set "
                    "is held out")
        else:
            foot = (f"{res.model_kind} · {n_rows} rows · fitness on a 3-fold CV "
                    f"of the training data · test set held out · "
                    f"{res.generations} generations · fitness {fitness}"
                    + (" Saved Model" if saved else ""))
            if res.ga_params:
                gp = res.ga_params
                foot = (f"{res.model_kind} · {n_rows} rows · Saved Model · "
                        f"({res.fitness_name or 'fitness'}) · pop {gp.get('pop_size')}"
                        f" · {gp.get('generations')} gens · crossover "
                        f"{gp.get('crossover_prob')} · {gp.get('selection')}/"
                        f"{gp.get('crossover')}/{gp.get('mutation')}")
            if res.metrics:
                m = res.metrics
                foot += (f" · Acc {m.get('Accuracy', 0):.3f} · F1 "
                         f"{m.get('F1', 0):.3f} · AUC {m.get('AUC', 0):.3f}")
        md(f'<div class="footline">{foot}</div>')
def prediction_block(res, nonce: int) -> None:
    """One case, scored by the tree fitted in the current run."""
    md(section_label("Single case", "(Prediction)"))
    with card():
        if res is None or getattr(res, "model", None) is None:
            md('<div class="empty">Run the GA first - the form appears once a run '
               'has produced a model, one input per feature it kept</div>')
            return
        md(f'<div class="card-head" style="margin-bottom:2px">'
           f'<span class="card-title">Case inputs</span>'
           f'<span class="tag">k = {res.k}</span></div>')
        row: dict[str, float] = {}
        cols = st.columns(3, gap="small")
        for i, name in enumerate(res.features):
            spec = widget_spec(name, res.stats.get(name, {}))
            key = f"pred_{nonce}_{name}"
            with cols[i % 3]:
                if spec["kind"] == "binary":
                    value = st.selectbox(
                        name, options=[0, 1],format_func=lambda v, sp=spec: label_for(sp, v),index=1 if spec["default"] >= 1 else 0, key=key)
                    row[name] = float(value)
                elif spec.get("labels"):
                    lo = int(round(spec["min"]))
                    hi = int(round(spec["max"]))
                    opts = list(range(lo, hi + 1))
                    default = int(round(spec["default"]))
                    value = st.selectbox(
                        name, options=opts,
                        format_func=lambda v, sp=spec, b=lo: ordinal_text(sp, int(v), b),
                        index=opts.index(default) if default in opts else 0,key=key)
                    row[name] = float(value)
                else:
                    if float(spec["step"]).is_integer():
                        value = st.number_input(
                            name, min_value=int(spec["min"]),
                            max_value=int(spec["max"]),
                            value=int(round(spec["default"])),
                            step=int(spec["step"]), format="%d", key=key)
                    else:
                        value = st.number_input(
                            name, min_value=float(spec["min"]),
                            max_value=float(spec["max"]),
                            value=float(spec["default"]), step=float(spec["step"]),
                            format="%.2f", key=key)
                    row[name] = float(value)
        stored = st.session_state.get("prediction")
        if stored is not None and stored["row"] != row:
            st.session_state["prediction"] = None
            stored = None
        c1, c2 = st.columns([1.0, 2.9], vertical_alignment="center")
        with c1:
            clicked = st.button("Predict", key=f"pred_btn_{nonce}")
        if clicked:
            pred, prob = predict_case(res, row)
            stored = {"row": dict(row), "pred": pred, "prob": prob}
            st.session_state["prediction"] = stored
        with c2:
            if stored is None:
                md('<div class="hint">Fill the case and press Predict</div>')
            else:
                positive = stored["pred"] == 1
                colour = CORAL if positive else MINT
                word = "positive (class 1)" if positive else "negative (class 0)"
                md(f'<div class="pred"><span class="pred-k">Prediction</span>'
                   f'<span class="pred-v" style="color:{colour}">{word}</span>'
                   f'<span class="pred-p">p(class 1) = {stored["prob"]:.2f}</span></div>')
        md(f'<div class="hint">Scored by {res.model_kind} fitted in this run on '
           f'{res.k} of {res.n} features (training split), with the same raw '
           f'feature values the model was trained on.</div>')

def main() -> None:
    st.set_page_config(page_title=f"{PRODUCT} - {SUBTITLE}", layout="wide",
                       initial_sidebar_state="collapsed")
    md(css())
    for key, default in (("result", None), ("baseline", None), ("compare", None),
                         ("prediction", None), ("ds_name", ""), ("nonce", 0),("fitness_used", "B"), ("model_used", MODELS[0])):
        st.session_state.setdefault(key, default)
    nonce = st.session_state["nonce"]
    upload = st.session_state.get(f"ds_file_{nonce}")
    df = None
    dataset = None
    columns: list[str] = []
    if upload is not None:
        st.session_state["ds_name"] = upload.name
        try:
            df = load_frame(upload.name, upload.getvalue())
            columns = list(df.columns)
        except DataError as exc:
            st.error(str(exc))
    wanted = st.session_state.get(f"target_{nonce}")
    if wanted not in columns:
        wanted = default_target(columns, df)
    if df is not None and wanted:
        try:
            dataset = prepare(df, wanted)
        except DataError as exc:
            st.error(str(exc))
    chosen = st.session_state.get(f"model_{nonce}", MODELS[0])
    chip = "DT + GA" if chosen == MODELS[0] else "XGB + GA"
    md(topbar_html(upload is not None, SUBTITLE, chip))
    cfg = settings_block(nonce, columns, st.session_state["ds_name"], wanted,
                         dataset.n_rows if dataset is not None else 0)
    if cfg["reset"]:
        st.session_state["result"] = None
        st.session_state["baseline"] = None
        st.session_state["compare"] = None
        st.session_state["prediction"] = None
        st.session_state["ds_name"] = ""
        st.session_state["nonce"] = nonce + 1
        st.rerun()
    if st.session_state.get("model_used") != cfg["model"]:
        st.session_state["model_used"] = cfg["model"]
        st.session_state["result"] = None
        st.session_state["baseline"] = None
        st.session_state["compare"] = None
        st.session_state["prediction"] = None
    if (cfg["run"] or cfg["compare"]) and dataset is not None:
        config = GAConfig(model=cfg["model"],
                          population=int(cfg["population"]),generations=int(cfg["generations"]), mutation_rate=float(cfg["mutation"]),
                          fitness=cfg["fitness"],selection=cfg["selection"],crossover=cfg["crossover"], mutation=cfg["mutation_kind"], seed=42)
        st.session_state["fitness_used"] = cfg["fitness"]
        if cfg["run"]:
            bar = cfg["progress_slot"].progress(0.0, text="Running the GA...")
            result = run_ga(dataset.X_train, dataset.y_train, dataset.X_test,
                            dataset.y_test, dataset.features, config,
                            progress=lambda i, n: bar.progress(i / n, text=f"Generation {i} of {n}"))
            st.session_state["result"] = result
            st.session_state["saved_result"] = False
            st.session_state["live_run"] = True
            st.session_state["baseline"] = baseline_accuracy(
                dataset.X_train, dataset.y_train, dataset.X_test, dataset.y_test,
                model_kind=cfg["model"])
            st.session_state["compare"] = None
            st.session_state["prediction"] = None
            bar.empty()
        if cfg["compare"]:
            runs = int(cfg["runs"])
            bar = cfg["progress_slot"].progress(0.0, text="Comparing operators...")
            st.session_state["compare"] = compare_operators(
                dataset.X_train, dataset.y_train, dataset.X_test, dataset.y_test,
                dataset.features, config, runs,
                progress=lambda i, n: bar.progress(i / n, text=f"Run {i} of {n}"))
            bar.empty()
    if (st.session_state["result"] is None and dataset is not None
            and not st.session_state.get("live_run")):
        bundle_result, bundle_base = load_notebook_bundles(dataset)
        if bundle_result is not None:
            st.session_state["result"] = bundle_result
            st.session_state["baseline"] = bundle_base
            st.session_state["saved_result"] = True
    if (st.session_state["result"] is None and dataset is not None
            and not st.session_state.get("live_run")):
        try:
            payload = json.loads(SAVED_RESULT.read_text())
        except Exception:  
            payload = None
        if payload and set(payload["features"]) <= set(dataset.features):
            st.session_state["result"] = result_from_payload(
                payload, dataset.features, dataset.X_train, dataset.y_train)
            st.session_state["baseline"] = payload.get("baseline_accuracy")
            st.session_state["saved_result"] = True
    results_block(st.session_state["result"], st.session_state["baseline"],
                  st.session_state["compare"],
                  dataset.features if dataset is not None else [],
                  dataset.n_rows if dataset is not None else 0,
                  st.session_state.get("fitness_used", "C"),
                  st.session_state.get("saved_result", False))
    prediction_block(st.session_state["result"], nonce)
main()
