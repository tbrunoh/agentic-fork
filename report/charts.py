"""SVG charts for the 24/7 agents report. One SVG unit is one point on a Letter page with 0.8 in margins
(content width 497 pt), so every label prints at its stated size: 9.5 to 11 pt. Coast to Dunes palette."""
import math

TIDE, TIDE_D, CANOPY, GOLD, GOLD_INK, SAND, SAND_W, BASALT, STONE, LINE, WASH = (
    "#006B69", "#00524F", "#364E3C", "#BE823C", "#8F5E24", "#E8C69F", "#FAF4EC", "#253239", "#56636A", "#DDD6CB", "#EEF5F4")
FONT = "Inter, Arial, sans-serif"
W = 497  # content width in points
TIER_COL = {"0": "#4A5A62", "1": SAND, "2": GOLD, "3": TIDE}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def t(x, y, s, size=10, fill=BASALT, anchor="start", weight=400, halo=False):
    h = ' stroke="#FFFFFF" stroke-width="3.2" paint-order="stroke" stroke-linejoin="round"' if halo else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}"{h}>{esc(s)}</text>')


def rbar(x, y, w, h, fill, r=3):
    """bar with a rounded data end and a square baseline"""
    if w <= 0.4:
        return ""
    r = min(r, w, h / 2)
    return (f'<path d="M{x:.1f},{y:.1f} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r:.1f} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w - r:.1f} z" fill="{fill}"/>')


def svg(h, body):
    return f'<svg viewBox="0 0 {W} {h:.0f}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">{"".join(body)}</svg>'


def pct(v, d=0):
    from decimal import Decimal, ROUND_HALF_UP
    if v is None:
        return "n/a"
    return f"{(Decimal(repr(v)) * 100).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)}%"


def stacked100(rows, segs, label_w=96, bar_h=17, gap=7, group_gaps=(), min_label=0.06, d=0):
    """rows: (label, {seg: share}); segs: (key, name, colour, text colour). 100% bars, segment values printed inside
    when wide enough. group_gaps: row indexes before which extra space is added."""
    plot = W - label_w - 34
    y, body = 4, []
    for i, (lab, sh) in enumerate(rows):
        if i in group_gaps:
            y += 10
        body.append(t(label_w - 8, y + bar_h / 2 + 3.6, lab, 10.5, BASALT, "end", 500))
        x = label_w
        for si, (k, name, col, tc) in enumerate(segs):
            v = sh.get(k) or 0
            w = plot * v
            if w > 0:
                body.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w - 1.5, 0.5):.1f}" height="{bar_h}" fill="{col}"/>')
                if si == len(segs) - 1 and w < 26:
                    body.append(t(x + w + 3, y + bar_h / 2 + 3.6, pct(v, d), 9.5, BASALT, "start", 600))
                elif v >= min_label and w >= 14:
                    body.append(t(x + w / 2 - 0.75, y + bar_h / 2 + 3.6, pct(v, d), 9.5, tc, "middle", 600))
            x += w
        y += bar_h + gap
    return svg(y, body)


def hbars(rows, label_w=96, bar_h=12, gap=5, xmax=None, fmt=lambda v: pct(v, 1), colour=TIDE, colours=None,
          group_gaps=(), ticks=None, tick_fmt=lambda v: pct(v), note=None):
    """rows: (label, value). colours: optional per-row colours. note: optional per-row text after the value."""
    xmax = xmax or max(v for _, v in rows if v is not None) * 1.18
    plot = W - label_w - 92
    n_extra = sum(1 for g in group_gaps if g < len(rows)) * 10
    h = len(rows) * (bar_h + gap) + n_extra + 22
    body = []
    for tv in (ticks or []):
        x = label_w + plot * tv / xmax
        body.append(f'<line x1="{x:.1f}" y1="2" x2="{x:.1f}" y2="{h - 18}" stroke="{LINE}" stroke-width="0.8"/>')
        body.append(t(x, h - 5, tick_fmt(tv), 9, STONE, "middle"))
    y = 4
    for i, (lab, v) in enumerate(rows):
        if i in group_gaps:
            y += 10
        col = colours[i] if colours else colour
        body.append(t(label_w - 8, y + bar_h / 2 + 3.6, lab, 10.5, BASALT, "end", 500))
        w = plot * (v or 0) / xmax
        body.append(rbar(label_w, y, w, bar_h, col))
        txt = fmt(v) + (("  " + note[i]) if note and note[i] else "")
        body.append(t(label_w + w + 5, y + bar_h / 2 + 3.6, txt, 10, BASALT, "start", 600, True))
        y += bar_h + gap
    return svg(h, body)


def dot_ci(rows, xmin, xmax, label_w=96, row_h=17, ticks=(), tick_fmt=lambda v: pct(v), ref=None, ref_label="",
           fmt=lambda v: pct(v, 1), group_gaps=(), colours=None):
    """rows: (label, point, lo, hi). Dot with 95% interval; value printed at right."""
    plot = W - label_w - 64
    X = lambda v: label_w + plot * (v - xmin) / (xmax - xmin)
    n_extra = sum(1 for g in group_gaps if g < len(rows)) * 10
    h = len(rows) * row_h + n_extra + 34
    body = []
    for tv in ticks:
        body.append(f'<line x1="{X(tv):.1f}" y1="14" x2="{X(tv):.1f}" y2="{h - 18}" stroke="{LINE}" stroke-width="0.8"/>')
        body.append(t(X(tv), h - 5, tick_fmt(tv), 9, STONE, "middle"))
    if ref is not None:
        body.append(f'<line x1="{X(ref):.1f}" y1="10" x2="{X(ref):.1f}" y2="{h - 18}" stroke="{GOLD_INK}" stroke-width="1.2"/>')
        body.append(t(X(ref) + 4, 9, ref_label, 9, GOLD_INK, "start", 600))
    y = 22
    for i, (lab, p, lo, hi) in enumerate(rows):
        if i in group_gaps:
            y += 10
        col = colours[i] if colours else TIDE
        cy = y + row_h / 2 - 4
        body.append(t(label_w - 8, cy + 3.6, lab, 10.5, BASALT, "end", 500))
        if lo is not None and hi is not None:
            body.append(f'<line x1="{X(max(lo, xmin)):.1f}" y1="{cy}" x2="{X(min(hi, xmax)):.1f}" y2="{cy}" stroke="{col}" stroke-width="2.2" stroke-linecap="round" opacity="0.55"/>')
        if p is not None:
            body.append(f'<circle cx="{X(p):.1f}" cy="{cy}" r="4.6" fill="{col}" stroke="#fff" stroke-width="1.6"/>')
            body.append(t(W - 2, cy + 3.6, fmt(p), 10, BASALT, "end", 600, True))
        y += row_h
    return svg(h, body)


def scatter(points, xmax, ymax, xcut, ycut, quad_labels, h=330, label_w=44, xt=(), yt=(), xlab="", ylab="",
            colour_of=lambda p: TIDE, xsqrt=False, bl_low=None):
    """points: (x, y, size, colour, label or None). Quadrant cut lines at xcut, ycut."""
    left, right, top, bottom = label_w, W - 16, 10, h - 34
    X = (lambda v: left + (right - left) * (max(v, 0) / xmax) ** 0.5) if xsqrt else (lambda v: left + (right - left) * v / xmax)
    Y = lambda v: bottom - (bottom - top) * v / ymax
    body = [f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" fill="#FFFFFF" stroke="{LINE}"/>']
    for v in xt:
        body.append(f'<line x1="{X(v):.1f}" y1="{top}" x2="{X(v):.1f}" y2="{bottom}" stroke="{LINE}" stroke-width="0.6"/>')
        body.append(t(X(v), bottom + 13, pct(v, 0 if v == 0 or v >= 0.01 else 1), 9, STONE, "middle"))
    for v in yt:
        body.append(f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="{LINE}" stroke-width="0.6"/>')
        body.append(t(left - 5, Y(v) + 3.2, pct(v), 9, STONE, "end"))
    body.append(f'<line x1="{X(xcut):.1f}" y1="{top}" x2="{X(xcut):.1f}" y2="{bottom}" stroke="{BASALT}" stroke-width="1" stroke-dasharray="3 3"/>')
    body.append(f'<line x1="{left}" y1="{Y(ycut):.1f}" x2="{right}" y2="{Y(ycut):.1f}" stroke="{BASALT}" stroke-width="1" stroke-dasharray="3 3"/>')
    (tl, tr, bl, br) = quad_labels
    for x, y, s, col, lab in sorted(points, key=lambda p: -p[2]):
        body.append(f'<circle cx="{X(min(x, xmax)):.1f}" cy="{Y(min(y, ymax)):.1f}" r="{s:.1f}" fill="{col}" fill-opacity="0.82" stroke="#fff" stroke-width="1.2"/>')
    body.append(t(left + 6, top + 14, tl, 10, GOLD_INK, "start", 700, True))
    body.append(t(right - 6, top + 14, tr, 10, BASALT, "end", 700, True))
    if bl_low is None:
        body.append(t(left + 6, Y(ycut) + 15, bl, 10, STONE, "start", 700, True))
    else:  # stacked in a clear patch low in the quadrant
        for k, word in enumerate(bl.split(" ")):
            body.append(t(left + 16, Y(bl_low) + 12 * k, word, 10, STONE, "start", 700, True))
    body.append(t(right - 6, Y(ycut) + 15, br, 10, TIDE_D, "end", 700, True))
    for x, y, s, col, lab in points:
        if lab:
            body.append(t(X(min(x, xmax)) + s + 3, Y(min(y, ymax)) + 3.4, lab, 9.5, BASALT, "start", 600))
    body.append(t((left + right) / 2, h - 4, xlab, 9.5, STONE, "middle", 600))
    body.append(f'<text transform="translate(11,{(top + bottom) / 2:.0f}) rotate(-90)" font-family="{FONT}" font-size="9.5" fill="{STONE}" text-anchor="middle" font-weight="600">{esc(ylab)}</text>')
    return svg(h, body)


def legend(items):
    """items: (name, colour). HTML legend."""
    return '<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{esc(n)}</span>' for n, c in items) + "</div>"
