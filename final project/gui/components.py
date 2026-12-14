from __future__ import annotations
import re
import streamlit as st
from theme import BORDER, CORAL, DIM, MINT, MODEL_CHIP, MUTED, PRODUCT, TEXT
def md(html: str) -> None:
    st.markdown(re.sub(r"\n\s*\n", "\n", html), unsafe_allow_html=True)
LOGO = f"""<svg width="27" height="27" viewBox="0 0 27 27">
  <circle cx="13.5" cy="13.5" r="12.4" fill="none" stroke="{MINT}" stroke-width="1.3"
          opacity="0.55"/>
  <polyline points="5.6,14.6 9.4,14.6 11.2,9.6 13.6,18.4 15.6,12.4 17.2,14.6 21.4,14.6"
            fill="none" stroke="{MINT}" stroke-width="1.7" stroke-linecap="round"
            stroke-linejoin="round"/></svg>"""

def topbar_html(ready: bool, subtitle: str, chip_label: str = MODEL_CHIP) -> str:
    state = ('<span class="pill"><span class="dot"></span>Data loaded</span>'
             if ready else
             f'<span class="pill" style="color:{MUTED};'
             f'border-color:{BORDER};background:transparent">'
             f'<span class="dot" style="background:{MUTED};box-shadow:none"></span>'
             f'No data</span>')
    return f"""<div class="topbar">
      <div class="brand">{LOGO}<span class="brand-name">{PRODUCT} <span>· {subtitle}</span></span></div>
      <div class="crumb"><span>Project 26</span><span class="sep">/</span>
        <span class="now">Genetic algorithm</span></div>
      <div class="topbar-right">
        {state}
        <span class="chip">{chip_label} · v1.0</span>
      </div></div>"""

def section_label(text: str, note: str = "") -> str:
    tail = f"<i>{note}</i>" if note else ""
    return f'<div class="section-label">{text}{tail}</div>'

def kpis_html(items: list[tuple[str, str, str]]) -> str:
    cells = "".join(
        f'<div class="kpi"><div class="kpi-k">{label}</div>'
        f'<div class="kpi-v" style="color:{colour}">{value}'
        f'{f"<small>{unit}</small>" if unit else ""}</div></div>'
        for label, value, unit, colour in items)
    return f'<div class="kpis">{cells}</div>'

def features_html(features: list[str], selected: list[str],subtitle: str = "") -> str:
    chosen = set(selected)
    rows = "".join(
        f'<div class="feat-row {"feat-on" if f in chosen else "feat-off"}">'
        f'<span class="feat-mark">{"[x]" if f in chosen else "[ ]"}</span>'
        f'<span class="feat-name">{f}</span></div>' for f in features)
    count = (f'{len(chosen)} of {len(features)} features kept'
             if selected else "Run the GA to see what it keeps")
    head = (f'<div class="card-head"><span class="card-title">Selected features</span>'
            f'<span class="tag" style="border-color:{BORDER};background:transparent;'
            f'color:{MUTED}">{subtitle}</span></div>' if subtitle else
            f'<div class="card-head"><span class="card-title">Selected features</span></div>')
    return (f'{head}<div class="feat-scroll"><div class="feat-list">{rows}</div></div>'
            f'<div class="feat-count">{count}</div>')

def compare_table_html(rows: list[dict] | None) -> str:
    head = ('<table class="cmp"><thead><tr>'
            '<th>Selection / Crossover</th>'
            '<th class="num">Accuracy</th><th class="num">k</th>'
            '<th class="num">Time (s)</th></tr></thead><tbody>')
    if not rows:
        body = (f'<tr><td colspan="4"><div class="empty">Run Compare All to fill '
                f'this table</div></td></tr>')
        return head + body + "</tbody></table>"
    best = max(r["accuracy"] for r in rows)
    body = "".join(
        f'<tr><td>{r["selection"]} / {r["crossover"]}</td>'
        f'<td class="num{" best" if r["accuracy"] == best else ""}">'
        f'{r["accuracy"] * 100:.2f}%</td>'
        f'<td class="num">{r["k"]:.1f}</td>'
        f'<td class="num">{r["seconds"]:.1f}</td></tr>' for r in rows)
    return head + body + "</tbody></table>"
