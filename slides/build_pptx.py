"""Build an editable 30-slide PowerPoint deck (GearShift_LG7_Presentation.pptx).

Run from the project root folder:
    pip install python-pptx matplotlib numpy
    python slides/build_pptx.py

Every code output placed on the slides is computed live from gearshift/ and
data/, so the deck always matches your current repository.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent
CHART_DIR = OUT_DIR / "_charts"
PPTX_PATH = OUT_DIR / "GearShift_LG7_Presentation.pptx"

sys.path.insert(0, str(ROOT))

try:
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.util import Inches, Pt
except ImportError as exc:
    print(f"Missing package: {exc}")
    print("Install with:  pip install python-pptx matplotlib numpy")
    raise SystemExit(1)

from gearshift import gearboxes, reciprocal, shared, substitution, transforms, verify


# ── Palette ──────────────────────────────────────────────────────────────
NAVY = RGBColor(0x0F, 0x1B, 0x2D)
SLATE = RGBColor(0x24, 0x38, 0x54)
BG = RGBColor(0xF6, 0xF8, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x17, 0x22, 0x35)
MUTED = RGBColor(0x52, 0x62, 0x7A)
LINE = RGBColor(0xD7, 0xE0, 0xEB)
TERM_BG = RGBColor(0x0D, 0x16, 0x24)
TERM_FG = RGBColor(0xE2, 0xE8, 0xF0)
GOLD = RGBColor(0xE5, 0x98, 0x22)
GOLD_LIGHT = RGBColor(0xFB, 0xBF, 0x24)
GREEN = RGBColor(0x15, 0x80, 0x3D)
RED = RGBColor(0xC9, 0x3B, 0x3B)

ACCENTS = {
    "proj": (RGBColor(0xE5, 0x98, 0x22), RGBColor(0xFD, 0xF4, 0xE3)),
    "p1":   (RGBColor(0x1D, 0x4E, 0xD8), RGBColor(0xEA, 0xF1, 0xFF)),
    "p2":   (RGBColor(0x0F, 0x76, 0x6E), RGBColor(0xE6, 0xF6, 0xF4)),
    "p3":   (RGBColor(0xB4, 0x53, 0x09), RGBColor(0xFE, 0xF3, 0xE2)),
    "p4":   (RGBColor(0x6D, 0x28, 0xD9), RGBColor(0xF2, 0xEC, 0xFF)),
    "p5":   (RGBColor(0x15, 0x80, 0x3D), RGBColor(0xE8, 0xF7, 0xEE)),
}

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"


# ── Helpers for reading data & live formatting ───────────────────────────
def read_text(name: str) -> str:
    return (ROOT / "data" / name).read_text(encoding="utf-8")


def read_json(name: str):
    return json.loads(read_text(name))


def fmt(val):
    if isinstance(val, float):
        return round(val, 4) + 0.0
    if isinstance(val, complex):
        return complex(round(val.real, 4), round(val.imag, 4))
    if isinstance(val, list):
        return [fmt(v) for v in val]
    if isinstance(val, dict):
        return {k: fmt(v) for k, v in val.items()}
    return val


def safe_call(fn, fallback="error"):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return f"{fallback}: {type(exc).__name__}: {exc}"


# ── Generate matplotlib charts ───────────────────────────────────────────
def make_charts(catalogue: dict, two_way_ids: list, requests: list, proposals: list, root_checks: list):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    paths = {}

    # 1. Catalogue 32 vs 8 donut
    fig, ax = plt.subplots(figsize=(4.2, 3.2), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")
    sizes = [len(two_way_ids), len(catalogue) - len(two_way_ids)]
    ax.pie(
        sizes,
        colors=["#15803d", "#c93b3b"],
        startangle=90,
        wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2),
        labels=[f"Two-way\n({sizes[0]})", f"NOT two-way\n({sizes[1]})"],
        textprops=dict(fontsize=10, fontweight="bold", color="#0f1b2d"),
    )
    ax.text(0, 0, f"{sizes[0]}/{len(catalogue)}\n80%", ha="center", va="center",
            fontsize=15, fontweight="bold", color="#0f1b2d")
    ax.set_title("Catalogue Audit (40 Gearboxes)", fontsize=11, fontweight="bold", color="#0f1b2d", pad=8)
    p1 = CHART_DIR / "catalogue_donut.png"
    fig.savefig(p1, bbox_inches="tight", dpi=180)
    plt.close(fig)
    paths["donut"] = p1

    # 2. Supplier feasibility horizontal bar chart
    by_sup = {}
    for e in proposals:
        sup = e["supplier"]
        ok = len(transforms.nonreal_roots(e["coeffs"])) == 0
        by_sup.setdefault(sup, [0, 0])
        by_sup[sup][0 if ok else 1] += 1
    sups = list(by_sup.keys())
    goods = [by_sup[s][0] for s in sups]
    bads = [by_sup[s][1] for s in sups]
    fig, ax = plt.subplots(figsize=(5.0, 2.5), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")
    y = np.arange(len(sups))
    ax.barh(y, goods, color="#15803d", label="Buildable (all real)")
    ax.barh(y, bads, left=goods, color="#c93b3b", label="Unbuildable (complex)")
    ax.set_yticks(y)
    ax.set_yticklabels(sups, fontsize=9.5, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 5)
    ax.set_xlabel("Proposed gearboxes")
    ax.set_title("Supplier Proposals (12 total)", fontsize=11, fontweight="bold", color="#0f1b2d")
    ax.legend(loc="lower right", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    p2 = CHART_DIR / "supplier_bar.png"
    fig.savefig(p2, bbox_inches="tight", dpi=180)
    plt.close(fig)
    paths["suppliers"] = p2

    # 3. Root verification curve V1
    v1 = root_checks[0]
    xs = np.linspace(0.15, 2.35, 400)
    ys = np.polyval(v1["coeffs"], xs)
    fig, ax = plt.subplots(figsize=(5.2, 3.0), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")
    ax.axhline(0, color="#64748b", linewidth=1.2)
    ax.plot(xs, ys, color="#15803d", linewidth=2.4, label="p(x) = x³ − 3.5x² + 3.5x − 1")
    ax.scatter([0.5, 1.0, 2.0], [0, 0, 0], color="#15803d", s=55, zorder=5, label="True roots (0.5, 1, 2)")
    bad_x = 0.55
    bad_y = float(np.polyval(v1["coeffs"], bad_x))
    ax.scatter([bad_x], [bad_y], color="#c93b3b", s=65, zorder=6, label=f"Proposed 0.55 (|p|={abs(bad_y):.4f})")
    ax.annotate("0.55 ≠ 0", xy=(bad_x, bad_y), xytext=(0.68, 0.35),
                arrowprops=dict(arrowstyle="->", color="#c93b3b", lw=1.2),
                fontsize=8.5, fontweight="bold", color="#c93b3b")
    ax.set_xlabel("Gear ratio x")
    ax.set_ylabel("p(x)")
    ax.set_title("V1 Verification: True Roots vs Proposed 0.55", fontsize=10.5, fontweight="bold", color="#0f1b2d")
    ax.legend(fontsize=7.5, loc="upper left")
    ax.grid(alpha=0.25)
    p3 = CHART_DIR / "v1_curve.png"
    fig.savefig(p3, bbox_inches="tight", dpi=180)
    plt.close(fig)
    paths["v1"] = p3

    # 4. Mill speed gap strip (90 to 126 m/min)
    fig, ax = plt.subplots(figsize=(11.2, 2.1), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")
    ax.axvspan(96 / 1.05, 96 / 0.95, color="#15803d", alpha=0.22, label="Covered by r=1.6 (96 m/min ±5%)")
    ax.axvspan(96 / 0.95, 120 / 1.05, color="#c93b3b", alpha=0.18, label="Dead zone (101.1–114.3 m/min)")
    ax.axvspan(120 / 1.05, 120 / 0.95, color="#15803d", alpha=0.22, label="Covered by r=2.0 (120 m/min ±5%)")
    ax.axvline(96.0, color="#0f1b2d", linestyle="--", linewidth=1.2)
    ax.axvline(120.0, color="#0f1b2d", linestyle="--", linewidth=1.2)
    ax.text(96.0, 0.85, "r=1.6\n(96)", ha="center", va="top", fontsize=8, fontweight="bold")
    ax.text(120.0, 0.85, "r=2.0\n(120)", ha="center", va="top", fontsize=8, fontweight="bold")
    ax.text(107.7, 0.72, "DEAD ZONE\n101.1–114.3 m/min", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color="#991b1b")
    for req in requests:
        s = req["speed"]
        if 90 <= s <= 126:
            matched = verify.best_gear(s, catalogue, two_way_ids) is not None
            color = "#15803d" if matched else "#c93b3b"
            ax.scatter([s], [0.22], color=color, s=75, zorder=5, edgecolor="white")
            offset = 0.36 if req["request"] in ("M05", "M20", "M04", "M25") else 0.06
            ax.text(s, offset, f"{req['request']}\n({s})", ha="center", va="center",
                    fontsize=7.3, fontweight="bold", color=color)
    ax.set_xlim(90, 126)
    ax.set_ylim(-0.08, 0.92)
    ax.set_yticks([])
    ax.set_xlabel("Requested belt speed (m/min)")
    ax.set_title("Where All 4 Unmet Rice-Mill Requests Fall", fontsize=10.5, fontweight="bold", color="#0f1b2d")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    p4 = CHART_DIR / "speed_gap.png"
    fig.savefig(p4, bbox_inches="tight", dpi=180)
    plt.close(fig)
    paths["gap"] = p4

    return paths


# ── Slide drawing helpers ────────────────────────────────────────────────
def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=None, line=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_pt)
    if rounded:
        try:
            shp.adjustments[0] = 0.05
        except Exception:
            pass
    return shp


def add_text(slide, x, y, w, h, text, size=14, color=INK, bold=False, font=FONT_SANS, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, title, items, accent, size=13.5, dark=False):
    card_fill = RGBColor(0x16, 0x26, 0x3F) if dark else WHITE
    border = RGBColor(0x2E, 0x45, 0x66) if dark else LINE
    add_rect(slide, x, y, w, h, fill=card_fill, line=border, line_pt=1.0, rounded=True)
    add_text(slide, x + 0.18, y + 0.12, w - 0.36, 0.32, title.upper(), size=10.5,
             color=(GOLD_LIGHT if dark else accent), bold=True)
    tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.44), Inches(w - 0.36), Inches(h - 0.56))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(7)
        r = p.add_run()
        r.text = f"•  {item}"
        r.font.name = FONT_SANS
        r.font.size = Pt(size)
        r.font.color.rgb = (TERM_FG if dark else INK)


def add_term(slide, x, y, w, h, text, accent, size=11.0):
    add_rect(slide, x, y, w, h, fill=TERM_BG, line=None, rounded=True)
    add_rect(slide, x, y, 0.08, h, fill=accent)
    tb = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.12), Inches(w - 0.32), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.line_spacing = 1.25
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MONO
    r.font.size = Pt(size)
    r.font.color.rgb = TERM_FG


def add_hero(slide, x, y, w, h, big, label, accent):
    add_rect(slide, x, y, w, h, fill=NAVY, rounded=True)
    add_rect(slide, x, y + h - 0.08, w, 0.08, fill=accent)
    add_text(slide, x + 0.15, y + 0.22, w - 0.3, h * 0.48, big,
             size=38, color=GOLD_LIGHT, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.2, y + h * 0.54, w - 0.4, h * 0.4, label,
             size=12.5, color=TERM_FG, bold=False, align=PP_ALIGN.CENTER)


def add_notes(slide, note: str):
    ns = slide.notes_slide
    ns.notes_text_frame.text = note


def new_chrome(prs, theme, pill, title, subtitle, slide_no, status=None, dark=False, note=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    accent, soft = ACCENTS[theme]
    set_bg(slide, NAVY if dark else BG)
    add_rect(slide, 0, 0, 13.333, 0.09, fill=accent)

    # Pill
    pill_fill = RGBColor(0x23, 0x34, 0x4E) if dark else soft
    pill_fg = GOLD_LIGHT if dark else accent
    add_rect(slide, 0.55, 0.28, min(6.2, 0.11 * len(pill) + 0.5), 0.32, fill=pill_fill, rounded=True)
    add_text(slide, 0.65, 0.31, 6.2, 0.26, pill.upper(), size=9.5, color=pill_fg, bold=True)

    # Status badge
    if status:
        ok = "miss" not in status.lower()
        st_fill = RGBColor(0xE8, 0xF7, 0xEE) if ok else RGBColor(0xFE, 0xF3, 0xC7)
        st_fg = GREEN if ok else RGBColor(0x92, 0x40, 0x0E)
        add_rect(slide, 10.15, 0.28, 2.63, 0.32, fill=st_fill, rounded=True)
        add_text(slide, 10.22, 0.31, 2.49, 0.26, status, size=9.5, color=st_fg, bold=True, align=PP_ALIGN.CENTER)

    # Title & subtitle
    add_text(slide, 0.55, 0.66, 12.23, 0.58, title, size=24,
             color=(WHITE if dark else NAVY), bold=True)
    if subtitle:
        add_text(slide, 0.55, 1.22, 12.23, 0.36, subtitle, size=13,
                 color=(RGBColor(0xCB, 0xD5, 0xE1) if dark else MUTED))

    # Footer
    foot_bg = RGBColor(0x0A, 0x13, 0x20) if dark else RGBColor(0xEE, 0xF2, 0xF7)
    add_rect(slide, 0, 7.05, 13.333, 0.45, fill=foot_bg)
    add_text(slide, 0.55, 7.12, 8.5, 0.3, "GearShift: the two-way gearbox engine  •  Team LG-7",
             size=9.5, color=MUTED)
    add_text(slide, 10.8, 7.12, 1.98, 0.3, f"Slide {slide_no} / 30",
             size=9.5, color=MUTED, align=PP_ALIGN.RIGHT)
    if note:
        add_notes(slide, note)
    return slide


def build_summary_slide(prs, slide_no, theme, speaker, file_name, chain, big_stat, impact, cmd, next_text, note):
    accent, _ = ACCENTS[theme]
    s = new_chrome(prs, theme, f"Part Summary • {speaker}", f"What {speaker}'s part achieved",
                   file_name, slide_no, status=file_name, note=note)
    # Chain boxes
    n = len(chain)
    gap = 0.28
    bw = (12.23 - gap * (n - 1)) / n
    for i, (tid, desc) in enumerate(chain):
        bx = 0.55 + i * (bw + gap)
        add_rect(s, bx, 1.85, bw, 1.15, fill=WHITE, line=accent, line_pt=2.0, rounded=True)
        add_text(s, bx + 0.1, 1.98, bw - 0.2, 0.38, tid, size=18, color=accent, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, bx + 0.1, 2.38, bw - 0.2, 0.5, desc, size=11, color=MUTED, align=PP_ALIGN.CENTER)
        if i < n - 1:
            add_text(s, bx + bw, 2.15, gap, 0.4, "→", size=18, color=accent, bold=True, align=PP_ALIGN.CENTER)

    add_hero(s, 0.55, 3.45, 6.4, 3.1, big_stat, impact, accent)
    add_term(s, 7.25, 3.45, 5.53, 1.45,
             f"# Run this part live\n$ python demo.py {cmd}\n# Or double-click RUN_DEMO_WINDOWS.bat\n# Press N and type: {cmd}",
             accent, size=12)
    add_bullets(s, 7.25, 5.1, 5.53, 1.45, "Hand-off", [next_text], accent, size=13)


def main() -> int:
    # Load data & compute live results
    catalogue = shared.read_catalogue(read_text("gearboxes.csv"))
    two_way_ids = read_json("two_way.json")["gearboxes"]
    requests = shared.read_requests(read_text("mill_requests.csv"))
    practice = read_json("practice_gearboxes.json")["gearboxes"][:4]
    design0 = read_json("design_requests.json")["designs"][0]
    test_polys = read_json("test_polynomials.json")["polynomials"]
    odd_eqs = read_json("odd_equations.json")["equations"]
    sextics = read_json("sextics.json")["equations"]
    sums = read_json("speed_sums.json")["sums"]
    quartics = read_json("quartics.json")["equations"]
    test_eqs = read_json("test_equations.json")["equations"]
    tx_cases = read_json("transform_cases.json")["equations"]
    proposals = read_json("proposed_equations.json")["equations"]
    root_checks = read_json("root_checks.json")["equations"]

    charts = make_charts(catalogue, two_way_ids, requests, proposals, root_checks)

    gs1_p = safe_call(lambda: [fmt(gearboxes.ratios_from_equation(gearboxes.equation_from_ratios(g["ratios"]))) for g in practice])
    gs1_spd = safe_call(lambda: fmt(gearboxes.belt_speeds(next(iter(catalogue.values()))["ratios"])))
    gs6_bad = safe_call(lambda: gearboxes.not_two_way(catalogue))
    gs12_r = safe_call(lambda: fmt(gearboxes.design_ratios(design0["forward"])))
    gs12_eq = safe_call(lambda: fmt(gearboxes.design_equation(design0["forward"])))
    gs2_out = safe_call(lambda: {e["id"]: reciprocal.kind_of(e["coeffs"]) for e in test_polys[:6]})
    gs7_out = safe_call(lambda: {e["id"]: fmt(reciprocal.remove_unit_root(e["coeffs"])) for e in odd_eqs[:4]})
    gs13_out = safe_call(lambda: {e["id"]: fmt(reciprocal.solve_sextic(e["coeffs"])) for e in sextics[:3]})
    gs3_out = safe_call(lambda: {k: fmt(substitution.pair_from_sum(k)) for k in sums[:6]})
    gs8_out = safe_call(lambda: {e["id"]: fmt(substitution.solve_quartic(e["coeffs"])) for e in quartics[:4]})
    gs14_agree = safe_call(lambda: sum(substitution.agrees_with_numpy(e["coeffs"]) for e in test_eqs))
    gs4_out = safe_call(lambda: {e["id"]: fmt(transforms.reciprocal_transform(e["coeffs"])) for e in tx_cases})
    gs9_out = safe_call(lambda: {e["id"]: fmt(transforms.scale_roots(e["coeffs"], e["k"])) for e in tx_cases})
    gs15_bad = safe_call(lambda: transforms.cannot_be_built({e["id"]: e["coeffs"] for e in proposals}))
    gs10_out = safe_call(lambda: {e["id"]: fmt(verify.residuals(e["coeffs"], e["proposed"])) for e in root_checks})
    gs16_unmet = safe_call(lambda: verify.unmet_requests(requests, catalogue, two_way_ids))
    matched_count = len(requests) - (len(gs16_unmet) if isinstance(gs16_unmet, list) else 0)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s1, NAVY)
    add_rect(s1, 0, 0, 13.333, 0.12, fill=GOLD)
    add_text(s1, 0.75, 1.05, 9, 0.35, "TEAM LG-7  •  LINEAR ALGEBRA ESSENTIALS (MODULES 8 & 9)",
             size=12, color=GOLD_LIGHT, bold=True)
    add_text(s1, 0.75, 1.5, 11.5, 1.8, "GearShift:\nthe two-way gearbox engine",
             size=48, color=WHITE, bold=True)
    add_text(s1, 0.75, 3.45, 9.8, 0.85,
             "Client: GearShift Conveyors Pvt. Ltd. (Imran Sheikh, Chief Engineer — Raichur, fictional)\n"
             "Automated symmetry checks, reciprocal-equation solving, root checks & rice-mill speed matching.",
             size=16, color=RGBColor(0xCB, 0xD5, 0xE1))
    members = [
        ("PART 1 • LEAD", "Bezawada Satya Rugved", "gearboxes.py"),
        ("PART 2", "B Ravi Teja", "reciprocal.py"),
        ("PART 3", "Agolu Sai Charan", "substitution.py"),
        ("PART 4", "Kyama Ramacharan Teja", "transforms.py"),
        ("PART 5", "Gangula Vignesh", "verify.py"),
    ]
    for i, (role, name, fn) in enumerate(members):
        mx = 0.75 + i * 2.38
        add_rect(s1, mx, 4.9, 2.22, 1.35, fill=RGBColor(0x18, 0x2A, 0x45),
                 line=RGBColor(0x2F, 0x48, 0x6B), rounded=True)
        add_text(s1, mx + 0.14, 5.05, 1.94, 0.25, role, size=9.5, color=GOLD_LIGHT, bold=True)
        add_text(s1, mx + 0.14, 5.34, 1.94, 0.45, name, size=12, color=WHITE, bold=True)
        add_text(s1, mx + 0.14, 5.85, 1.94, 0.25, fn, size=10, color=RGBColor(0x94, 0xA3, 0xB8), font=FONT_MONO)
    add_text(s1, 0.75, 6.75, 11.8, 0.35, "Slide 1 / 30", size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    add_notes(s1, "Welcome the panel and introduce Team LG-7 and GearShift Conveyors Pvt. Ltd.")

    # Slide 2: Objective
    s2 = new_chrome(prs, "proj", "Opening • Whole Project", "Objective",
                    "A conveyor maker whose belts must run both ways, and whose catalogue cannot say which gearboxes can.",
                    2, status="Team Lead Overview",
                    note="Highlight the 3 sprints and what success looks like for Imran.")
    add_bullets(s2, 0.55, 1.75, 6.9, 2.4, "The Problem (Raichur Rice Mills)", [
        "GearShift Conveyors (fictional, est. 2009) builds belts and gearboxes for rice mills around Raichur.",
        "Mills load and unload on the same belt — every forward ratio r needs its reverse 1/r.",
        "Some catalogue gearboxes cannot run both ways; engineers worked out speeds by hand.",
    ], ACCENTS["proj"][0], size=13.5)
    add_bullets(s2, 0.55, 4.35, 6.9, 2.35, "What a Good Result Looks Like", [
        "Automatically flag every non-two-way gearbox in the 40-box catalogue.",
        "Solve gearbox equations using reciprocal-equation substitution.",
        "Match mill speed requests within ±5% and design new two-way gearboxes on demand.",
    ], ACCENTS["proj"][0], size=13.5)
    add_hero(s2, 7.75, 1.75, 5.03, 1.9, "40 → 32 / 8", "Catalogue gearboxes audited:\n32 two-way, 8 flagged", ACCENTS["proj"][0])
    add_bullets(s2, 7.75, 3.85, 5.03, 2.85, "Three Sprints Delivered", [
        "Sprint 1: Speeds as roots (GS-1 to GS-5)",
        "Sprint 2: Every gearbox in the catalogue (GS-6 to GS-11)",
        "Sprint 3: Design the two-way gearbox (GS-12 to GS-17)",
    ], ACCENTS["proj"][0], size=13.5)

    # Slide 3: Case study & literature survey
    s3 = new_chrome(prs, "proj", "Opening • Whole Project", "Case study and literature survey",
                    "Linear Algebra Essentials: Modules 8 & 9 (Theory of Equations & Reciprocal Equations).",
                    3, status="Modules 8 & 9",
                    note="Connect each math topic to the file that uses it and cite textbooks.")
    add_bullets(s3, 0.55, 1.75, 5.2, 4.9, "Industrial Case & References", [
        "Belt speed = 60 × gear ratio (m/min). Missing 1/r breaks reversible loading.",
        "Polynomial symmetry reveals two-way capability without solving first.",
        "Course: Linear Algebra Essentials — Modules 8 & 9 (Theory of Equations).",
        "Hall & Knight — Higher Algebra (Reciprocal Equations).",
        "Burnside & Panton — The Theory of Equations.",
    ], ACCENTS["proj"][0], size=13.5)
    add_bullets(s3, 6.0, 1.75, 6.78, 4.9, "Topic → Project Mapping", [
        "Formation from roots  →  Part 1 (gearboxes.py)",
        "Symmetric / anti-symmetric check  →  Part 2 (reciprocal.py)",
        "Dividing out unit roots 1, −1  →  Part 2 (reciprocal.py)",
        "Substitution y = x + 1/x (deg 2–6)  →  Parts 2 & 3 (substitution.py)",
        "Transforms: 1/r, −r, kr  →  Part 4 (transforms.py)",
        "Complex conjugate roots  →  Part 4 (transforms.py)",
        "Residuals & sign-change crossings  →  Part 5 (verify.py)",
    ], ACCENTS["proj"][0], size=13.2)

    # Slide 4: System Architecture
    s4 = new_chrome(prs, "proj", "Opening • Architecture", "How the system fits together",
                    "One file per teammate, one shared contract (shared.py), zero merge conflicts.",
                    4, status="Python 3.10+ & NumPy",
                    note="Explain data flow left to right: data/ -> 5 independent modules -> demo.py.")
    add_bullets(s4, 0.55, 1.9, 3.0, 4.1, "Client Data (data/)", [
        "gearboxes.csv (40)",
        "mill_requests.csv (25)",
        "two_way.json (32)",
        "test_polynomials (20)",
        "test_equations (30)",
        "proposed_equations (12)",
        "+ 9 more JSON files",
    ], NAVY, size=12.5)
    add_bullets(s4, 3.85, 1.9, 5.8, 4.1, "gearshift/ Package (5 Independent Parts)", [
        "Part 1: gearboxes.py — gearbox data (lead) • Bezawada Satya Rugved",
        "Part 2: reciprocal.py — recognising reciprocals • B Ravi Teja",
        "Part 3: substitution.py — substitution solver • Agolu Sai Charan",
        "Part 4: transforms.py — transformations • Kyama Ramacharan Teja",
        "Part 5: verify.py — verification & matching • Gangula Vignesh",
        "Rules: shared.py (BASE_SPEED=60, PAIR_TOL=0.001, MATCH_LIMIT=5%)",
    ], ACCENTS["proj"][0], size=12.5)
    add_bullets(s4, 9.95, 1.9, 2.83, 4.1, "Outputs", [
        "32 two-way, 8 flagged",
        "Custom two-way equations",
        "Sorted roots (largest first)",
        "4 unbuildable proposals",
        "21/25 mill matches",
        "GS-5, 11, 16, 17 writeups",
    ], GREEN, size=12.5)
    add_text(s4, 0.55, 6.25, 12.23, 0.4,
             "Tools: Python 3.10+ & NumPy only (no pandas / SciPy / scikit-learn)   •   Run: python demo.py",
             size=12.5, color=MUTED, align=PP_ALIGN.CENTER, bold=True)

    # Slide 5: GS-1
    s5 = new_chrome(prs, "p1", "Part 1 • Bezawada Satya Rugved • gearshift/gearboxes.py",
                    "GS-1, A gearbox's equation from its gear ratios",
                    "Imran's engineers think in gear ratios; everything we build works on the gearbox equation.",
                    5, status="Finished & Merged",
                    note="Explain np.poly, shared.sorted_roots, and BASE_SPEED=60 m/min.")
    add_bullets(s5, 0.55, 1.8, 6.0, 2.4, "What I Built (GS-1)", [
        "equation_from_ratios: builds (x−r1)(x−r2)… via np.poly as plain floats.",
        "ratios_from_equation: recovers roots via np.roots + shared.sorted_roots.",
        "belt_speeds: computes 60 × ratio (m/min), fastest first.",
    ], ACCENTS["p1"][0])
    add_bullets(s5, 0.55, 4.4, 6.0, 2.25, "Difficulty & Check", [
        "Difficulty: converting NumPy scalars to plain Python floats and sorting roots consistently.",
        "Check: round-tripped P1–P6 and verified G01 belt speeds.",
    ], ACCENTS["p1"][0])
    add_hero(s5, 6.85, 1.8, 5.93, 1.75, "60 m/min", "BASE_SPEED per 1.0 gear ratio", ACCENTS["p1"][0])
    add_term(s5, 6.85, 3.75, 5.93, 2.9,
             f"# demo.py • GS-1\nPractice ratios back (first 4):\n" +
             "\n".join(f"  P{i+1}: {r}" for i, r in enumerate(gs1_p)) +
             f"\n\nG01 belt speeds (m/min):\n  {gs1_spd}",
             ACCENTS["p1"][0], size=11)

    # Slide 6: GS-6
    s6 = new_chrome(prs, "p1", "Part 1 • Bezawada Satya Rugved • gearshift/gearboxes.py",
                    "GS-6, Check all 40 gearboxes in the catalogue",
                    "GS-1 handled one gearbox. GS-6 audits the whole data/gearboxes.csv catalogue.",
                    6, status="Finished & Merged",
                    note="Highlight the two failure modes: 5% reverse mismatch (r*s=1.05) and missing partner.")
    add_bullets(s6, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-6)", [
        "is_two_way: 1 and −1 pair with themselves; others need distinct s with |r·s−1| ≤ 0.001.",
        "check_catalogue: returns equation + two_way flag in catalogue order.",
        "not_two_way: sorted list of failing gearbox IDs.",
    ], ACCENTS["p1"][0])
    add_bullets(s6, 0.55, 4.45, 6.0, 2.2, "Difficulty & Check", [
        "Difficulty: forbidding self-pairing (j != i) while keeping ±1 valid.",
        "Check: all 32 passing gearboxes match data/two_way.json exactly.",
    ], ACCENTS["p1"][0])
    s6.shapes.add_picture(str(charts["donut"]), Inches(7.8), Inches(1.78), height=Inches(3.25))
    add_term(s6, 6.85, 5.2, 5.93, 1.45,
             f"# demo.py • GS-6: not_two_way\n{gs6_bad}\n# 5 off by 5% (r·s=1.05), 3 missing partner",
             ACCENTS["p1"][0], size=11)

    # Slide 7: GS-11
    s7 = new_chrome(prs, "p1", "Part 1 • Bezawada Satya Rugved • writeups/GS-11.md",
                    "GS-11, Imran's request: every speed a mill asks for",
                    "Can existing gearboxes deliver any speed a mill asks for? Honest answer: No.",
                    7, status="Finished & Merged (pass)",
                    note="Walk through the pushback memo recommending verified speeds, gap transparency, and custom designs.")
    add_bullets(s7, 0.55, 1.8, 6.0, 2.35, "Why We Cannot Promise 'Any Speed'", [
        "Finite catalogue gives a discrete set of real-root ratios (60 × r m/min).",
        "Only forward gears on two-way gearboxes qualify.",
        "A request only counts as met within ±5% (MATCH_LIMIT = 0.05).",
    ], ACCENTS["p1"][0])
    add_bullets(s7, 0.55, 4.35, 6.0, 2.3, "Recommended Alternative", [
        "1. Publish verified speeds our 32 two-way gearboxes support today.",
        "2. Flag uncovered requests upfront before sales commits.",
        "3. Design a custom two-way gearbox (GS-12) for gap speeds.",
    ], ACCENTS["p1"][0])
    add_hero(s7, 6.85, 1.8, 5.93, 2.2, "19 speeds", "distinct positive forward speeds\n(7.5 → 480.0 m/min) across 32 boxes", ACCENTS["p1"][0])
    add_bullets(s7, 6.85, 4.25, 5.93, 2.4, "Difficulty & Check", [
        "Difficulty: declining the request constructively while keeping client trust.",
        "Check: grounded in two_way.json, MATCH_LIMIT, and unmet requests M05, M10, M15, M20.",
    ], ACCENTS["p1"][0])

    # Slide 8: GS-12
    s8 = new_chrome(prs, "p1", "Part 1 • Bezawada Satya Rugved • gearshift/gearboxes.py",
                    "GS-12, The gearbox designer",
                    "From the forward ratios a mill wants, design a guaranteed two-way gearbox.",
                    8, status="Finished & Merged",
                    note="Show how forward [2.0, 4.0] becomes symmetric quartic [1.0, -6.75, 12.625, -6.75, 1.0].")
    add_bullets(s8, 0.55, 1.8, 6.0, 2.4, "What I Built (GS-12)", [
        "design_ratios: pairs each forward ratio r with 1/r, fastest first.",
        "design_equation: calls equation_from_ratios on the paired ratios.",
        "design_is_reciprocal: verifies symmetry using shared.same_coeff.",
    ], ACCENTS["p1"][0])
    add_bullets(s8, 0.55, 4.4, 6.0, 2.25, "Difficulty & Check", [
        "Difficulty: scaling symmetry tolerance by max(|c|) and float formatting.",
        "Check: verified on all 8 mill designs in data/design_requests.json.",
    ], ACCENTS["p1"][0])
    add_hero(s8, 6.85, 1.8, 5.93, 1.8, "8 Mills", "custom two-way designs generated\nfrom forward-only inputs", ACCENTS["p1"][0])
    add_term(s8, 6.85, 3.85, 5.93, 2.8,
             f"# demo.py • GS-12\nmill:     {design0['mill']!r}\nforward:  {design0['forward']}\n"
             f"ratios:   {gs12_r}\nequation: {gs12_eq}\n# Symmetric: 1.0 == 1.0, -6.75 == -6.75",
             ACCENTS["p1"][0], size=11)

    # Slide 9: GS-17
    s9 = new_chrome(prs, "p1", "Part 1 • Bezawada Satya Rugved • writeups/GS-17.md",
                    "GS-17, The final report for Imran",
                    "Executive hand-off report for GearShift's owners and rice-mill customers.",
                    9, status="Finished & Merged (pass)",
                    note="Highlight the distinction between symmetry as the rule and reciprocal pairs as a consequence.")
    add_bullets(s9, 0.55, 1.8, 6.0, 2.7, "What the Report Covers", [
        "Full pipeline: ratios → equation → symmetry → roots → checks → 5% match.",
        "Symmetry defines two-way equations; reciprocal pairs follow mathematically.",
        "Honest limits: no torque, wear, heat, lubrication, stock, or cost checks.",
        "Next steps: confirm unmet requests & collect duty-cycle data.",
    ], ACCENTS["p1"][0])
    add_bullets(s9, 0.55, 4.7, 6.0, 1.95, "Difficulty & Check", [
        "Difficulty: explaining numerical tolerances in plain business risk terms.",
        "Check: numbers verified against gearboxes.csv, two_way.json, mill_requests.csv.",
    ], ACCENTS["p1"][0])
    add_hero(s9, 6.85, 1.8, 5.93, 2.0, "84.0%", "21 of 25 mill requests matched within ±5%", ACCENTS["p1"][0])
    add_bullets(s9, 6.85, 4.05, 5.93, 2.6, "Key Report Numbers", [
        "Gearboxes audited: 40 (gearboxes.csv)",
        "Verified two-way: 32 (two_way.json)",
        "Mill requests checked: 25 (mill_requests.csv)",
        "Matched within ±5%: 21 (84.0%)",
    ], ACCENTS["p1"][0])

    # Slide 10: Part 1 summary
    build_summary_slide(
        prs, 10, "p1", "Bezawada Satya Rugved", "gearshift/gearboxes.py",
        [("GS-1", "Equations & speeds"), ("GS-6", "Audit 40 boxes"), ("GS-11", "Client memo"),
         ("GS-12", "Two-way designer"), ("GS-17", "Final report")],
        "40 → 32 / 8",
        "Audited all 40 catalogue gearboxes automatically and designed guaranteed two-way replacements.",
        "gearboxes", "Next speaker: B Ravi Teja — Part 2 (gearshift/reciprocal.py).",
        "Summarize Part 1 and hand over to B Ravi Teja."
    )

    # Slide 11: GS-2
    s11 = new_chrome(prs, "p2", "Part 2 • B Ravi Teja • gearshift/reciprocal.py",
                     "GS-2, Is this equation reciprocal?",
                     "Spot a two-way gearbox from its coefficients alone — without solving it.",
                     11, status="Finished & Merged",
                     note="Honest note: GS-7 section redefines kind_of using == instead of same_coeff tolerance.")
    add_bullets(s11, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-2)", [
        "kind_of: classifies symmetric, anti-symmetric, or neither.",
        "is_reciprocal: True for symmetric or anti-symmetric.",
        "Trims leading zeros; checks symmetric before anti-symmetric.",
    ], ACCENTS["p2"][0])
    add_bullets(s11, 0.55, 4.45, 6.0, 2.2, "Difficulty & Code-Review Note", [
        "Difficulty: handling floating-point tolerances consistently.",
        "Note: GS-7 block redefines kind_of with exact ==; unify with shared.same_coeff.",
    ], ACCENTS["p2"][0])
    add_hero(s11, 6.85, 1.8, 5.93, 1.8, "20 eqs", "10 symmetric • 5 anti-symmetric • 5 neither", ACCENTS["p2"][0])
    add_term(s11, 6.85, 3.85, 5.93, 2.8,
             "# demo.py • GS-2 (first 6)\n" + "\n".join(f"{k}: {v!r}" for k, v in gs2_out.items()),
             ACCENTS["p2"][0], size=12)

    # Slide 12: GS-7
    s12 = new_chrome(prs, "p2", "Part 2 • B Ravi Teja • gearshift/reciprocal.py",
                     "GS-7, Odd degrees: divide out the root 1 or −1",
                     "Take out the direct gear (1) or reverse direct gear (−1) before substitution.",
                     12, status="Finished & Merged",
                     note="Walk through D1: odd symmetric -> root -1 -> [1.0, -2.5, 1.0].")
    add_bullets(s12, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-7)", [
        "unit_root: returns 1 (anti-symmetric), −1 (odd symmetric), else None.",
        "remove_unit_root: synthetic division by (x − root).",
        "Checks |remainder| ≤ 1e-6 × max|c| before returning quotient.",
    ], ACCENTS["p2"][0])
    add_bullets(s12, 0.55, 4.45, 6.0, 2.2, "Difficulty & Check", [
        "Difficulty: sign convention in synthetic division (a[i] + root * q[-1]).",
        "Check: local asserts + exact zero remainders on D1–D4.",
    ], ACCENTS["p2"][0])
    add_hero(s12, 6.85, 1.8, 5.93, 1.75, "±1 out", "reduces odd degrees to even symmetric form", ACCENTS["p2"][0])
    add_term(s12, 6.85, 3.8, 5.93, 2.85,
             "# demo.py • GS-7 (first 4)\n" + "\n".join(f"{k}: {v}" for k, v in gs7_out.items()),
             ACCENTS["p2"][0], size=11)

    # Slide 13: GS-13
    s13 = new_chrome(prs, "p2", "Part 2 • B Ravi Teja • gearshift/reciprocal.py",
                     "GS-13, Degree 6 by substitution",
                     "Three forward gears and their reverses make a sextic — substitution turns it into a cubic.",
                     13, status="Finished & Merged",
                     note="Show [a, b, c, d, c, b, a] -> [a, b, c - 3a, d - 2b].")
    add_bullets(s13, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-13)", [
        "sextic_to_cubic: maps [a, b, c, d, c, b, a] → [a, b, c−3a, d−2b].",
        "solve_sextic: solves cubic for 3 y-values, then x² − yx + 1 = 0.",
        "Returns all 6 roots via shared.sorted_roots.",
    ], ACCENTS["p2"][0])
    add_bullets(s13, 0.55, 4.45, 6.0, 2.2, "Difficulty & Check", [
        "Difficulty: deriving −3a and −2b from y³ = x³ + 3x + 3/x + 1/x³.",
        "Check: verified all 6 roots on S1–S3 against exact gear ratios.",
    ], ACCENTS["p2"][0])
    add_hero(s13, 6.85, 1.8, 5.93, 1.75, "deg 6 → 3", "a·y³ + b·y² + (c−3a)·y + (d−2b) = 0", ACCENTS["p2"][0])
    add_term(s13, 6.85, 3.8, 5.93, 2.85,
             "# demo.py • GS-13 (first 3)\n" + "\n".join(f"{k}: {v}" for k, v in gs13_out.items()),
             ACCENTS["p2"][0], size=11)

    # Slide 14: Part 2 summary
    build_summary_slide(
        prs, 14, "p2", "B Ravi Teja", "gearshift/reciprocal.py",
        [("GS-2", "Classify symmetry"), ("GS-7", "Remove ±1 roots"), ("GS-13", "Sextic → cubic")],
        "deg 6 → 3",
        "Screens 20 test equations by sight and solves 3-pair (6-gear) reversible gearboxes.",
        "reciprocal", "Next speaker: Agolu Sai Charan — Part 3 (gearshift/substitution.py).",
        "Summarize Part 2 and hand over to Agolu Sai Charan."
    )

    # Slide 15: GS-3
    s15 = new_chrome(prs, "p3", "Part 3 • Agolu Sai Charan • gearshift/substitution.py",
                     "GS-3, A gear and its reverse from their sum",
                     "If r + 1/r = k, then x² − kx + 1 = 0 recovers both gears cleanly.",
                     15, status="Finished & Merged",
                     note="Explain |k| < 2 returning None because k² - 4 < 0.")
    add_bullets(s15, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-3)", [
        "pair_from_sum(k): solves (k ± √(k² − 4)) / 2 as [larger, smaller].",
        "Returns None when |k| < 2 (no real gear exists).",
        "sum_of_pair(r): computes the inverse map r + 1/r.",
    ], ACCENTS["p3"][0])
    add_bullets(s15, 0.55, 4.45, 6.0, 2.2, "Difficulty & Check", [
        "Difficulty: guarding math.sqrt against negative discriminants.",
        "Check: r×s = 1 and r+s = k across speed_sums.json, incl. k=2.0 and k=1.5.",
    ], ACCENTS["p3"][0])
    add_hero(s15, 6.85, 1.8, 5.93, 1.75, "|k| ≥ 2", "real-gear condition: k² − 4 ≥ 0", ACCENTS["p3"][0])
    add_term(s15, 6.85, 3.8, 5.93, 2.85,
             "# demo.py • GS-3 (speed_sums.json)\n" + "\n".join(f"{k}: {v}" for k, v in gs3_out.items()),
             ACCENTS["p3"][0], size=11.5)

    # Slide 16: GS-8
    s16 = new_chrome(prs, "p3", "Part 3 • Agolu Sai Charan • gearshift/substitution.py",
                     "GS-8, Degree 4 by substitution",
                     "Two forward gears and their reverses give a quartic — reduce it to a quadratic.",
                     16, status="Finished & Merged",
                     note="Point out Q3 (a=2) proving c shifts by -2a, not -2.")
    add_bullets(s16, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-8)", [
        "quartic_to_quadratic: maps [a, b, c, b, a] → [a, b, c − 2a].",
        "solve_quartic: finds y₁, y₂, then solves x² − yx + 1 = 0 for each.",
        "Handles non-real roots cleanly using np.roots.",
    ], ACCENTS["p3"][0])
    add_bullets(s16, 0.55, 4.45, 6.0, 2.2, "Difficulty & Check", [
        "Difficulty: shifting by −2a (not −2) when leading coeff a ≠ 1 (e.g. Q3: a=2).",
        "Check: verified Q1–Q4 against exact ratios.",
    ], ACCENTS["p3"][0])
    add_hero(s16, 6.85, 1.8, 5.93, 1.75, "deg 4 → 2", "a·y² + b·y + (c − 2a) = 0", ACCENTS["p3"][0])
    add_term(s16, 6.85, 3.8, 5.93, 2.85,
             "# demo.py • GS-8 (first 4)\n" + "\n".join(f"{k}: {v}" for k, v in gs8_out.items()),
             ACCENTS["p3"][0], size=11.5)

    # Slide 17: GS-14
    s17 = new_chrome(prs, "p3", "Part 3 • Agolu Sai Charan • gearshift/substitution.py",
                     "GS-14, The solver: any reciprocal equation up to degree 6",
                     "One unified solver covering every reciprocal equation the catalogue can hold.",
                     17, status="Finished & Merged",
                     note="Show live agrees_with_numpy count out of 30.")
    add_bullets(s17, 0.55, 1.8, 6.0, 2.75, "What I Built (GS-14)", [
        "Step 1: loop dividing out ±1 roots while |p(±1)| ≤ ZERO_TOL × max|p|.",
        "Step 2: recurrence T₀=2, T₁=y, Tₖ=y·Tₖ₋₁−Tₖ₋₂ builds exact poly in y.",
        "Step 3: solve for y, then solve each x² − yx + 1 = 0.",
        "agrees_with_numpy: checks roots against np.roots to 4 decimals.",
    ], ACCENTS["p3"][0])
    add_bullets(s17, 0.55, 4.75, 6.0, 1.9, "Difficulty & Check", [
        "Difficulty: handling repeated ±1 roots with a while loop.",
        f"Check: agrees with np.roots on {gs14_agree} / {len(test_eqs)} equations.",
    ], ACCENTS["p3"][0])
    add_hero(s17, 6.85, 1.8, 5.93, 2.0, f"{gs14_agree} / {len(test_eqs)}",
             "test equations agreeing with np.roots\n(degrees 2 through 6)", ACCENTS["p3"][0])
    add_term(s17, 6.85, 4.05, 5.93, 2.6,
             f"# demo.py • GS-14\n{{'agree': {gs14_agree}, 'out of': {len(test_eqs)}}}\n\n"
             "T0 = 2, T1 = y, Tk = y*T(k-1) - T(k-2)\np_y = c[m] + sum(c[m-k] * T[k])",
             ACCENTS["p3"][0], size=11.5)

    # Slide 18: Part 3 summary
    build_summary_slide(
        prs, 18, "p3", "Agolu Sai Charan", "gearshift/substitution.py",
        [("GS-3", "Pair from sum k"), ("GS-8", "Quartic → quad"), ("GS-14", "Unified deg 2–6")],
        f"{gs14_agree} / {len(test_eqs)}",
        "Unified solver recovers every ratio across 30 reciprocal equations using degree-halving substitution.",
        "substitution", "Next speaker: Kyama Ramacharan Teja — Part 4 (gearshift/transforms.py).",
        "Summarize Part 3 and hand over to Kyama Ramacharan Teja."
    )

    # Slide 19: GS-4
    s19 = new_chrome(prs, "p4", "Part 4 • Kyama Ramacharan Teja • gearshift/transforms.py",
                     "GS-4, Turn a gearbox round: the reciprocal transformation",
                     "Reverse the coefficient list to turn every gear ratio r into 1/r.",
                     19, status="Finished & Merged",
                     note="Honest note: roots_become_reciprocals has lowercase 'false' on 3 guard branches.")
    add_bullets(s19, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-4)", [
        "reciprocal_transform: reverses list and normalizes first entry to 1.0.",
        "roots_become_reciprocals: checks transformed roots match 1/r (tol 1e-4).",
    ], ACCENTS["p4"][0])
    add_bullets(s19, 0.55, 4.45, 6.0, 2.2, "Difficulty & Code-Review Note", [
        "Difficulty: matching complex-sorted root order between 1/r and np.roots.",
        "Note: 3 guard branches write lowercase 'false' instead of 'False' (1-line fix).",
    ], ACCENTS["p4"][0])
    add_hero(s19, 6.85, 1.8, 5.93, 1.6, "r → 1/r", "reverse coeffs & divide by new lead", ACCENTS["p4"][0])
    add_term(s19, 6.85, 3.6, 5.93, 3.05,
             "# demo.py • GS-4 (all 6)\n" + "\n".join(f"{k}: {v}" for k, v in gs4_out.items()),
             ACCENTS["p4"][0], size=10.5)

    # Slide 20: GS-9
    s20 = new_chrome(prs, "p4", "Part 4 • Kyama Ramacharan Teja • gearshift/transforms.py",
                     "GS-9, Run it backwards, make it faster",
                     "Negate roots (−r) or scale by k (kr) directly on the coefficients.",
                     20, status="Finished & Merged",
                     note="Explain highest-power-first index direction for (-1)^(n-i) vs k^i.")
    add_bullets(s20, 0.55, 1.8, 6.0, 2.45, "What I Built (GS-9)", [
        "negate_roots: multiplies entry i by (−1)^(n−i), normalizes to 1.0.",
        "scale_roots(coeffs, k): multiplies entry i by k^i, normalizes to 1.0.",
    ], ACCENTS["p4"][0])
    add_bullets(s20, 0.55, 4.45, 6.0, 2.2, "Difficulty & Check", [
        "Difficulty: keeping highest-power-first indexing straight.",
        "Check: X1 [1,−5,6] scaled by k=2 → [1,−10,24] (roots 4, 6).",
    ], ACCENTS["p4"][0])
    add_hero(s20, 6.85, 1.8, 5.93, 1.6, "O(n)", "coefficient edits — no root finding needed", ACCENTS["p4"][0])
    add_term(s20, 6.85, 3.6, 5.93, 3.05,
             "# demo.py • GS-9: scale_roots (all 6)\n" + "\n".join(f"{k}: {v}" for k, v in gs9_out.items()),
             ACCENTS["p4"][0], size=10.5)

    # Slide 21: GS-15
    s21 = new_chrome(prs, "p4", "Part 4 • Kyama Ramacharan Teja • gearshift/transforms.py",
                     "GS-15, Gears nobody can build: roots that are not real",
                     "A complex ratio like 1.26 ± 0.34i cannot be cut from steel.",
                     21, status="Finished & Merged",
                     note="Point out all 4 unbuildable proposals come from Raichur Engineering.")
    add_bullets(s21, 0.55, 1.8, 5.8, 2.45, "What I Built (GS-15)", [
        "nonreal_roots: extracts roots with |imag| > IMAG_TOL (1e-6).",
        "conjugates_paired: checks every a+bi comes with a−bi.",
        "cannot_be_built: flags supplier equations containing non-real roots.",
    ], ACCENTS["p4"][0])
    add_bullets(s21, 0.55, 4.45, 5.8, 2.2, "Difficulty & Check", [
        "Difficulty: filtering out 1e-16j noise on real roots.",
        "Check: 8 buildable vs 4 unbuildable (all Raichur Engineering).",
    ], ACCENTS["p4"][0])
    s21.shapes.add_picture(str(charts["suppliers"]), Inches(6.75), Inches(1.8), width=Inches(5.95))
    add_term(s21, 6.75, 5.05, 5.95, 1.6,
             f"# demo.py • GS-15: cannot_be_built\n{gs15_bad}\n# All 4 from Raichur Engineering (a ± bi pairs)",
             ACCENTS["p4"][0], size=11)

    # Slide 22: Part 4 summary
    build_summary_slide(
        prs, 22, "p4", "Kyama Ramacharan Teja", "gearshift/transforms.py",
        [("GS-4", "Reverse (1/r)"), ("GS-9", "Negate & scale"), ("GS-15", "Catch non-real")],
        f"{len(gs15_bad)} / {len(proposals)}",
        "Rejected 4 unbuildable supplier proposals before GearShift wasted money ordering them.",
        "transforms", "Next speaker: Gangula Vignesh — Part 5 (gearshift/verify.py).",
        "Summarize Part 4 and hand over to Gangula Vignesh."
    )

    # Slide 23: GS-5
    s23 = new_chrome(prs, "p5", "Part 5 • Gangula Vignesh • writeups/GS-5.md",
                     "GS-5, Note for Imran: why every speed needs its reverse",
                     "Explaining 'two-way' in plain shop-floor language using G05 (Sack Runner 1).",
                     23, status="Finished & Merged (pass)",
                     note="Walk through the two reciprocal pairs in G05: 8 <-> 0.125 and 2.5 <-> 0.4.")
    add_bullets(s23, 0.55, 1.8, 6.0, 2.55, "What I Wrote (GS-5)", [
        "Belt speed is simply 60 × gear ratio (m/min).",
        "Every forward gear r needs 1/r so r × (1/r) = 1.",
        "Missing any reverse partner breaks reliable two-way operation.",
        "Automatic checks replace slow manual inspection.",
    ], ACCENTS["p5"][0])
    add_bullets(s23, 0.55, 4.55, 6.0, 2.1, "Difficulty & Check", [
        "Difficulty: explaining reciprocals clearly without polynomial jargon.",
        "Check: verified against data/sample_gearbox.json (G05).",
    ], ACCENTS["p5"][0])
    add_hero(s23, 6.85, 1.8, 5.93, 2.0, "r × 1/r = 1", "G05 (Sack Runner 1) pairs", ACCENTS["p5"][0])
    add_bullets(s23, 6.85, 4.05, 5.93, 2.6, "Reciprocal Pairs in G05", [
        "8.0 (480 m/min)  ⇄  0.125 (7.5 m/min)",
        "2.5 (150 m/min)  ⇄  0.4 (24 m/min)",
        "Both pairs pass the reciprocal check.",
    ], ACCENTS["p5"][0], size=14.5)

    # Slide 24: GS-10
    s24 = new_chrome(prs, "p5", "Part 5 • Gangula Vignesh • gearshift/verify.py",
                     "GS-10, Check a root: by putting it back, and on a graph",
                     "Every root is checked algebraically (|p(x)|) and graphically (sign changes).",
                     24, status="Finished & Merged",
                     note="Explain V1 where 2.0 has residual 0 and 0.55 misses zero by 0.0326.")
    add_bullets(s24, 0.55, 1.8, 5.8, 2.25, "What I Built (GS-10)", [
        "residuals: |p(x)| via np.polyval for every proposed root.",
        "is_root: checks |p(x)| ≤ tol × Σ|cᵢ|.",
        "sign_change_roots: samples 1299 steps across [lo, hi].",
    ], ACCENTS["p5"][0])
    add_term(s24, 0.55, 4.25, 5.8, 2.4,
             "# demo.py • GS-10 (all 6)\n" + "\n".join(f"{k}: {v}" for k, v in gs10_out.items()),
             ACCENTS["p5"][0], size=11)
    s24.shapes.add_picture(str(charts["v1"]), Inches(6.65), Inches(1.8), width=Inches(6.1))
    add_text(s24, 6.65, 5.65, 6.1, 0.7,
             "Difficulty: choosing step count (1299) so closely spaced sign changes are not missed.",
             size=12, color=MUTED)

    # Slide 25: GS-16
    s25 = new_chrome(prs, "p5", "Part 5 • Gangula Vignesh • gearshift/verify.py",
                     "GS-16, The catalogue report: a gear for each mill request",
                     "Matches 25 mill requests to the closest forward gear of a two-way gearbox (±5%).",
                     25, status="Code Merged • Writeup: miss",
                     note="Show all 4 unmet requests sit in the 101.1-114.3 m/min dead zone. Note GS-16.md grade honestly.")
    s25.shapes.add_picture(str(charts["gap"]), Inches(0.85), Inches(1.7), width=Inches(11.6))
    add_bullets(s25, 0.55, 4.3, 6.0, 2.35, "What I Built (GS-16)", [
        "best_gear: searches only two-way boxes & forward gears within 5%.",
        "match_requests & unmet_requests: returns ID or None for all 25.",
        "Status note: code is merged; writeups/GS-16.md was graded miss.",
    ], ACCENTS["p5"][0], size=13)
    add_bullets(s25, 6.8, 4.3, 5.98, 2.35, "Result & Recommendation", [
        f"Matched: {matched_count} / {len(requests)} (84.0%). Unmet: {gs16_unmet}.",
        "Difficulty: preserving first-found tie-break order.",
        "Adding forward ratio 1.8 (108 m/min) covers all 4 unmet requests → 100%.",
    ], ACCENTS["p5"][0], size=13)

    # Slide 26: Part 5 summary
    build_summary_slide(
        prs, 26, "p5", "Gangula Vignesh", "gearshift/verify.py",
        [("GS-5", "Note for Imran"), ("GS-10", "Verify roots"), ("GS-16", "Match 25 mills")],
        f"{matched_count} / {len(requests)}",
        "Matches 84% of mill requests instantly and pinpoints the exact 101.1–114.3 m/min speed gap.",
        "verify", "Next: run the full project live (python demo.py).",
        "Summarize Part 5 and transition into the live demo."
    )

    # Slide 27: Live demo
    s27 = new_chrome(prs, "proj", "Closing • Live Demo", "Live demo",
                     "Running all 5 parts in order on GearShift's read-only data files.",
                     27, status="15 Demo Steps", dark=True,
                     note="Switch to terminal or double-click RUN_DEMO_WINDOWS.bat.")
    add_term(s27, 0.55, 1.9, 6.4, 4.5,
             "# Option 1: Double-click\nRUN_DEMO_WINDOWS.bat  (auto-runs in 10 s)\n\n"
             "# Option 2: Whole project\n$ python demo.py\n\n"
             "# Option 3: One part at a time\n$ python demo.py gearboxes\n$ python demo.py reciprocal\n"
             "$ python demo.py substitution\n$ python demo.py transforms\n$ python demo.py verify\n\n"
             "$ python check_project.py",
             GOLD, size=12.5)
    add_bullets(s27, 7.25, 1.9, 5.53, 2.65, "How the Demo Works", [
        "Runs every part directly against data/.",
        "60-second safety timeout per step.",
        "Unfinished parts print 'not written yet' and carry on.",
    ], GOLD, dark=True)
    add_bullets(s27, 7.25, 4.75, 5.53, 1.65, "Execution Order", [
        "gearboxes → reciprocal → substitution → transforms → verify",
    ], GOLD, dark=True)

    # Slide 28: Results and limits
    s28 = new_chrome(prs, "proj", "Closing • Results & Limits (GS-17)", "Results and limits",
                     "Numbers taken directly from our final report (writeups/GS-17.md).",
                     28, status="Client Summary",
                     note="Present both wins and honest mechanical/tolerance limits.")
    add_hero(s28, 0.55, 1.8, 3.85, 1.9, f"{len(two_way_ids)} / {len(catalogue)}",
             "catalogue gearboxes verified two-way (80%)", ACCENTS["proj"][0])
    add_hero(s28, 4.74, 1.8, 3.85, 1.9, f"{matched_count} / {len(requests)}",
             "mill requests matched within ±5% (84%)", GREEN)
    add_hero(s28, 8.93, 1.8, 3.85, 1.9, f"{len(gs15_bad)} / {len(proposals)}",
             "supplier proposals rejected (complex roots)", RED)
    add_bullets(s28, 0.55, 4.0, 5.95, 2.65, "What GearShift Can Do Now", [
        "Audit all 40 gearboxes automatically in under a second.",
        "Design guaranteed two-way gearboxes from forward speeds.",
        "Block unbuildable supplier proposals before purchase.",
        "Quote mill requests within ±5% immediately.",
    ], GREEN)
    add_bullets(s28, 6.83, 4.0, 5.95, 2.65, "Limits (Honest Caveats)", [
        "Does not model torque, wear, heat, lubrication, or defects.",
        "Fixed tolerances (0.001, 1e-6×max|c|) can flip near-boundary boxes.",
        "Matching ignores stock availability, cost, and delivery schedule.",
    ], RED)

    # Slide 29: Conclusion and future work
    s29 = new_chrome(prs, "proj", "Closing • Conclusion", "Conclusion and future work",
                     "From Theory of Equations in class to a practical engine for GearShift Conveyors.",
                     29, status="Next Steps",
                     note="Cover learnings, next engineering steps, and data needed from GearShift.")
    add_bullets(s29, 0.55, 1.8, 3.85, 4.85, "What We Learned", [
        "Symmetry encodes a real two-way mechanical constraint.",
        "y = x + 1/x halves degree 4 & 6 gearboxes cleanly.",
        "Real floats need COEF_TOL, PAIR_TOL, and IMAG_TOL.",
        "Honest pushback (GS-11) builds client trust.",
    ], ACCENTS["p1"][0], size=13)
    add_bullets(s29, 4.74, 1.8, 3.85, 4.85, "Build Next", [
        "Design a ratio 1.8 (108 m/min) two-way gearbox → 100% mill coverage.",
        "Unify kind_of tolerance in reciprocal.py.",
        "Fix false → False in transforms.py & add unit tests.",
        "Re-run acceptance suite & finalize GS-16 writeup.",
    ], ACCENTS["p3"][0], size=13)
    add_bullets(s29, 8.93, 1.8, 3.85, 4.85, "Needed From Client", [
        "Torque, load, and duty-cycle limits per gearbox.",
        "Updated tolerance policy for boundary ratios.",
        "Mechanical sign-off, stock, cost & lead times.",
        "Owner confirmation on M05, M10, M15, M20.",
    ], ACCENTS["p5"][0], size=13)

    # Slide 30: Thank you
    s30 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s30, NAVY)
    add_rect(s30, 0, 0, 13.333, 0.12, fill=GOLD)
    add_text(s30, 0.75, 2.0, 11.8, 1.2, "Thank you!", size=56, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s30, 0.75, 3.25, 11.8, 0.55, "Questions & Discussion", size=24, color=GOLD_LIGHT, bold=True, align=PP_ALIGN.CENTER)
    add_rect(s30, 1.4, 4.35, 10.53, 1.4, fill=RGBColor(0x18, 0x2A, 0x45),
             line=RGBColor(0x2F, 0x48, 0x6B), rounded=True)
    add_text(s30, 1.6, 4.55, 10.13, 0.3, "TEAM LG-7  •  GEARSHIFT: THE TWO-WAY GEARBOX ENGINE",
             size=11, color=RGBColor(0x94, 0xA3, 0xB8), bold=True, align=PP_ALIGN.CENTER)
    add_text(s30, 1.6, 4.92, 10.13, 0.65,
             "Bezawada Satya Rugved (Lead)  •  B Ravi Teja  •  Agolu Sai Charan\nKyama Ramacharan Teja  •  Gangula Vignesh",
             size=15.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s30, 0.75, 6.75, 11.8, 0.35, "Slide 30 / 30", size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    add_notes(s30, "Thank the evaluators and invite questions.")

    prs.save(str(PPTX_PATH))
    print(f"Saved 30-slide PowerPoint deck to: {PPTX_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
