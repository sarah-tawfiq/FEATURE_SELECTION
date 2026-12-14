from __future__ import annotations
BRFSS_SPEC: dict[str, dict] = {
    "HighBP": {"type": "binary", "labels": ["No", "Yes"]},
    "HighChol": {"type": "binary", "labels": ["No", "Yes"]},
    "CholCheck": {"type": "binary", "labels": ["No", "Yes"]},
    "Smoker": {"type": "binary", "labels": ["No", "Yes"]},
    "Stroke": {"type": "binary", "labels": ["No", "Yes"]},
    "HeartDiseaseorAttack": {"type": "binary", "labels": ["No", "Yes"]},
    "PhysActivity": {"type": "binary", "labels": ["No", "Yes"]},
    "Fruits": {"type": "binary", "labels": ["No", "Yes"]},
    "Veggies": {"type": "binary", "labels": ["No", "Yes"]},
    "HvyAlcoholConsump": {"type": "binary", "labels": ["No", "Yes"]},
    "AnyHealthcare": {"type": "binary", "labels": ["No", "Yes"]},
    "NoDocbcCost": {"type": "binary", "labels": ["No", "Yes"]},
    "DiffWalk": {"type": "binary", "labels": ["No", "Yes"]},
    "Sex": {"type": "binary", "labels": ["Female", "Male"]},
    "GenHlth": {"type": "ordinal", "labels": ["Excellent", "Very good", "Good","Fair", "Poor"]},
    "Age": {"type": "ordinal", "labels": [
        "18-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
        "60-64", "65-69", "70-74", "75-79", "80+"]},
    "Education": {"type": "ordinal", "labels": [
        "Never attended", "Grades 1-8", "Grades 9-11", "Grade 12 or GED",
        "Some college", "College graduate"]},
    "Income": {"type": "ordinal", "labels": [
        "< $10k", "$10-15k", "$15-20k", "$20-25k", "$25-35k", "$35-50k",
        "$50-75k", "$75k+"]},
}
def widget_spec(name: str, stats: dict) -> dict:
    base = BRFSS_SPEC.get(name, {})
    uniq = stats.get("unique", [])
    is_binary = (stats.get("n_unique") == 2 and all(u in (0.0, 1.0) for u in uniq))
    if is_binary:
        labels = (base.get("labels")
                  if base.get("type") == "binary" else ["0", "1"])
        return {"kind": "binary", "labels": labels,"default": int(round(stats.get("median", 0)))}
    lo = float(stats.get("min", 0.0))
    hi = float(stats.get("max", 1.0))
    step = 1.0 if float(lo).is_integer() and float(hi).is_integer() else 0.1
    labels = base.get("labels") if base.get("type") == "ordinal" else None
    if (hi - lo) / step <= 60:
        return {"kind": "slider", "min": lo, "max": hi, "step": step,"default": float(stats.get("median", lo)), "labels": labels}
    return {"kind": "number", "min": lo, "max": hi, "step": step,"default": float(stats.get("median", lo)), "labels": labels}

def ordinal_text(spec: dict, value: int, base: int) -> str:
    labels = spec.get("labels") or []
    idx = value - base
    if 0 <= idx < len(labels):
        return f"{value} \u00b7 {labels[idx]}"
    return str(value)

def label_for(spec: dict, value: float) -> str:
    labels = spec.get("labels")
    if spec["kind"] == "binary":
        return labels[int(value)] if labels else str(int(value))
    if labels and spec["kind"] == "slider":
        idx = int(value) - int(spec["min"])
        if 0 <= idx < len(labels):
            return f"{int(value)} · {labels[idx]}"
    if float(value).is_integer():
        return str(int(value))
    return f"{float(value):.1f}"
