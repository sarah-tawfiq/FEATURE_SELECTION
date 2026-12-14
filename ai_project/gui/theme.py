from __future__ import annotations
BG = "#0B0F14"
CARD = "#11171E"
BORDER = "#1E2A36"
BORDER_SOFT = "#18222D"
TEXT = "#E6EDF3"
MUTED = "#8A98A8"
DIM = "#5A6773"
MINT = "#3DE0B0"
CORAL = "#FF7A45"
AMBER = "#F2B75C"
FIELD = "#0E141B"
PRODUCT = "GA Feature Selection"
MODEL_CHIP = "DT + GA"
def css() -> str:
    return f"""<style>
@font-face {{ font-family:'Inter'; src:url('app/static/Inter.woff2') format('woff2');
  font-weight:100 900; font-style:normal; font-display:swap; }}

html, body, .stApp, [data-testid="stAppViewContainer"] {{
  background:{BG} !important;
  color:{TEXT}; }}
html body, html body .stApp, html body [data-testid="stAppViewContainer"],html body .card, html body .topbar, html body [data-testid="stMarkdownContainer"] {{
  font-family:'Inter','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif;
  -webkit-font-smoothing:antialiased; }}
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],footer, #MainMenu {{ display:none !important; }}
[data-testid="stMainBlockContainer"], .block-container {{
  padding:18px 30px 26px 30px !important; 
  max-width:100% !important; }}
::-webkit-scrollbar {{ width:0; height:0; }}
[data-testid="stVerticalBlock"] {{ gap:14px; }}
[data-testid="stElementContainer"] {{ margin:0 !important; }}
[data-testid="stMarkdownContainer"] {{ margin-bottom:0 !important; }}
[data-testid="stMarkdownContainer"] p {{ margin-bottom:0 !important; }}

/* ---- top bar ---- */
.topbar {{ 
  display:flex; 
  align-items:center; 
  gap:14px; 
  height:52px; }}
.brand {{ display:flex; align-items:center; gap:10px; }}
.brand-name {{ 
  font-size:15px; 
  font-weight:600; 
  letter-spacing:-.2px; 
  color:{TEXT}; }}
.brand-name span {{ color:{MUTED}; font-weight:500; }}
.crumb {{ 
  display:flex; 
  align-items:center; 
  gap:7px; 
  margin-left:6px;
  font-size:11.5px; 
  color:{DIM}; }}
.crumb .sep {{ color:#2A3A48; }}
.crumb .now {{ color:{MUTED}; }}
.topbar-right {{ margin-left:auto; display:flex; align-items:center; gap:9px; }}
.pill {{ 
  display:flex; 
  align-items:center; 
  gap:6px; 
  font-size:10.5px; 
  font-weight:500;
  color:#8FD9C4; 
  background:rgba(61,224,176,.05); 
  border:1px solid rgba(61,224,176,.16);
  padding:5px 10px; 
  border-radius:20px; 
  letter-spacing:.2px; }}
.dot {{ width:5px; height:5px; border-radius:50%; background:#4FCFAE; }}
.chip {{ 
  font-size:10.5px; 
  font-weight:500; 
  color:{MUTED}; 
  background:{CARD};
  border:1px solid {BORDER}; 
  padding:5px 10px; 
  border-radius:7px; 
  letter-spacing:.3px; }}

/* ---- cards ---- */
.card {{ 
  background:{CARD}; 
  border:1px solid {BORDER}; 
  border-radius:12px;
  box-sizing:border-box; 
  display:flex; 
  flex-direction:column; }}
.card-head {{ 
  display:flex; 
  align-items:center; 
  justify-content:space-between;
  margin-bottom:14px; }}
.card-title {{ 
  font-size:9.5px; 
  text-transform:uppercase; 
  letter-spacing:1.5px;
  color:{MUTED}; 
  font-weight:600; }}
.tag {{ 
  font-size:8.5px; 
  letter-spacing:1.1px; 
  color:{MINT};
  background:rgba(61,224,176,.10); 
  border:1px solid rgba(61,224,176,.28);
  padding:3px 7px; 
  border-radius:5px; 
  font-weight:600; }}

/* ---- section labels (mockup: SETTINGS / RESULTS) ---- */
.section-label {{ 
  font-size:10.5px; 
  font-weight:700; 
  letter-spacing:1.7px;
  text-transform:uppercase; 
  color:{TEXT}; 
  margin:12px 0 2px 2px; }}
.section-label i {{ 
  color:{DIM}; 
  font-style:normal; 
  font-weight:500;
  letter-spacing:.5px; 
  text-transform:none; 
  margin-left:7px; }}

/* ---- streamlit containers used as cards ---- */
[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius:12px !important; }}

/* ---- streamlit widget labels ---- */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] span, [data-testid="stWidgetLabel"] div {{
  color:#D6DFE8 !important; font-size:11.5px !important; }}

/* ---- form labels ---- */
.flabel {{ 
  font-size:11.5px; 
  color:#D6DFE8; 
  letter-spacing:.1px; 
  padding-top:9px;
  white-space:nowrap; }}
.hint {{ 
  font-size:9.5px; 
  color:{DIM}; 
  letter-spacing:.1px; 
  padding-top:3px;
  margin-bottom:2px; }}

/* ---- widgets: colour and border only ---- */
[data-testid="stSelectbox"] div[role="group"],
[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
  background:{FIELD} !important; 
  border:1px solid {BORDER} !important;
  border-radius:7px !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"] {{ border-radius:7px !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div > div {{
  background:{FIELD} !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"],
[data-testid="stSelectbox"] div[data-baseweb="select"] *,
[data-testid="stSelectbox"] input,
[data-testid="stSelectbox"] [role="button"],
[data-testid="stSelectbox"] [role="combobox"],
div[data-baseweb="select"] div,
div[data-baseweb="select"] span,
div[data-baseweb="select"] input {{
  color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"] svg,
div[data-baseweb="select"] svg {{
  fill:{MUTED} !important; color:{MUTED} !important; }}

/* ---- form labels ---- */
.flabel {{ 
  font-size:11.5px; 
  color:#D6DFE8; 
  letter-spacing:.1px; 
  padding-top:8px;
  white-space:nowrap; }}
.hint {{ 
  font-size:9.5px; 
  color:{DIM}; 
  letter-spacing:.1px; 
  padding-top:3px;
  margin-bottom:2px; }}

/* ---- widgets: colour and border only ---- */
[data-testid="stSelectbox"] div[role="group"],
[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
  background:{FIELD} !important; 
  border:1px solid {BORDER} !important;
  border-radius:7px !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"] {{ border-radius:7px !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div > div {{
  background:{FIELD} !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"] div,
[data-testid="stSelectbox"] div[data-baseweb="select"] span,
[data-testid="stSelectbox"] div[data-baseweb="select"] p,
[data-testid="stSelectbox"] div[data-baseweb="select"] input {{
  color:{TEXT} !important; -webkit-text-fill-color:{TEXT} !important; }}
[data-testid="stSelectbox"] div[data-baseweb="select"] svg {{
  fill:{MUTED} !important; color:{MUTED} !important; }}
[role="listbox"] {{ background:{CARD} !important; border:1px solid {BORDER} !important;
  border-radius:8px !important; }}
[role="option"] {{ color:{TEXT} !important; }}
[data-testid="stNumberInput"] {{ max-width:100%; }}
[data-testid="stNumberInput"] div[data-baseweb="input"],
[data-testid="stNumberInputContainer"] {{
  background:{FIELD} !important; border:1px solid {BORDER} !important;
  border-radius:7px !important; box-sizing:border-box; }}
[data-testid="stNumberInputContainer"]:focus-within {{ border-color:{MINT} !important; }}
[data-testid="stNumberInputField"], .stNumberInput input {{
  background:transparent !important; color:{TEXT} !important;
  font-variant-numeric:tabular-nums; }}
[data-testid="stTextInput"] [data-baseweb="input"] {{ border-color:{BORDER} !important;
  background:{FIELD} !important; border-radius:7px !important; }}
.dsfield {{ height:30px; background:{FIELD}; border:1px solid {BORDER};
  border-radius:7px; display:flex; align-items:center; padding:0 11px;
  font-size:11.5px; color:{TEXT}; box-sizing:border-box; }}

/* file uploader squeezed down to just its Browse button */
[class*="st-key-ds_file"] [data-testid="stFileUploaderDropzone"] {{
  padding:0 !important; 
  min-height:0 !important; 
  border:none !important;
  background:transparent !important; }}
[class*="st-key-ds_file"] [data-testid="stFileUploaderDropzoneInstructions"] {{
  display:none !important; }}
[class*="st-key-ds_file"] section {{ padding:0 !important; }}
[class*="st-key-ds_file"] button {{ 
  height:30px !important; 
  border-radius:7px !important;
  background:{FIELD} !important; 
  border:1px solid {BORDER} !important;
  color:{TEXT} !important; 
  font-size:11.5px !important; 
  font-weight:500 !important;
  padding:0 12px !important; }}
[class*="st-key-ds_file"] button:hover {{ border-color:{MINT} !important;
  color:{MINT} !important; }}
[class*="st-key-ds_file"] [data-testid="stIconMaterial"] {{ display:none !important; }}
[class*="st-key-ds_file"] [data-testid="stFileUploaderDropzone"] p {{ font-size:0 !important;
  margin:0 !important; }}
[class*="st-key-ds_file"] [data-testid="stFileUploaderDropzone"] p::after {{
  content:"Browse"; font-size:11.5px; color:inherit; letter-spacing:.2px; }}
[class*="st-key-ds_file"] [data-testid="stFileChips"] {{ margin:0 !important; }}
[class*="st-key-ds_file"] [data-testid="stFileChip"] {{ background:transparent !important;
  border:none !important; padding:0 !important; gap:0 !important; }}
[class*="st-key-ds_file"] [data-testid="stFileChip"] > div:first-child,
[class*="st-key-ds_file"] [data-testid="stFileChipName"],
[class*="st-key-ds_file"] [data-testid="stFileChip"] > div:nth-child(2) {{
  display:none !important; }}
[class*="st-key-ds_file"] [data-testid="stFileChipDeleteBtn"] button {{
  background:transparent !important; border:1px solid {BORDER} !important;
  color:{MUTED} !important; width:30px !important; height:30px !important;
  min-height:0 !important; border-radius:7px !important; padding:0 !important; }}
[class*="st-key-ds_file"] [data-testid="stBaseButton-borderlessIcon"] {{
  display:none !important; }}
[class*="st-key-ds_file"] [data-testid="stFileChipDeleteBtn"] button:hover {{
  border-color:{CORAL} !important; color:{CORAL} !important; }}
[class*="st-key-ds_file"] [data-testid="stFileChipDeleteBtn"] svg {{
  width:13px !important; height:13px !important; }}

/* ---- buttons ---- */
[data-testid="stButton"] button, [data-testid="stDownloadButton"] button {{
  background:{FIELD} !important; 
  color:{TEXT} !important;
  border:1px solid {BORDER} !important; 
  border-radius:9px !important;
  font-size:12.5px !important; 
  font-weight:600 !important; }}
[data-testid="stButton"] button p, [data-testid="stButton"] button span,
[data-testid="stButton"] button div {{
  color:{TEXT} !important; 
  font-size:12.5px !important; 
  font-weight:600 !important; }}
[data-testid="stButton"] button:hover {{
  border-color:{MINT} !important; color:{MINT} !important; }}
[class*="st-key-run_ga"] button, [class*="st-key-cmp_all"] button,
[class*="st-key-reset"] button {{
  width:100% !important; 
  height:38px !important; 
  border-radius:9px !important;
  font-size:12.5px !important; 
  font-weight:600 !important; 
  letter-spacing:.2px !important; }}
[class*="st-key-run_ga"] button {{
  background:#2FBF97 !important; 
  color:#04120D !important; 
  border:none !important;
  box-shadow:none !important; }}
[class*="st-key-run_ga"] button:hover {{ background:#3DE0B0 !important; }}
[class*="st-key-cmp_all"] button, [class*="st-key-reset"] button {{
  background:{FIELD} !important; 
  color:{TEXT} !important;
  border:1px solid {BORDER} !important; }}
[class*="st-key-cmp_all"] button:hover, [class*="st-key-reset"] button:hover {{
  border-color:{MINT} !important; color:{MINT} !important; }}
[class*="st-key-run_ga"] button:focus, [class*="st-key-cmp_all"] button:focus,
[class*="st-key-reset"] button:focus {{ box-shadow:none !important; }}
[class*="st-key-run_ga"] button p, [class*="st-key-run_ga"] button span {{
  color:#04120D !important; font-weight:600 !important; }}
[class*="st-key-cmp_all"] button p, [class*="st-key-reset"] button p {{
  color:{TEXT} !important; font-weight:600 !important; }}
[class*="st-key-run_ga"] button:disabled, [class*="st-key-cmp_all"] button:disabled {{
  opacity:.38 !important; box-shadow:none !important; cursor:not-allowed !important; }}
[class*="st-key-run_ga"] button:disabled:hover {{
  background:#2FBF97 !important; color:#04120D !important; }}

/* ---- KPI row ---- */
.kpis {{ display:grid; grid-template-columns:repeat(5, 1fr); gap:9px; }}
.kpi {{ background:#0C1218; border:1px solid {BORDER}; border-radius:9px;
  padding:14px 12px; text-align:center; }}
.kpi-k {{ font-size:8.5px; letter-spacing:1.1px; color:{DIM}; text-transform:uppercase;
  font-weight:600; }}
.kpi-v {{ font-size:17px; font-weight:600; margin-top:5px; letter-spacing:-.3px;
  font-variant-numeric:tabular-nums; }}
.kpi-v small {{ font-size:10.5px; color:{MUTED}; font-weight:500; margin-left:1px; }}

/* ---- chart ---- */
.chart-title {{ font-size:11px; font-weight:600; color:{TEXT}; margin-bottom:8px; }}
.legend {{ display:flex; gap:16px; font-size:9.5px; color:{MUTED}; align-items:center;
  margin-top:4px; }}
.legend i {{ display:inline-block; width:15px; border-top-width:2px;
  border-top-style:solid; margin-right:6px; vertical-align:middle; }}

/* ---- selected features ---- */
.feat-list {{ display:grid; grid-template-columns:1fr 1fr; gap:6px 14px; }}
.feat-row {{ display:flex; align-items:center; gap:6px; font-size:11.5px; }}
.feat-mark {{ font-family:'SFMono-Regular',ui-monospace,Menlo,monospace; font-size:11px;
  width:22px; flex:0 0 auto; }}
.feat-on .feat-mark {{ color:{MINT}; }}
.feat-on .feat-name {{ color:{TEXT}; }}
.feat-off .feat-mark {{ color:{DIM}; }}
.feat-off .feat-name {{ color:{DIM}; }}
.feat-scroll {{ padding-right:2px; }}
.feat-count {{ font-size:9.5px; color:{DIM}; margin-top:8px; }}

/* ---- comparison table ---- */
table.cmp {{ width:100%; border-collapse:collapse; font-size:11.5px;
  font-variant-numeric:tabular-nums; }}
table.cmp th {{ text-align:left; font-size:9.5px; letter-spacing:1.1px;
  text-transform:uppercase; color:{DIM}; font-weight:600; padding:0 12px 7px 0;
  border-bottom:1px solid {BORDER}; }}
table.cmp td {{ padding:9px 12px 9px 0; color:#C6D2DE;
  border-bottom:1px solid {BORDER_SOFT}; }}
table.cmp tr:last-child td {{ border-bottom:none; }}
table.cmp td.num, table.cmp th.num {{ text-align:right; padding-right:0; }}
table.cmp td.best {{ color:{MINT}; font-weight:600; }}

/* ---- prediction result ---- */
.pred {{ display:flex; align-items:baseline; gap:12px; padding:4px 2px; }}
.pred-k {{ font-size:9.5px; letter-spacing:1.3px; text-transform:uppercase;
  color:{DIM}; font-weight:600; }}
.pred-v {{ font-size:15px; font-weight:600; letter-spacing:-.2px; }}
.pred-p {{ font-size:11.5px; color:{MUTED}; font-variant-numeric:tabular-nums; }}

/* ---- misc ---- */
.empty {{ font-size:11px; color:{DIM}; padding:24px 0; text-align:center; }}
.footline {{ font-size:9.5px; color:{DIM}; letter-spacing:.2px; margin-top:6px;
  padding-bottom:2px; }}
</style>"""
