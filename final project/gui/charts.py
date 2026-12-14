from __future__ import annotations
from theme import BORDER, DIM, MINT, MUTED
def _fmt(v: float) -> str:
    return f"{v:.3f}"
def convergence_svg(best: list[float], avg: list[float],
                    w: int = 520, h: int = 238) -> str:
    pad_l, pad_r, pad_t, pad_b = 48, 14, 12, 36
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    if not best:
        return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"></svg>')
    lo = min(min(best), min(avg))
    hi = max(max(best), max(avg))
    if hi - lo < 1e-6:
        lo, hi = lo - 0.05, hi + 0.05
    span = hi - lo
    lo, hi = lo - span * 0.08, hi + span * 0.08
    span = hi - lo
    n = len(best)
    def px(i: int) -> float:
        return pad_l + (pw * i / max(1, n - 1))
    def py(v: float) -> float:
        return pad_t + ph - (v - lo) / span * ph
    def path(vals: list[float]) -> str:
        return " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(vals))
    grid = []
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
        y = pad_t + ph * f
        val = hi - span * f
        grid.append(
            f'<line x1="{pad_l}" y1="{y:.1f}" x2="{pad_l + pw}" y2="{y:.1f}" '
            f'stroke="{BORDER}" stroke-width="1" opacity="0.65"/>'
            f'<text x="{pad_l - 8}" y="{y + 3.5:.1f}" text-anchor="end" '
            f'font-size="9" fill="{DIM}" font-family="Inter,sans-serif">'
            f'{_fmt(val)}</text>')
    xticks = []
    for i in sorted({0, n // 2, n - 1}):
        xticks.append(
            f'<text x="{px(i):.1f}" y="{pad_t + ph + 15:.1f}" text-anchor="middle" '
            f'font-size="9" fill="{DIM}" font-family="Inter,sans-serif">{i + 1}</text>')
    legend = (
        f'<g transform="translate({pad_l + pw - 116},{pad_t + ph - 34})">'
        f'<line x1="0" y1="0" x2="18" y2="0" stroke="{MINT}" stroke-width="2"/>'
        f'<text x="24" y="3.5" font-size="9.5" fill="{MUTED}" '
        f'font-family="Inter,sans-serif">best</text>'
        f'<line x1="0" y1="15" x2="18" y2="15" stroke="{MUTED}" stroke-width="1.6" '
        f'stroke-dasharray="5 4"/>'
        f'<text x="24" y="18.5" font-size="9.5" fill="{MUTED}" '
        f'font-family="Inter,sans-serif">average</text></g>')
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"
     font-family="Inter,sans-serif" role="img" aria-label="Convergence curve">
  {''.join(grid)}
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ph}"
        stroke="{BORDER}" stroke-width="1"/>
  <line x1="{pad_l}" y1="{pad_t + ph}" x2="{pad_l + pw}" y2="{pad_t + ph}"
        stroke="{BORDER}" stroke-width="1"/>
  <polyline points="{path(avg)}" fill="none" stroke="{MUTED}" stroke-width="1.6"
            stroke-dasharray="5 4" stroke-linejoin="round"/>
  <polyline points="{path(best)}" fill="none" stroke="{MINT}" stroke-width="2"
            stroke-linejoin="round" stroke-linecap="round"/>
  <circle cx="{px(n - 1):.1f}" cy="{py(best[-1]):.1f}" r="3" fill="{MINT}"/>
  {''.join(xticks)}
  {legend}
  <text x="14" y="{pad_t + ph / 2:.1f}" font-size="9.5" fill="{MUTED}"
        text-anchor="middle" transform="rotate(-90 14 {pad_t + ph / 2:.1f})">Fitness</text>
  <text x="{pad_l + pw / 2:.1f}" y="{h - 6}" font-size="9.5" fill="{MUTED}"
        text-anchor="middle">Generation</text>
</svg>"""
