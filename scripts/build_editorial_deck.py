"""Generate a refined, executive-academic 10-slide 16:9 pitch deck for RoadShield AI.

Addresses all visual feedback:
- Modern crisp alabaster / midnight-slate / emerald-teal / steel-indigo / terracotta palette.
- Zero footers and zero numbered section headers (01, 02, ...).
- Large, readable typography inside every widget and table.
- True 2x-supersampled technical corridor blueprint (Slide 5) + clean engineering spec table.
- True 2x-supersampled flowchart with orthogonal arrows, diamond decision gate & feedback loop (Slide 6).
- Unified horizontal metrics band + 12.5 pt capability table (Slide 7).
- Clean side-by-side comparison cards instead of cramped 2-row table (Slide 4).
- No clunky bottom tinted left-stripe callout boxes on Slides 2 & 3.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd
from lxml import etree
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from roadshield.storage import location

PROJECT = Path(__file__).resolve().parent.parent
SAMPLE = PROJECT / "submission" / "sample_data"
OUT = PROJECT / "submission"
CHART_DIR = location("tmp/editorial_charts", create_parent=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Modern executive-academic palette (crisp alabaster + midnight slate + emerald teal + steel indigo)
BG = RGBColor(0xF9, 0xFA, 0xFB)          # Alabaster canvas
CARD = RGBColor(0xFF, 0xFF, 0xFF)        # Pure white surface
MIST = RGBColor(0xF1, 0xF4, 0xF8)        # Cool slate tint
MINT = RGBColor(0xEC, 0xF4, 0xF3)        # Soft emerald-teal tint
BLUE_TINT = RGBColor(0xED, 0xF2, 0xF7)   # Soft steel-indigo tint
CORAL_TINT = RGBColor(0xFB, 0xF1, 0xEC)  # Soft terracotta tint
CRIMSON_TINT = RGBColor(0xFA, 0xEF, 0xEF)
AMBER_TINT = RGBColor(0xFB, 0xF6, 0xEB)

BORDER = RGBColor(0xDC, 0xE2, 0xEA)      # Crisp cool border
RULE = RGBColor(0xCB, 0xD5, 0xE1)        # Subtle divider

NAVY = RGBColor(0x0F, 0x22, 0x33)        # Midnight slate (primary headings)
BODY = RGBColor(0x2D, 0x37, 0x48)        # Graphite (body copy)
MUTED = RGBColor(0x5E, 0x6C, 0x7E)       # Cool slate (secondary labels)
TEAL = RGBColor(0x0F, 0x6B, 0x5F)        # Deep emerald teal (positive / verified)
INDIGO = RGBColor(0x1D, 0x4E, 0x89)      # Steel indigo (technical / analytical)
TERRA = RGBColor(0xC0, 0x56, 0x21)       # Terracotta copper (paradox / warning)
CRIMSON = RGBColor(0x9B, 0x2C, 0x2C)     # Crimson (severity / critical)
BRASS = RGBColor(0xB3, 0x8B, 0x3E)       # Subtle brushed brass rule accent
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEX = {
    "bg": "#F9FAFB",
    "card": "#FFFFFF",
    "mist": "#F1F4F8",
    "mint": "#ECF4F3",
    "blue_tint": "#EDF2F7",
    "coral": "#FBF1EC",
    "crimson_tint": "#FAEFEF",
    "border": "#DCE2EA",
    "rule": "#CBD5E1",
    "navy": "#0F2233",
    "body": "#2D3748",
    "muted": "#5E6C7E",
    "teal": "#0F6B5F",
    "indigo": "#1D4E89",
    "terra": "#C05621",
    "crimson": "#9B2C2C",
    "brass": "#B38B3E",
}

SERIF = "Georgia"
SANS = "Carlito"

SW = 13.333
SH = 7.5
ML = 0.50
MR = 0.50
CW = SW - ML - MR  # 12.333 in

FONT_PATHS = {
    "serif": "/usr/share/fonts/truetype/msttcorefonts/Georgia.ttf",
    "serif_b": "/usr/share/fonts/truetype/msttcorefonts/Georgia_Bold.ttf",
    "sans": "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf",
    "sans_b": "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf",
}
SS = 2  # crisp anti-aliased supersampling


def read_json(name: str):
    try:
        p = location(f"results/{name}")
        if p.exists():
            return json.loads(p.read_text())
    except (OSError, RuntimeError):
        pass
    return json.loads((SAMPLE / name).read_text())


def read_csv(name: str) -> pd.DataFrame:
    try:
        p = location(f"results/{name}")
        if p.exists():
            return pd.read_csv(p)
    except (OSError, RuntimeError):
        pass
    return pd.read_csv(SAMPLE / name)


def strip_shadow(shape):
    el = shape._element
    spPr = el.spPr
    for tag in ("effectLst", "effectDag"):
        old = spPr.find(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{tag}")
        if old is not None:
            spPr.remove(old)
    etree.SubElement(spPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}effectLst")
    style = el.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
    if style is not None:
        eff = style.find("{http://schemas.openxmlformats.org/drawingml/2006/main}effectRef")
        if eff is not None:
            eff.set("idx", "0")


def rect(slide, x, y, w, h, fill=CARD, border=BORDER, border_pt=0.75):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if border is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = border
        s.line.width = Pt(border_pt)
    strip_shadow(s)
    return s


def rule(slide, x, y, w, color=BRASS, pt=1.1):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(pt / 72.0))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    strip_shadow(s)
    return s


def vrule(slide, x, y, h, color=BORDER, pt=0.9):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(pt / 72.0), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    strip_shadow(s)
    return s


def txt(slide, x, y, w, h, value, size=11, color=BODY, bold=False, italic=False,
        font=SANS, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.01)
    tf.margin_right = Inches(0.01)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    for idx, line in enumerate(str(value).split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return box


def rich_bullets(slide, x, y, w, h, items, size=11.0, lead_color=NAVY, body_color=BODY,
                 space_after=5.0, line_spacing=1.16, bullet="▪  ", bullet_color=TEAL):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if bullet:
            rb = p.add_run()
            rb.text = bullet
            rb.font.name = SANS
            rb.font.size = Pt(max(8.5, size - 1.2))
            rb.font.color.rgb = bullet_color
            rb.font.bold = True
        if lead:
            rl = p.add_run()
            rl.text = lead + " "
            rl.font.name = SANS
            rl.font.size = Pt(size)
            rl.font.bold = True
            rl.font.color.rgb = lead_color
        r = p.add_run()
        r.text = body
        r.font.name = SANS
        r.font.size = Pt(size)
        r.font.color.rgb = body_color
    return box


def card(slide, x, y, w, h, accent=None, accent_side="top", fill=CARD, border=BORDER, border_pt=0.75):
    c = rect(slide, x, y, w, h, fill=fill, border=border, border_pt=border_pt)
    if accent is not None:
        if accent_side == "top":
            rect(slide, x, y, w, 0.045, fill=accent, border=None)
        elif accent_side == "left":
            rect(slide, x, y, 0.055, h, fill=accent, border=None)
    return c


def slide_chrome(ppt, title: str, subtitle: str = ""):
    slide = ppt.slides.add_slide(ppt.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    rect(slide, 0, 0, SW, 0.05, fill=NAVY, border=None)
    txt(slide, ML, 0.24, CW, 0.56, title, size=26, color=NAVY, bold=True, font=SERIF, line_spacing=1.06)
    if subtitle:
        txt(slide, ML, 0.80, CW, 0.30, subtitle, size=12.0, color=MUTED, italic=True, font=SERIF)
        rule(slide, ML, 1.18, CW, color=TEAL, pt=1.2)
    else:
        rule(slide, ML, 0.90, CW, color=TEAL, pt=1.2)
    return slide


def styled_table(slide, x, y, w, h, headers, rows, col_widths, header_fill=NAVY,
                 font_size=9.8, row_colors=None, align_cols=None, bold_col0=True,
                 col_text_colors=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    def set_borders(cell, bottom="DCE2EA", width_emu=8000):
        tcPr = cell._tc.get_or_add_tcPr()
        for side, col in (("lnL", None), ("lnR", None), ("lnT", None), ("lnB", bottom)):
            old = tcPr.find(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{side}")
            if old is not None:
                tcPr.remove(old)
            ln = etree.SubElement(tcPr, f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{side}", w=str(width_emu))
            if col is None:
                etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}noFill")
            else:
                sf = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill")
                etree.SubElement(sf, "{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr", val=col)

    for ci, label in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        set_borders(cell, bottom="0F6B5F", width_emu=19050)
        p = cell.text_frame.paragraphs[0]
        p.alignment = align_cols[ci] if align_cols else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = str(label)
        r.font.name = SANS
        r.font.size = Pt(font_size - 0.2)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for ri, row in enumerate(rows):
        bg = row_colors.get(ri) if row_colors else (CARD if ri % 2 == 0 else MIST)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.025)
            cell.margin_bottom = Inches(0.025)
            set_borders(cell, bottom="DCE2EA", width_emu=6350)
            p = cell.text_frame.paragraphs[0]
            p.alignment = align_cols[ci] if align_cols else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = SANS
            r.font.size = Pt(font_size)
            override = col_text_colors.get((ri, ci)) if col_text_colors else None
            r.font.bold = (ci == 0 and bold_col0) or (override is not None)
            r.font.color.rgb = override if override is not None else (NAVY if ci == 0 else BODY)
    return shape


# ---------------------------------------------------------------------------
# High-DPI Pillow helpers (charts, technical corridor blueprint & flowchart)
# ---------------------------------------------------------------------------

def pf(kind: str, px: int):
    return ImageFont.truetype(FONT_PATHS[kind], int(px * SS))


def _hex(c: str):
    c = c.lstrip("#")
    return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))


def _canvas(w: int, h: int, bg="#FFFFFF"):
    img = Image.new("RGB", (w * SS, h * SS), _hex(bg))
    return img, ImageDraw.Draw(img)


def _save(img: Image.Image, name: str) -> Path:
    path = CHART_DIR / name
    img.resize((img.width // SS, img.height // SS), Image.Resampling.LANCZOS).save(path, "PNG", optimize=True)
    return path


def _t(d, x, y, text, font, fill="#0F2233", anchor="lt"):
    d.text((x * SS, y * SS), str(text), font=font, fill=_hex(fill), anchor=anchor)


def _ln(d, x1, y1, x2, y2, fill="#CBD5E1", width=1.2):
    d.line([(x1 * SS, y1 * SS), (x2 * SS, y2 * SS)], fill=_hex(fill), width=max(1, int(width * SS)))


def _dashed_ln(d, x1, y1, x2, y2, fill="#FFFFFF", width=2.0, dash=12, gap=9):
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
    pos = 0.0
    while pos < dist:
        end = min(dist, pos + dash)
        _ln(d, x1 + ux * pos, y1 + uy * pos, x1 + ux * end, y1 + uy * end, fill, width)
        pos += dash + gap


def _rc(d, x1, y1, x2, y2, fill=None, outline=None, width=1.2, r=0):
    coords = [(x1 * SS, y1 * SS), (x2 * SS, y2 * SS)]
    kw = dict(fill=_hex(fill) if fill else None, outline=_hex(outline) if outline else None,
              width=max(1, int(width * SS)))
    if r > 0:
        d.rounded_rectangle(coords, radius=r * SS, **kw)
    else:
        d.rectangle(coords, **kw)


def _arrow(d, x1, y1, x2, y2, fill="#0F2233", width=2.2, head=11):
    _ln(d, x1, y1, x2, y2, fill, width)
    ang = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(ang - 0.44), y2 - head * math.sin(ang - 0.44))
    p2 = (x2 - head * math.cos(ang + 0.44), y2 - head * math.sin(ang + 0.44))
    d.polygon([(x2 * SS, y2 * SS), (p1[0] * SS, p1[1] * SS), (p2[0] * SS, p2[1] * SS)], fill=_hex(fill))


def _legend(d, x, y, items, fnt):
    cx = x
    for label, color in items:
        _rc(d, cx, y + 3, cx + 13, y + 14, fill=color)
        _t(d, cx + 18, y + 8, label, fnt, HEX["body"], anchor="lm")
        bb = fnt.getbbox(label)
        cx += 18 + (bb[2] - bb[0]) / SS + 20


# --- Chart 1: Chennai kinematics (Slide 2) ---
def make_chennai_chart(chennai: dict) -> Path:
    img, d = _canvas(1400, 620, HEX["card"])
    ft, fa, fl, fv = pf("serif_b", 23), pf("sans_b", 16), pf("sans", 15), pf("sans_b", 15)
    vt = chennai["vehicle_types"]
    order = ["car", "motorcycle", "light_commercial", "bus", "truck", "auto_rickshaw"]
    short = ["Car", "Moto", "LCV", "Bus", "Truck", "Auto"]
    counts = ["n=800", "n=1,694", "n=40", "n=95", "n=9", "n=366"]
    p50 = [vt[k]["speed_mps_p50"] for k in order]
    p85 = [vt[k]["speed_mps_p85"] for k in order]
    lat = [vt[k]["absolute_lateral_speed_mps_p85"] for k in order]

    px0, py0, px1, py1 = 78, 92, 835, 530
    _t(d, (px0 + px1) / 2, 22, "Observed Speed Distribution (m/s)", ft, HEX["navy"], anchor="mt")
    _legend(d, px0 + 175, 58, [("Median (p50)", HEX["navy"]), ("85th pct (p85)", HEX["indigo"])], fl)
    ymax = 17.5
    for tick in (0, 4, 8, 12, 16):
        yy = py1 - (tick / ymax) * (py1 - py0)
        _ln(d, px0, yy, px1, yy, "#E8EDF3", 1.1)
        _t(d, px0 - 10, yy, f"{tick}", fl, HEX["body"], anchor="rm")
    _ln(d, px0, py1, px1, py1, HEX["rule"], 1.6)
    _ln(d, px0, py0, px0, py1, HEX["rule"], 1.6)

    slot = (px1 - px0) / len(order)
    bw = slot * 0.31
    for i in range(len(order)):
        cx = px0 + slot * (i + 0.5)
        h50 = (p50[i] / ymax) * (py1 - py0)
        h85 = (p85[i] / ymax) * (py1 - py0)
        _rc(d, cx - bw - 2, py1 - h50, cx - 2, py1, fill=HEX["navy"])
        _rc(d, cx + 2, py1 - h85, cx + bw + 2, py1, fill=HEX["indigo"])
        _t(d, cx - bw/2 - 2, py1 - h50 - 7, f"{p50[i]:.1f}", fv, HEX["navy"], anchor="mb")
        _t(d, cx + bw/2 + 2, py1 - h85 - 7, f"{p85[i]:.1f}", fv, HEX["indigo"], anchor="mb")
        _t(d, cx, py1 + 14, short[i], fa, HEX["navy"], anchor="mt")
        _t(d, cx, py1 + 36, counts[i], fl, HEX["muted"], anchor="mt")

    lx0, ly0, lx1, ly1 = 960, 92, 1348, 530
    _t(d, (lx0 + lx1) / 2 - 15, 22, "Lateral Movement (p85)", ft, HEX["navy"], anchor="mt")
    _t(d, (lx0 + lx1) / 2 - 15, 58, "|Lateral speed| (m/s)", fl, HEX["muted"], anchor="mt")
    xmax = 0.44
    for tick in (0.0, 0.1, 0.2, 0.3, 0.4):
        xx = lx0 + (tick / xmax) * (lx1 - lx0)
        _ln(d, xx, ly0, xx, ly1, "#E8EDF3", 1.1)
        _t(d, xx, ly1 + 12, f"{tick:.1f}", fl, HEX["body"], anchor="mt")
    _ln(d, lx0, ly0, lx0, ly1, HEX["rule"], 1.6)
    _ln(d, lx0, ly1, lx1, ly1, HEX["rule"], 1.6)
    rslot = (ly1 - ly0) / len(order)
    bh = rslot * 0.56
    for i in range(len(order)):
        cy = ly0 + rslot * (i + 0.5)
        bw_h = (lat[i] / xmax) * (lx1 - lx0)
        col = HEX["terra"] if order[i] == "motorcycle" else HEX["teal"]
        _rc(d, lx0, cy - bh/2, lx0 + bw_h, cy + bh/2, fill=col)
        _t(d, lx0 - 12, cy, short[i], fa, HEX["navy"], anchor="rm")
        _t(d, lx0 + bw_h + 9, cy, f"{lat[i]:.2f}", fv, col, anchor="lm")
    return _save(img, "v2_chennai.png")


# --- Chart 2: Pothole paradox (Slide 3) ---
def make_paradox_chart(comp: pd.DataFrame) -> Path:
    img, d = _canvas(1480, 680, HEX["card"])
    ft, fa, fl, fv = pf("serif_b", 23), pf("sans_b", 16), pf("sans", 15), pf("sans_b", 16)
    designs = ["existing_damage", "resurfaced", "widened"]
    labels = [("Existing", "Damaged"), ("Resurfaced", "Only"), ("Widened", "(+3.2 m*)")]

    def get(scen, col):
        return [float(comp[(comp.scenario == scen) & (comp.intervention == x)][col].iloc[0]) for x in designs]

    px0, py0, px1, py1 = 80, 96, 695, 585
    _t(d, (px0 + px1) / 2, 22, "Severity-Weighted Conflict Burden", ft, HEX["navy"], anchor="mt")
    _legend(d, px0 + 75, 58, [("Day (10% trucks)", HEX["teal"]), ("Night freight (35%)", HEX["terra"])], fl)
    ymax = 0.88
    for tick in (0.0, 0.2, 0.4, 0.6, 0.8):
        yy = py1 - (tick / ymax) * (py1 - py0)
        _ln(d, px0, yy, px1, yy, "#E8EDF3", 1.1)
        _t(d, px0 - 10, yy, f"{tick:.1f}", fl, HEX["body"], anchor="rm")
    _ln(d, px0, py1, px1, py1, HEX["rule"], 1.6)
    _ln(d, px0, py0, px0, py1, HEX["rule"], 1.6)
    day_b, ngt_b = get("day", "mean_weighted_burden_rate"), get("night_freight", "mean_weighted_burden_rate")
    slot = (px1 - px0) / 3
    bw = slot * 0.30
    for i in range(3):
        cx = px0 + slot * (i + 0.5)
        h1, h2 = (day_b[i] / ymax) * (py1 - py0), (ngt_b[i] / ymax) * (py1 - py0)
        _rc(d, cx - bw - 4, py1 - h1, cx - 4, py1, fill=HEX["teal"])
        _rc(d, cx + 4, py1 - h2, cx + bw + 4, py1, fill=HEX["terra"])
        _t(d, cx - bw/2 - 4, py1 - h1 - 9, f"{day_b[i]:.2f}", fv, HEX["teal"], anchor="mb")
        _t(d, cx + bw/2 + 4, py1 - h2 - 9, f"{ngt_b[i]:.2f}", fv, HEX["terra"], anchor="mb")
        _t(d, cx, py1 + 14, labels[i][0], fa, HEX["navy"], anchor="mt")
        _t(d, cx, py1 + 36, labels[i][1], fl, HEX["muted"], anchor="mt")

    qx0, qy0, qx1, qy1 = 830, 96, 1445, 585
    _t(d, (qx0 + qx1) / 2, 22, "Mean Passenger Travel Time (s)", ft, HEX["navy"], anchor="mt")
    _legend(d, qx0 + 115, 58, [("Day scenario", HEX["navy"]), ("Night freight", HEX["indigo"])], fl)
    ymin, ymax2 = 170.0, 270.0
    for tick in (170, 190, 210, 230, 250, 270):
        yy = qy1 - ((tick - ymin) / (ymax2 - ymin)) * (qy1 - qy0)
        _ln(d, qx0, yy, qx1, yy, "#E8EDF3", 1.1)
        _t(d, qx0 - 10, yy, f"{tick}", fl, HEX["body"], anchor="rm")
    _ln(d, qx0, qy1, qx1, qy1, HEX["rule"], 1.6)
    _ln(d, qx0, qy0, qx0, qy1, HEX["rule"], 1.6)
    day_t, ngt_t = get("day", "mean_passenger_time_s"), get("night_freight", "mean_passenger_time_s")
    for i in range(3):
        cx = qx0 + slot * (i + 0.5)
        h1 = ((day_t[i] - ymin) / (ymax2 - ymin)) * (qy1 - qy0)
        h2 = ((ngt_t[i] - ymin) / (ymax2 - ymin)) * (qy1 - qy0)
        _rc(d, cx - bw - 4, qy1 - h1, cx - 4, qy1, fill=HEX["navy"])
        _rc(d, cx + 4, qy1 - h2, cx + bw + 4, qy1, fill=HEX["indigo"])
        _t(d, cx - bw/2 - 4, qy1 - h1 - 9, f"{day_t[i]:.1f}", fv, HEX["navy"], anchor="mb")
        _t(d, cx + bw/2 + 4, qy1 - h2 - 9, f"{ngt_t[i]:.1f}", fv, HEX["indigo"], anchor="mb")
        _t(d, cx, qy1 + 14, labels[i][0], fa, HEX["navy"], anchor="mt")
        _t(d, cx, qy1 + 36, labels[i][1], fl, HEX["muted"], anchor="mt")
    return _save(img, "v2_paradox.png")


# --- Diagram 1: TRUE Engineering Corridor Blueprint (Slide 5) ---
def make_corridor_blueprint() -> Path:
    W, H = 2280, 560
    img, d = _canvas(W, H, HEX["card"])
    ft = pf("serif_b", 24)
    fb = pf("sans_b", 18)
    fm = pf("sans", 16)
    fs = pf("sans_b", 15)

    # Outer blueprint frame header strip
    _ln(d, 36, 56, W - 36, 56, HEX["rule"], 1.3)
    _t(d, 40, 28, "PLAN VIEW  ·  3.0 KM LEFT-HAND INDIAN CORRIDOR  (SYNTHETIC LOCAL COORDINATES)", fb, HEX["teal"], anchor="lm")
    _t(d, W - 40, 28, "Scale: Longitudinal 0 – 3,000 m   ·   Not to transverse scale   ·   6 vehicle classes", fm, HEX["muted"], anchor="rm")

    # Coordinate helper (x: 0..3000m -> 110..2170)
    def sx(m): return 110 + (m / 3000.0) * 2060
    yc = 290
    hw = 34  # road half-width

    # Branch roads (north Freight Access F + south Village Road V)
    jx = sx(1600)
    _rc(d, jx - 28, 92, jx + 28, yc - hw, fill="#475569", outline=HEX["navy"], width=1.6)
    _rc(d, jx - 28, yc + hw, jx + 28, 472, fill="#475569", outline=HEX["navy"], width=1.6)
    _dashed_ln(d, jx, 102, jx, yc - hw - 6, "#E2E8F0", 2.0, 10, 8)
    _dashed_ln(d, jx, yc + hw + 6, jx, 462, "#E2E8F0", 2.0, 10, 8)

    # Main asphalt carriageway
    _rc(d, sx(0), yc - hw, sx(3000), yc + hw, fill="#243444", outline=HEX["navy"], width=2.0)

    # Highlighted 600 m test segment (700–1300 m) with subtle engineering diagonal hatching
    _rc(d, sx(700), yc - hw, sx(1300), yc + hw, fill="#C05621", outline=HEX["navy"], width=2.0)
    for hx in range(int(sx(700)) - 60, int(sx(1300)) + 20, 26):
        x1, y1 = max(sx(700), hx), yc + hw if hx >= sx(700) else yc + hw - (sx(700) - hx)
        x2, y2 = min(sx(1300), hx + 68), yc - hw if hx + 68 <= sx(1300) else yc - hw + (hx + 68 - sx(1300))
        _ln(d, x1, y1, x2, y2, "#9C4218", 2.0)

    # Highlighted approach segment (1300–1600 m)
    _rc(d, sx(1300), yc - hw, sx(1600), yc + hw, fill="#1D4E89", outline=HEX["navy"], width=2.0)

    # Junction box J with subtle dashed crosswalk/control zone
    _rc(d, jx - 30, yc - hw, jx + 30, yc + hw, fill="#0F2233", outline="#FFFFFF", width=1.8)
    d.ellipse([(jx - 11) * SS, (yc - 11) * SS, (jx + 11) * SS, (yc + 11) * SS], fill=_hex("#FFFFFF"))

    # Center dashed line across main highway
    _dashed_ln(d, sx(0) + 18, yc, sx(1600) - 38, yc, "#F1F5F9", 2.3, 18, 12)
    _dashed_ln(d, sx(1600) + 38, yc, sx(3000) - 18, yc, "#F1F5F9", 2.3, 18, 12)

    # Subtle left-hand driving direction arrows (EB bottom lane, WB top lane)
    for ax in (300, 1950, 2550):
        _arrow(d, sx(ax) - 24, yc + 16, sx(ax) + 30, yc + 16, "#CBD5E1", 2.0, 8)  # EB (left-hand = south/bottom)
        _arrow(d, sx(ax) + 30, yc - 16, sx(ax) - 24, yc - 16, "#CBD5E1", 2.0, 8)  # WB (left-hand = north/top)

    # Dimension tick line along bottom
    dim_y = 492
    _ln(d, sx(0), dim_y, sx(3000), dim_y, HEX["navy"], 1.5)
    for m, lbl, seg_name in [
        (0, "0 m", "W (West)"), (700, "700 m", "M"), (1300, "1,300 m", "A"),
        (1600, "1,600 m", "J (Junction)"), (3000, "3,000 m", "E (East)")
    ]:
        nx = sx(m)
        _ln(d, nx, dim_y - 9, nx, dim_y + 9, HEX["navy"], 2.0)
        if m != 1600:
            _dashed_ln(d, nx, yc + hw + 6, nx, dim_y - 12, HEX["rule"], 1.3, 6, 5)
            _t(d, nx, dim_y + 18, f"{seg_name}  ·  {lbl}", fs, HEX["navy"], anchor="mt")
        else:
            _t(d, nx - 12, dim_y + 18, f"{seg_name}  ·  {lbl}", fs, HEX["teal"], anchor="mt")

    # Segment callouts above road
    def callout(x_mid, y_top, head, sub, col):
        _t(d, x_mid, y_top, head, fb, col, anchor="mt")
        _t(d, x_mid, y_top + 24, sub, fm, HEX["body"], anchor="mt")

    callout((sx(0) + sx(700)) / 2, 162, "Main West (WM/MW)", "16.7 m/s · 1 lane · 3.2 m", HEX["navy"])
    callout((sx(700) + sx(1300)) / 2, 146, "600 m Test Segment (MA/AM)", "8.0 → 16.7 m/s · 1 or 2 lanes", HEX["terra"])
    callout((sx(1300) + sx(1600)) / 2 - 42, 146, "Approach (AJ/JA)", "10 / 16.7 m/s · 1 or 2 lanes", HEX["indigo"])
    callout((sx(1600) + sx(3000)) / 2 + 80, 162, "Main East Highway (JE/EJ)", "16.7 m/s · 1 lane · 3.2 m width", HEX["navy"])

    # Branch callouts
    _t(d, jx + 48, 114, "Freight Access Road  (F, +400 m)", fb, HEX["navy"], anchor="lm")
    _t(d, jx + 48, 138, "12.0 m/s · 1 lane · Night share 35%", fm, HEX["muted"], anchor="lm")
    _t(d, jx + 48, 412, "Village Branch Road  (V, −400 m)", fb, HEX["teal"], anchor="lm")
    _t(d, jx + 48, 436, "10.0 m/s · 1 lane · Settlement access", fm, HEX["muted"], anchor="lm")

    # Legend pill strip in top-right below rule
    _rc(d, 40, 74, 58, 90, fill="#C05621", outline=HEX["navy"], width=1)
    _t(d, 68, 82, "Damaged / Resurfaced Segment", fm, HEX["body"], anchor="lm")
    _rc(d, 355, 74, 373, 90, fill="#1D4E89", outline=HEX["navy"], width=1)
    _t(d, 383, 82, "Widening / Speed-Control Approach", fm, HEX["body"], anchor="lm")
    _t(d, 710, 82, "← →  Left-hand traffic direction (India)", fm, HEX["body"], anchor="lm")

    return _save(img, "v2_corridor_blueprint.png")


# --- Diagram 2: TRUE Engineering Flowchart with Diamond Gate & Feedback Loop (Slide 6) ---
def make_architecture_flowchart() -> Path:
    W, H = 2280, 620
    img, d = _canvas(W, H, HEX["card"])
    ft = pf("serif_b", 20)
    fb = pf("sans_b", 18)
    fm = pf("sans", 15)
    fs = pf("sans_b", 14)

    # Subtle swimlane backdrops separating Observed Data vs Simulation Pipeline
    _rc(d, 26, 22, 410, 594, fill=HEX["mint"], outline="#B6D3CE", width=1.6, r=10)
    _t(d, 218, 48, "REAL-WORLD DATA TRACK", fs, HEX["teal"], anchor="mm")
    _t(d, 218, 68, "(Never merged with sim. labels)", pf("sans", 13), HEX["muted"], anchor="mm")

    _rc(d, 444, 22, 2254, 594, fill=HEX["bg"], outline=HEX["border"], width=1.5, r=10)
    _t(d, 474, 48, "SIMULATION, SURROGATE & VERIFICATION PIPELINE", fs, HEX["navy"], anchor="lm")

    def node(x, y, w, h, title, sub, stroke, fill="#FFFFFF", badge=None):
        _rc(d, x, y, x + w, y + h, fill=fill, outline=stroke, width=2.4, r=10)
        _rc(d, x, y, x + w, y + 8, fill=stroke, outline=None)
        if badge:
            _t(d, x + w/2, y + 26, badge, pf("sans_b", 12), stroke, anchor="mm")
            _t(d, x + w/2, y + 52, title, ft, HEX["navy"], anchor="mm")
            _t(d, x + w/2, y + 88, sub, fm, HEX["body"], anchor="mm")
        else:
            _t(d, x + w/2, y + 36, title, ft, HEX["navy"], anchor="mm")
            _t(d, x + w/2, y + 76, sub, fm, HEX["body"], anchor="mm")

    # Left isolated track nodes
    node(56, 106, 324, 126, "Indian Crash Records", "3,253 rows · 2 corridors\nCorridor holdout classifier", HEX["teal"])
    node(56, 266, 324, 126, "Chennai Trajectories", "108,452 pts · 82,352 pairs\nIDM test (failed baseline)", HEX["teal"])
    node(56, 426, 324, 126, "UK STATS19 2024", "100,927 injury collisions\nSeparate UK-only benchmark", HEX["indigo"])

    # Main horizontal flow (top row)
    node(486, 146, 250, 126, "Corridor Config", "5 real network designs\nDay & night demand", HEX["navy"], badge="INPUTS")
    node(796, 146, 256, 126, "SUMO Digital Twin", "3 km left-hand net\n6 classes · seeds 11, 29", HEX["indigo"], badge="SIMULATE")
    node(1112, 146, 256, 126, "SSM Conflicts", "TTC · PET · DRAC\nReciprocal dedup (680)", HEX["terra"], badge="EXTRACT")
    node(1428, 146, 256, 126, "Severity Scoring", "J = Σ Urgency × Conseq.\nper 1,000 veh-seconds", HEX["crimson"], badge="SCORE")
    node(1744, 146, 260, 126, "ML Surrogates", "GP (Matérn) · RF · XGB\n+ TreeSHAP (grouped CV)", HEX["teal"], badge="LEARN")

    # Top row connecting arrows
    _arrow(d, 736, 209, 796, 209, HEX["navy"], 2.4, 11)
    _arrow(d, 1052, 209, 1112, 209, HEX["navy"], 2.4, 11)
    _arrow(d, 1368, 209, 1428, 209, HEX["navy"], 2.4, 11)
    _arrow(d, 1684, 209, 1744, 209, HEX["navy"], 2.4, 11)

    # Dashed reference arrow from Chennai Trajectories -> SUMO (empirical speeds, NOT IDM fit)
    _dashed_ln(d, 380, 329, 924, 329, HEX["teal"], 2.0, 9, 7)
    _arrow(d, 924, 329, 924, 272, HEX["teal"], 2.0, 10)
    _rc(d, 515, 312, 775, 344, fill=HEX["bg"], outline=None)
    _t(d, 645, 328, "empirical class context (no IDM fit)", pf("sans_b", 13), HEX["teal"], anchor="mm")

    # Lower row: Optimization -> Fresh-seed Verification -> Decision Diamond -> Output
    node(1112, 408, 278, 120, "Constrained Ranking", "Completion ≥ 95% · cost &\nwidth assumptions checked", HEX["navy"], badge="OPTIMIZE")
    node(1450, 408, 278, 120, "Fresh-Seed Re-Run", "SUMO seeds 47 & 59\n(baseline vs. candidate)", HEX["indigo"], badge="VERIFY")

    # Arrow from ML Surrogates down & across to Constrained Ranking (orthogonally routed)
    _ln(d, 1874, 272, 1874, 368, HEX["navy"], 2.4)
    _ln(d, 1874, 368, 1251, 368, HEX["navy"], 2.4)
    _arrow(d, 1251, 368, 1251, 408, HEX["navy"], 2.4, 11)

    # Arrow Ranking -> Fresh-seed
    _arrow(d, 1390, 468, 1450, 468, HEX["navy"], 2.4, 11)

    # Decision Diamond
    dcx, dcy, drx, dry = 1900, 468, 118, 78
    pts = [(dcx, dcy - dry), (dcx + drx, dcy), (dcx, dcy + dry), (dcx - drx, dcy)]
    d.polygon([(px * SS, py * SS) for px, py in pts], fill=_hex(HEX["coral"]), outline=_hex(HEX["terra"]), width=3 * SS)
    _t(d, dcx, dcy - 14, "Improves", fb, HEX["navy"], anchor="mm")
    _t(d, dcx, dcy + 10, "baseline?", fb, HEX["navy"], anchor="mm")
    _t(d, dcx, dcy + 30, "(0 teleports)", pf("sans", 12), HEX["muted"], anchor="mm")
    _arrow(d, 1728, 468, dcx - drx, 468, HEX["navy"], 2.4, 11)

    # YES -> Final Recommendation box
    _arrow(d, dcx + drx, 468, 2064, 468, HEX["teal"], 2.6, 11)
    _t(d, dcx + drx + 22, 448, "YES", pf("sans_b", 13), HEX["teal"], anchor="mm")
    _rc(d, 2064, 408, 2232, 528, fill=HEX["teal"], outline=HEX["navy"], width=2.0, r=10)
    _t(d, 2148, 450, "Candidate", ft, "#FFFFFF", anchor="mm")
    _t(d, 2148, 480, "Report", ft, "#FFFFFF", anchor="mm")
    _t(d, 2148, 506, "Widened*", pf("sans", 14), "#D7EFEA", anchor="mm")

    # NO -> Feedback loop back to Constrained Ranking
    _ln(d, dcx, dcy + dry, dcx, 574, HEX["crimson"], 2.2)
    _ln(d, dcx, 574, 1251, 574, HEX["crimson"], 2.2)
    _arrow(d, 1251, 574, 1251, 528, HEX["crimson"], 2.2, 11)
    _rc(d, 1510, 558, 1705, 588, fill=HEX["bg"], outline=None)
    _t(d, 1608, 573, "NO  →  Reject / next candidate", pf("sans_b", 13), HEX["crimson"], anchor="mm")

    return _save(img, "v2_flowchart.png")


# --- Chart 3: All 5 designs results (Slide 8) ---
def make_results_chart(comp: pd.DataFrame) -> Path:
    img, d = _canvas(2200, 520, HEX["card"])
    ft, fa, fl, fv = pf("serif_b", 23), pf("sans_b", 16), pf("sans", 15), pf("sans_b", 15)
    order = ["widened", "existing_damage", "combined", "resurfaced", "targeted_speed_signal"]
    names = ["Widened (+3.2 m*)", "Existing Damaged", "Combined (Widen+Sig)", "Resurfaced Only", "Targeted Speed+Sig"]
    day_vals = [float(comp[(comp.scenario == "day") & (comp.intervention == x)]["mean_weighted_burden_rate"].iloc[0]) for x in order]
    ngt_vals = [float(comp[(comp.scenario == "night_freight") & (comp.intervention == x)]["mean_weighted_burden_rate"].iloc[0]) for x in order]

    px0, py0, px1, py1 = 235, 84, 1210, 445
    _t(d, (px0 + px1) / 2 - 30, 20, "Conflict Burden Across All 5 Designs (Lower Is Better)", ft, HEX["navy"], anchor="mt")
    _legend(d, px0 + 180, 52, [("Day (10% trucks)", HEX["teal"]), ("Night freight (35% trucks)", HEX["terra"])], fl)
    xmax = 1.60
    for tick in (0.0, 0.4, 0.8, 1.2, 1.6):
        xx = px0 + (tick / xmax) * (px1 - px0)
        _ln(d, xx, py0, xx, py1, "#E8EDF3", 1.1)
        _t(d, xx, py1 + 12, f"{tick:.1f}", fl, HEX["body"], anchor="mt")
    _ln(d, px0, py0, px0, py1, HEX["rule"], 1.6)
    _ln(d, px0, py1, px1, py1, HEX["rule"], 1.6)
    _t(d, (px0 + px1) / 2, py1 + 42, "Severity-Weighted Burden per 1,000 Vehicle-Seconds", fa, HEX["body"], anchor="mt")
    rslot = (py1 - py0) / len(order)
    bh = rslot * 0.34
    for i in range(len(order)):
        cy = py0 + rslot * (i + 0.5)
        w1, w2 = (day_vals[i] / xmax) * (px1 - px0), (ngt_vals[i] / xmax) * (px1 - px0)
        _rc(d, px0, cy - bh - 2, px0 + w1, cy - 2, fill=HEX["teal"])
        _rc(d, px0, cy + 2, px0 + w2, cy + bh + 2, fill=HEX["terra"])
        _t(d, px0 - 14, cy, names[i], fa, HEX["navy"], anchor="rm")
        _t(d, px0 + w1 + 9, cy - bh/2 - 2, f"{day_vals[i]:.2f}", fv, HEX["teal"], anchor="lm")
        _t(d, px0 + w2 + 9, cy + bh/2 + 2, f"{ngt_vals[i]:.2f}", fv, HEX["terra"], anchor="lm")

    sx0, sy0, sx1, sy1 = 1365, 84, 2140, 445
    _t(d, (sx0 + sx1) / 2, 20, "Mobility Trade-Off  (● Day   ■ Night;  Size = Burden)", ft, HEX["navy"], anchor="mt")
    xmin, xmax2, ymin, ymax2 = 194.0, 256.0, 195.0, 265.0
    for tx in (200, 210, 220, 230, 240, 250):
        xx = sx0 + ((tx - xmin) / (xmax2 - xmin)) * (sx1 - sx0)
        _ln(d, xx, sy0, xx, sy1, "#E8EDF3", 1.1)
        _t(d, xx, sy1 + 12, f"{tx}s", fl, HEX["body"], anchor="mt")
    for ty in (200, 215, 230, 245, 260):
        yy = sy1 - ((ty - ymin) / (ymax2 - ymin)) * (sy1 - sy0)
        _ln(d, sx0, yy, sx1, yy, "#E8EDF3", 1.1)
        _t(d, sx0 - 10, yy, f"{ty}s", fl, HEX["body"], anchor="rm")
    _ln(d, sx0, sy0, sx0, sy1, HEX["rule"], 1.6)
    _ln(d, sx0, sy1, sx1, sy1, HEX["rule"], 1.6)
    _t(d, (sx0 + sx1) / 2, sy1 + 42, "Mean Passenger Travel Time (s)", fa, HEX["body"], anchor="mt")
    _t(d, sx0 - 66, (sy0 + sy1) / 2, "Freight", fa, HEX["muted"], anchor="mm")

    cmap = {"widened": HEX["teal"], "existing_damage": HEX["crimson"], "combined": HEX["indigo"],
            "resurfaced": HEX["brass"], "targeted_speed_signal": HEX["terra"]}
    short = {"widened": "Widened", "existing_damage": "Damaged", "combined": "Combined",
             "resurfaced": "Resurfaced", "targeted_speed_signal": "Targeted"}
    offsets = {"widened": (0, -24), "existing_damage": (-8, -24), "combined": (92, 6),
               "resurfaced": (0, 24), "targeted_speed_signal": (86, -42)}

    for _, r in comp[comp.scenario == "night_freight"].iterrows():
        cx = sx0 + ((r.mean_passenger_time_s - xmin) / (xmax2 - xmin)) * (sx1 - sx0)
        cy = sy1 - ((r.mean_freight_time_s - ymin) / (ymax2 - ymin)) * (sy1 - sy0)
        rad = 7 + 10 * r.mean_weighted_burden_rate
        d.rectangle([(cx - rad) * SS, (cy - rad) * SS, (cx + rad) * SS, (cy + rad) * SS],
                    fill=_hex(cmap[r.intervention]), outline=_hex(HEX["navy"]), width=2 * SS)
    for _, r in comp[comp.scenario == "day"].iterrows():
        cx = sx0 + ((r.mean_passenger_time_s - xmin) / (xmax2 - xmin)) * (sx1 - sx0)
        cy = sy1 - ((r.mean_freight_time_s - ymin) / (ymax2 - ymin)) * (sy1 - sy0)
        rad = 7 + 10 * r.mean_weighted_burden_rate
        d.ellipse([(cx - rad) * SS, (cy - rad) * SS, (cx + rad) * SS, (cy + rad) * SS],
                  fill=_hex(cmap[r.intervention]), outline=_hex(HEX["navy"]), width=2 * SS)
    for _, r in comp[comp.scenario == "day"].iterrows():
        cx = sx0 + ((r.mean_passenger_time_s - xmin) / (xmax2 - xmin)) * (sx1 - sx0)
        cy = sy1 - ((r.mean_freight_time_s - ymin) / (ymax2 - ymin)) * (sy1 - sy0)
        dx, dy = offsets[r.intervention]
        if r.intervention in ("combined", "targeted_speed_signal"):
            _ln(d, cx + 12, cy, cx + dx - 38, cy + dy, HEX["muted"], 1.1)
        _t(d, cx + dx, cy + dy, short[r.intervention], fv, HEX["navy"], anchor="mm")
    return _save(img, "v2_results.png")


# --- Chart 4: TreeSHAP (Slide 9) ---
def make_shap_chart(shap_data: dict) -> Path:
    img, d = _canvas(900, 515, HEX["card"])
    ft, fa, fl, fv = pf("serif_b", 22), pf("sans_b", 16), pf("sans", 15), pf("sans_b", 16)
    items = sorted(shap_data["mean_absolute_contribution"].items(), key=lambda kv: kv[1], reverse=True)
    lmap = {"approach_speed": "Approach speed", "lanes": "Approach lanes",
            "truck_share": "Truck share", "surface_speed": "Surface speed", "signal": "Junction signal"}
    labels = [lmap.get(k, k) for k, _ in items]
    vals = [float(v) for _, v in items]
    colors = [HEX["crimson"], HEX["teal"], HEX["indigo"], HEX["terra"], HEX["muted"]]

    px0, py0, px1, py1 = 195, 78, 845, 435
    _t(d, 450, 24, "XGBoost Burden Surrogate — TreeSHAP", ft, HEX["navy"], anchor="mt")
    xmax = max(vals) * 1.28
    for tick in (0.00, 0.05, 0.10, 0.15, 0.20, 0.25):
        if tick > xmax:
            break
        xx = px0 + (tick / xmax) * (px1 - px0)
        _ln(d, xx, py0, xx, py1, "#E8EDF3", 1.1)
        _t(d, xx, py1 + 12, f"{tick:.2f}", fl, HEX["body"], anchor="mt")
    _ln(d, px0, py0, px0, py1, HEX["rule"], 1.5)
    _ln(d, px0, py1, px1, py1, HEX["rule"], 1.5)
    _t(d, (px0 + px1) / 2, py1 + 42, "Mean |TreeSHAP Contribution| (Burden Units)", fa, HEX["body"], anchor="mt")
    rslot = (py1 - py0) / len(vals)
    bh = rslot * 0.56
    for i, (lbl, val) in enumerate(zip(labels, vals)):
        cy = py0 + rslot * (i + 0.5)
        bw_h = (val / xmax) * (px1 - px0)
        _rc(d, px0, cy - bh/2, px0 + max(3, bw_h), cy + bh/2, fill=colors[i])
        _t(d, px0 - 14, cy, lbl, fa, HEX["navy"], anchor="rm")
        _t(d, px0 + max(3, bw_h) + 10, cy, f"{val:.3f}", fv, colors[i], anchor="lm")
    return _save(img, "v2_shap.png")


# ---------------------------------------------------------------------------
# Build the 10-slide presentation
# ---------------------------------------------------------------------------

def build_deck() -> Path:
    comp = read_csv("comparison.csv")
    recs = read_json("recommendations.json")
    models = read_json("model_metrics.json")
    chennai = read_json("chennai_behaviour.json")
    shap_data = read_json("corridor_shap.json")

    c_chennai = make_chennai_chart(chennai)
    c_paradox = make_paradox_chart(comp)
    c_blueprint = make_corridor_blueprint()
    c_flow = make_architecture_flowchart()
    c_results = make_results_chart(comp)
    c_shap = make_shap_chart(shap_data)

    def row(scen, design):
        return comp[(comp.scenario == scen) & (comp.intervention == design)].iloc[0]

    day_dmg, day_res = row("day", "existing_damage"), row("day", "resurfaced")
    ngt_dmg = row("night_freight", "existing_damage")
    rec_day = next(r for r in recs if r["scenario"] == "day")
    rec_ngt = next(r for r in recs if r["scenario"] == "night_freight")

    ppt = Presentation()
    ppt.slide_width = Inches(SW)
    ppt.slide_height = Inches(SH)

    # =========================================================================
    # SLIDE 1 — NOVELTY FIRST (Cover + LARGER Dossier Text)
    # =========================================================================
    s = ppt.slides.add_slide(ppt.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    rect(s, 0, 0, SW, 0.11, fill=NAVY, border=None)
    rect(s, 0, 0.11, SW, 0.035, fill=TEAL, border=None)

    # Right dossier — noticeably larger, bolder, crisp text
    rx, rw = 8.68, 4.15
    card(s, rx, 0.50, rw, 6.54, accent=TEAL, accent_side="top", fill=MIST, border=BORDER)
    txt(s, rx + 0.28, 0.72, rw - 0.56, 0.30, "COMPETITION DOSSIER", size=12.2, color=TEAL, bold=True)
    rule(s, rx + 0.28, 1.05, rw - 0.56, color=TEAL, pt=1.1)
    dossier = [
        ("Challenge", "Road Safety Innovation Challenge & Hackathon 2027"),
        ("Organizers", "IIT Madras · CoERS · RBG Labs"),
        ("Primary Theme", "Safer Speeds on Rural Roads & Highways"),
        ("Secondary Theme", "Protecting Two-Wheeler Riders & Pedestrians"),
        ("Research Scope", "Indian mixed-traffic corridor · 3 km digital twin"),
        ("Prototype Status", "Working PoC · 20 SUMO runs + 12 fresh-seed checks"),
    ]
    yy = 1.24
    for k, v in dossier:
        txt(s, rx + 0.28, yy, rw - 0.56, 0.22, k.upper(), size=9.8, color=INDIGO, bold=True)
        txt(s, rx + 0.28, yy + 0.22, rw - 0.56, 0.52, v, size=13.2, color=NAVY,
            bold=(k in ("Primary Theme", "Prototype Status")), line_spacing=1.12)
        yy += 0.80
    rule(s, rx + 0.28, 6.08, rw - 0.56, color=RULE, pt=0.9)
    txt(s, rx + 0.28, 6.20, rw - 0.56, 0.72,
        "“An infrastructure decision-support tool — not a driver warning app.”",
        size=13.4, color=CRIMSON, italic=True, font=SERIF, line_spacing=1.18)

    # Left masthead
    txt(s, ML, 0.88, 7.8, 0.42, "ROADSHIELD AI", size=18, color=TEAL, bold=True)
    txt(s, ML, 1.40, 7.9, 1.85, "Designing Roads That\nForgive Human Mistakes", size=42, color=NAVY, bold=True, font=SERIF, line_spacing=1.06)
    rule(s, ML, 3.28, 2.55, color=TEAL, pt=2.5)
    txt(s, ML, 3.52, 7.75, 0.94,
        "Severity-aware, human-centred infrastructure optimization for Indian mixed-traffic highways — balancing consequence reduction, everyday mobility, and engineering feasibility.",
        size=14.4, color=BODY, line_spacing=1.28)

    pillars = [
        ("Severity First", "Prioritize high-consequence encounters involving motorcycles & heavy freight — not raw crash counts.", CRIMSON),
        ("Human-Centred", "Passive safety through road design; tracks travel time & queues without driver warning apps.", TEAL),
        ("Verified Design", "Re-simulates every recommended candidate on fresh SUMO seeds before ranking.", INDIGO),
    ]
    pw, gap = 2.45, 0.24
    for i, (head, desc, acc) in enumerate(pillars):
        px = ML + i * (pw + gap)
        card(s, px, 4.78, pw, 2.26, accent=acc, accent_side="top", fill=CARD)
        txt(s, px + 0.20, 5.00, pw - 0.40, 0.36, head, size=15.5, color=NAVY, bold=True, font=SERIF)
        rule(s, px + 0.20, 5.42, 0.70, color=acc, pt=1.2)
        txt(s, px + 0.20, 5.58, pw - 0.40, 1.24, desc, size=11.5, color=BODY, line_spacing=1.24)

    # =========================================================================
    # SLIDE 2 — PROBLEM & EVIDENCE (clean caption instead of ugly bottom box)
    # =========================================================================
    s = slide_chrome(ppt, "Indian mixed traffic demands consequence-aware planning",
                     "Real crash records and trajectory data show distinct vehicle speeds and lateral behaviour — source gaps remain logged transparently.")

    kpis = [
        ("3,253", "Indian Highway Crashes", "2 corridors · Zenodo 7773156", CRIMSON),
        ("108,452", "Chennai Trajectory Points", "2 × 15 min · Zenodo 18341896", TEAL),
        ("82,352", "Following Pairs Extracted", "IDM trial tested & audited", NAVY),
        ("100,927", "UK STATS19 2024 Records", "Separate UK-only benchmark", INDIGO),
    ]
    kw = (CW - 3 * 0.22) / 4
    for i, (num_v, lab, sub, acc) in enumerate(kpis):
        kx = ML + i * (kw + 0.22)
        card(s, kx, 1.38, kw, 1.34, accent=acc, accent_side="top")
        txt(s, kx + 0.20, 1.50, kw - 0.36, 0.50, num_v, size=29, color=acc, bold=True, font=SERIF)
        txt(s, kx + 0.20, 2.04, kw - 0.36, 0.28, lab, size=12.4, color=NAVY, bold=True)
        txt(s, kx + 0.20, 2.34, kw - 0.36, 0.24, sub, size=9.9, color=MUTED)

    card(s, ML, 2.92, 7.28, 3.74, accent=TEAL, accent_side="top")
    txt(s, ML + 0.20, 3.07, 6.8, 0.30, "Observed Indian Mixed-Traffic Kinematics (Chennai Data)", size=13.4, color=NAVY, bold=True, font=SERIF)
    s.shapes.add_picture(str(c_chennai), Inches(ML + 0.14), Inches(3.42), width=Inches(7.00))

    rx, rw = ML + 7.50, CW - 7.50
    card(s, rx, 2.92, rw, 3.74, accent=INDIGO, accent_side="top")
    txt(s, rx + 0.18, 3.07, rw - 0.36, 0.30, "Data Source Audit & Access Status", size=13.4, color=NAVY, bold=True, font=SERIF)
    ds_rows = [
        ["Indian highway CSV", "CC BY 4.0", "Downloaded ✓"],
        ["Chennai recon. (2×XLSX)", "CC BY 4.0", "Downloaded ✓"],
        ["UK STATS19 (2024)", "OGL v3.0", "Downloaded ✓"],
        ["OSM local extract", "ODbL 1.0", "182 local*"],
        ["MoRTH 2024 (OpenCity)", "Public Dom.", "HTTP 403"],
        ["Kerala freight checkpost", "CC BY 4.0", "HTTP 403"],
        ["Technion orig. Chennai", "Academic", "Timeout"],
        ["SPT Chennai", "Academic", "App. req."],
    ]
    styled_table(s, rx + 0.14, 3.46, rw - 0.28, 2.66,
                 ["Source", "Licence", "Status"], ds_rows, [2.25, 1.08, 1.22],
                 font_size=9.5,
                 row_colors={0: MINT, 1: MINT, 2: MINT, 3: AMBER_TINT,
                             4: CRIMSON_TINT, 5: CRIMSON_TINT, 6: MIST, 7: MIST},
                 col_text_colors={(0, 2): TEAL, (1, 2): TEAL, (2, 2): TEAL, (4, 2): CRIMSON, (5, 2): CRIMSON})
    txt(s, rx + 0.18, 6.20, rw - 0.36, 0.38, "*No national highway in query box; NOT used in SUMO. Blocked sources never fabricated.", size=9.0, color=MUTED, italic=True)

    # Clean, unboxed editorial takeaway line (replaces clunky bordered callout box)
    rule(s, ML, 6.82, CW, color=RULE, pt=0.8)
    txt(s, ML, 6.91, CW, 0.40,
        "Note:  Crash records reflect injury outcomes given a collision (no non-crash exposure denominator).  Motorcycles show the highest lateral speed (p85 = 0.35 m/s vs. 0.19 m/s for trucks).",
        size=10.6, color=MUTED, italic=True)

    # =========================================================================
    # SLIDE 3 — POTHOLE PARADOX (Design Rule bottom box REMOVED; bigger charts)
    # =========================================================================
    s = slide_chrome(ppt, "The pothole paradox appears directly in our simulation",
                     "Resurfacing cuts journey time sharply — yet raises the severity-weighted conflict burden in both day and night scenarios.")

    delta_cards = [
        ("DAY PASSENGER TRAVEL TIME", f"{day_dmg.mean_passenger_time_s:.1f} → {day_res.mean_passenger_time_s:.1f} s",
         f"−{day_dmg.mean_passenger_time_s - day_res.mean_passenger_time_s:.1f} s  (13.3% faster after resurfacing)", TEAL, MINT),
        ("DAY CONFLICT BURDEN / 1,000 VEH-S", f"{day_dmg.mean_weighted_burden_rate:.2f} → {day_res.mean_weighted_burden_rate:.2f}",
         f"+{(day_res.mean_weighted_burden_rate - day_dmg.mean_weighted_burden_rate)/day_dmg.mean_weighted_burden_rate*100:.0f}% higher exposure-normalized burden", CRIMSON, CRIMSON_TINT),
        ("NIGHT FREIGHT BURDEN / 1,000 VEH-S", f"{ngt_dmg.mean_weighted_burden_rate:.2f} → {row('night_freight','resurfaced').mean_weighted_burden_rate:.2f}",
         "Day: 10% trucks  ·  Night: 35% trucks (100% completed)", TERRA, CORAL_TINT),
    ]
    dw = (CW - 0.44) / 3
    for i, (lbl, val, sub, acc, tint) in enumerate(delta_cards):
        dx = ML + i * (dw + 0.22)
        card(s, dx, 1.40, dw, 1.42, accent=acc, accent_side="top", fill=tint)
        txt(s, dx + 0.22, 1.56, dw - 0.44, 0.24, lbl, size=9.5, color=MUTED, bold=True)
        txt(s, dx + 0.22, 1.84, dw - 0.44, 0.54, val, size=29, color=NAVY, bold=True, font=SERIF)
        txt(s, dx + 0.22, 2.42, dw - 0.44, 0.28, sub, size=10.6, color=acc, bold=True)

    # Larger chart + taller policy panel occupying reclaimed bottom space
    card(s, ML, 3.04, 7.68, 4.10, accent=NAVY, accent_side="top")
    txt(s, ML + 0.22, 3.19, 7.2, 0.32, "Damaged vs. Resurfaced vs. Widened — Same Demand & Seeds (11, 29)", size=13.2, color=NAVY, bold=True, font=SERIF)
    s.shapes.add_picture(str(c_paradox), Inches(ML + 0.14), Inches(3.56), width=Inches(7.40))

    rx, rw = ML + 7.92, CW - 7.92
    card(s, rx, 3.04, rw, 4.10, accent=TEAL, accent_side="top")
    txt(s, rx + 0.24, 3.20, rw - 0.48, 0.36, "Why This Matters for Policy", size=15.0, color=NAVY, bold=True, font=SERIF)
    rule(s, rx + 0.24, 3.59, 1.2, color=TEAL, pt=1.2)
    rich_bullets(s, rx + 0.24, 3.74, rw - 0.48, 3.20, [
        ("Rough roads are NOT safe:", "They slow traffic artificially while causing motorcycle instability, swerving, damage, and delays."),
        ("Resurfacing changes energy:", "Speed rises 8.0 → 16.7 m/s on the 600 m segment — creating higher-energy conflict risk if unchanged."),
        ("Design beats neglect:", "Resurfacing + widening (+3.2 m*) lowered both day burden (0.297) and travel time (201.7 s)."),
        ("No fabricated claim:", "Standard-lane SUMO runs with incomplete crossing SSM coverage; field validation is mandatory."),
    ], size=11.6, space_after=9.0, line_spacing=1.20, bullet_color=TERRA)

    # =========================================================================
    # SLIDE 4 — WHAT EXISTING APPROACHES MISS (2×2 + clean VS comparison cards)
    # =========================================================================
    s = slide_chrome(ppt, "What conventional accident-mapping approaches miss",
                     "Infrastructure decisions shape behaviour, freight flows, and local access — evaluating safety in isolation transfers risk elsewhere.")

    quads = [
        ("People & Behaviour", "Forgiving, Passive Safety", CRIMSON, [
            ("Two-wheeler vulnerability:", "Same speed carries vastly different consequence for a motorcycle vs. a loaded lorry."),
            ("Foreseeable errors:", "Impatience, misjudged gaps, fatigue, and familiarity — not just reckless speeding."),
            ("No extra driver burden:", "No new app, continuous alerts, or numerical risk prompts while driving."),
        ]),
        ("Freight & Passenger Flow", "Dynamic, Time-Varying Demand", TERRA, [
            ("Nighttime freight shifts:", "Modelled truck share rises 10% (day) → 35% (night) with distinct acceleration."),
            ("Observable convenience:", "Tracks queue vehicle-seconds, passenger & freight times, braking & completion."),
            ("No fictional stress scores:", "Psychological stress & familiarity remain flagged for future field studies."),
        ]),
        ("Place & Network Context", "Constraints & Risk Transfer", TEAL, [
            ("Village & access friction:", "Ribbon development, settlements, bus stops, schools, and local branches."),
            ("Right-of-way realism:", "Assumed 3.2 m extra width and relative cost tier constrain candidates."),
            ("Upgrade consequences:", "Evaluates resurfacing, widening, and signalization before recommending work."),
        ]),
        ("Evidence & Provenance", "Scientific Honesty", INDIGO, [
            ("Strict separation:", "Observed crashes, trajectories, assumptions, and SUMO outputs never mix."),
            ("Exposure normalization:", "Reports burden per 1,000 veh-s — never safer via gridlock or dropped trips."),
            ("Reproducible audits:", "Failed IDM fit and SSM geometry warnings are published openly."),
        ]),
    ]
    qw, qh = (CW - 0.28) / 2, 2.08
    for idx, (kicker, head, acc, bullets) in enumerate(quads):
        col, rw_i = idx % 2, idx // 2
        qx = ML + col * (qw + 0.28)
        qy = 1.38 + rw_i * (qh + 0.18)
        card(s, qx, qy, qw, qh, accent=acc, accent_side="top")
        txt(s, qx + 0.22, qy + 0.14, qw - 0.44, 0.22, kicker.upper(), size=9.4, color=acc, bold=True)
        txt(s, qx + 0.22, qy + 0.36, qw - 0.44, 0.34, head, size=16.2, color=NAVY, bold=True, font=SERIF)
        rule(s, qx + 0.22, qy + 0.72, 0.90, color=acc, pt=1.1)
        rich_bullets(s, qx + 0.22, qy + 0.80, qw - 0.44, 1.20, bullets, size=9.9, space_after=3.5, line_spacing=1.12, bullet_color=acc)

    # Clean VS side-by-side comparison cards (replaces cramped 2-row table)
    cy_vs, ch_vs = 5.90, 1.24
    cw_vs = (CW - 0.64) / 2
    card(s, ML, cy_vs, cw_vs, ch_vs, accent=MUTED, accent_side="left", fill=MIST)
    txt(s, ML + 0.24, cy_vs + 0.16, cw_vs - 0.40, 0.28, "CONVENTIONAL BLACKSPOT MAPPING", size=10.2, color=MUTED, bold=True)
    txt(s, ML + 0.24, cy_vs + 0.46, cw_vs - 0.40, 0.64,
        "Reactive crash counts  ·  ignores vehicle mass & vulnerability  ·  often overlooks freight & passenger delay  ·  no simulation re-verification",
        size=11.4, color=BODY, line_spacing=1.22)

    txt(s, ML + cw_vs + 0.04, cy_vs + 0.44, 0.56, 0.36, "VS", size=12, color=NAVY, bold=True, font=SERIF, align=PP_ALIGN.CENTER)

    vx = ML + cw_vs + 0.64
    card(s, vx, cy_vs, cw_vs, ch_vs, accent=TEAL, accent_side="left", fill=MINT)
    txt(s, vx + 0.24, cy_vs + 0.16, cw_vs - 0.40, 0.28, "ROADSHIELD AI APPROACH", size=10.2, color=TEAL, bold=True)
    txt(s, vx + 0.24, cy_vs + 0.46, cw_vs - 0.40, 0.64,
        "Proactive severity-weighted conflicts  ·  6 mixed vehicle classes  ·  passenger, freight & queue proxies  ·  fresh-seed SUMO verification",
        size=11.4, color=NAVY, bold=True, line_spacing=1.22)

    # =========================================================================
    # SLIDE 5 — 3 KM DIGITAL TWIN (TRUE Engineering Blueprint + Clean Spec Table)
    # =========================================================================
    s = slide_chrome(ppt, "A 3 km left-hand digital twin with five real network designs",
                     "Every intervention modifies actual SUMO geometry, speed limits, lanes, or junction control — synthetic local coordinates.")

    card(s, ML, 1.38, CW, 3.04, accent=NAVY, accent_side="top")
    s.shapes.add_picture(str(c_blueprint), Inches(ML + 0.12), Inches(1.48), width=Inches(CW - 0.24))

    # Clean, authoritative engineering specification table (replaces 5 boxy "AI-like" cards)
    spec_rows = [
        ["Existing damaged (baseline)", "8.0 m/s", "16.7 m/s", "1 lane", "Priority", "0.0 m", "Existing"],
        ["Resurfaced only", "16.7 m/s", "16.7 m/s", "1 lane", "Priority", "0.0 m", "Medium*"],
        ["Widened approach  (candidate)", "16.7 m/s", "16.7 m/s", "2 lanes", "Priority", "+3.2 m*", "High*"],
        ["Targeted speed + signal", "16.7 m/s", "10.0 m/s", "1 lane", "Traffic light", "0.0 m", "Medium*"],
        ["Combined (widen + signal)", "16.7 m/s", "10.0 m/s", "2 lanes", "Traffic light", "+3.2 m*", "High*"],
    ]
    styled_table(
        s, ML, 4.62, CW, 2.22,
        ["Infrastructure Design", "600 m Surface", "Approach Speed", "Lanes (MA/AJ)", "Junction J", "Extra Width*", "Cost Tier*"],
        spec_rows, [3.15, 1.50, 1.65, 1.60, 1.55, 1.48, 1.40],
        font_size=10.8,
        row_colors={0: CRIMSON_TINT, 1: CARD, 2: MINT, 3: CARD, 4: BLUE_TINT},
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        col_text_colors={(2, 0): TEAL, (2, 3): TEAL, (0, 1): CRIMSON},
    )
    txt(s, ML, 6.94, CW, 0.32,
        "*Extra width (3.2 m) and relative cost tiers are declared assumptions, not surveyed right-of-way or contractor quotes.   Demand: Day 70 trips (10% trucks)  ·  Night 60 trips (35% trucks)  ·  Vehicles: Moto, Car, Auto, LCV, Bus, Truck.",
        size=9.5, color=MUTED, italic=True)

    # =========================================================================
    # SLIDE 6 — ARCHITECTURE (TRUE Engineering Flowchart + Formula + 3 Tracks)
    # =========================================================================
    s = slide_chrome(ppt, "End-to-end pipeline with strict data & label separation",
                     "Real-world datasets remain isolated from simulation runs; every recommended candidate must pass fresh-seed verification.")

    card(s, ML, 1.38, CW, 3.38, accent=NAVY, accent_side="top")
    s.shapes.add_picture(str(c_flow), Inches(ML + 0.14), Inches(1.48), width=Inches(CW - 0.28))

    # Bottom row: Formula panel (left) + Data separation summary (right)
    card(s, ML, 4.96, 6.30, 2.22, accent=CRIMSON, accent_side="left")
    txt(s, ML + 0.24, 5.14, 5.82, 0.24, "SEVERITY-WEIGHTED CONFLICT PROXY  (NOT FATALITY PROBABILITY)", size=9.2, color=CRIMSON, bold=True)
    txt(s, ML + 0.24, 5.44, 5.82, 0.44, "J = ∑ Urgency × Consequence  (per 1k veh-s)", size=16.5, color=NAVY, bold=True, font=SERIF)
    rule(s, ML + 0.24, 5.94, 5.80, color=BORDER, pt=0.7)
    rich_bullets(s, ML + 0.24, 6.04, 5.82, 1.02, [
        ("Urgency:", "max( (3−TTC)/3, (2−PET)/2, min(DRAC/6, 1) )."),
        ("Consequence:", "max(class_ego, class_foe) × clip((speed/10)², 0.5, 2.5)."),
        ("Class factors:", "Moto 1.7 · Truck 1.4 · Bus 1.3 · Auto 1.25 · LCV 1.1 · Car 1.0."),
    ], size=10.3, space_after=4.0, bullet_color=CRIMSON)

    rx, rw = ML + 6.54, CW - 6.54
    card(s, rx, 4.96, rw, 2.22, accent=TEAL, accent_side="left", fill=MINT)
    txt(s, rx + 0.24, 5.14, rw - 0.44, 0.26, "STRICT THREE-TRACK DATA GOVERNANCE", size=9.4, color=TEAL, bold=True)
    rule(s, rx + 0.24, 5.44, rw - 0.44, color=RULE, pt=0.7)
    rich_bullets(s, rx + 0.24, 5.56, rw - 0.44, 1.48, [
        ("Observed data:", "3,253 Indian crashes · 108,452 Chennai pts · 100,927 UK rows (never mixed with simulation)."),
        ("Declared assumptions:", "3 km corridor geometry, 10%/35% truck shares, cost tiers & +3.2 m width."),
        ("Executed outputs:", "20 main SUMO runs + 12 fresh-seed checks · 680 SSM events · 0 teleports."),
    ], size=10.8, space_after=7.0, line_spacing=1.20, bullet_color=TEAL)

    # =========================================================================
    # SLIDE 7 — WORKING PROOF OF CONCEPT (Unified KPI Band + BIG Capability Table)
    # =========================================================================
    s = slide_chrome(ppt, "Two working local dashboards, backed by live API & results",
                     "Screenshots captured directly from running FastAPI and Streamlit servers using headless Chromium — zero mockups.")

    web_shot = OUT / "screenshots/fastapi_top.png"
    st_shot = OUT / "screenshots/streamlit_overview.png"

    card(s, ML, 1.38, 5.95, 3.86, accent=NAVY, accent_side="top")
    txt(s, ML + 0.16, 1.49, 5.63, 0.24, "FASTAPI WEB DASHBOARD  ·  http://127.0.0.1:8765", size=9.4, color=INDIGO, bold=True)
    if web_shot.exists():
        pic = s.shapes.add_picture(str(web_shot), Inches(ML + 0.48), Inches(1.79), height=Inches(3.08))
        rect(s, ML + 0.48, 1.79, pic.width / 914400.0, pic.height / 914400.0, fill=None, border=BORDER, border_pt=0.75)
    txt(s, ML + 0.16, 4.94, 5.63, 0.24, "Live scenario runner, provenance cards, corridor table & TreeSHAP /api/explain.", size=9.2, color=MUTED, italic=True, align=PP_ALIGN.CENTER)

    sx_r = ML + 6.18
    card(s, sx_r, 1.38, 6.15, 3.86, accent=TEAL, accent_side="top")
    txt(s, sx_r + 0.16, 1.49, 5.83, 0.24, "STREAMLIT 8-PAGE APPLICATION  ·  OVERVIEW PAGE", size=9.4, color=TEAL, bold=True)
    if st_shot.exists():
        pic2 = s.shapes.add_picture(str(st_shot), Inches(sx_r + 0.72), Inches(1.79), height=Inches(3.08))
        rect(s, sx_r + 0.72, 1.79, pic2.width / 914400.0, pic2.height / 914400.0, fill=None, border=BORDER, border_pt=0.75)
    txt(s, sx_r + 0.16, 4.94, 5.83, 0.24, "Overview · Digital Twin · Scenario Builder · Safety · Human Factors · Freight · Optimizer · Data.", size=9.2, color=MUTED, italic=True, align=PP_ALIGN.CENTER)

    # Single unified horizontal metrics band (replaces 4 cramped narrow boxes!)
    by, bh = 5.44, 1.76
    bw_band = 6.26
    card(s, ML, by, bw_band, bh, accent=TEAL, accent_side="top", fill=MIST)
    stats = [
        ("12/12", "Pytest Checks", "Incl. live SUMO", TEAL),
        ("16/16", "API Routes 200", "USB + portable", INDIGO),
        ("680", "SSM Events", "554 fol. · 46 cr.", TERRA),
        ("0", "Teleports", "100% completed", CRIMSON),
    ]
    seg = bw_band / 4
    for i, (val, lbl, sub, col) in enumerate(stats):
        sx_i = ML + i * seg
        if i > 0:
            vrule(s, sx_i, by + 0.24, bh - 0.48, color=RULE, pt=0.9)
        txt(s, sx_i + 0.08, by + 0.26, seg - 0.16, 0.52, val, size=27, color=col, bold=True, font=SERIF, align=PP_ALIGN.CENTER)
        txt(s, sx_i + 0.08, by + 0.86, seg - 0.16, 0.28, lbl, size=11.0, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        txt(s, sx_i + 0.08, by + 1.18, seg - 0.16, 0.28, sub, size=9.6, color=MUTED, align=PP_ALIGN.CENTER)

    # Larger, crisper Capability / Stage table (12 pt font!)
    tx = ML + bw_band + 0.24
    tw = CW - bw_band - 0.24
    impl_rows = [
        ["3 km corridor + 5 real designs", "● Implemented"],
        ["SSM extraction & deduplication", "● Implemented"],
        ["TreeSHAP + portable sample mode", "● Implemented"],
        ["Animated playback / React UI", "○ Planned"],
        ["Pedestrians / real OSM highway", "○ Planned"],
    ]
    styled_table(
        s, tx, by, tw, bh, ["Capability", "Status"], impl_rows, [3.98, 1.85],
        font_size=12.0,
        row_colors={0: MINT, 1: MINT, 2: MINT, 3: CARD, 4: MIST},
        col_text_colors={(0, 1): TEAL, (1, 1): TEAL, (2, 1): TEAL, (3, 1): MUTED, (4, 1): MUTED},
    )

    # =========================================================================
    # SLIDE 8 — ACTUAL EXPERIMENTAL RESULTS (ALL 10 RUN GROUPS)
    # =========================================================================
    s = slide_chrome(ppt, "Measured conflict burden & mobility across all 20 corridor runs",
                     "5 network designs × 2 demand scenarios × 2 comparable random seeds (11, 29). Zero teleports and 100% completion in every run.")

    card(s, ML, 1.38, CW, 2.94, accent=NAVY, accent_side="top")
    s.shapes.add_picture(str(c_results), Inches(ML + 0.28), Inches(1.46), width=Inches(11.77))

    disp_names = {
        "existing_damage": "Existing damaged", "resurfaced": "Resurfaced only",
        "widened": "Widened (+3.2 m*)", "targeted_speed_signal": "Targeted speed+sig",
        "combined": "Combined (widen+sig)",
    }
    ordered = comp.copy()
    ordered["ord"] = ordered["intervention"].map({
        "widened": 0, "existing_damage": 1, "combined": 2, "resurfaced": 3, "targeted_speed_signal": 4
    })
    ordered = ordered.sort_values(["scenario", "ord"]).reset_index(drop=True)
    trows, rc = [], {}
    for ri, r in ordered.iterrows():
        trows.append([
            "Day" if r.scenario == "day" else "Night", disp_names[r.intervention],
            f"{r.mean_simulated_collisions:.1f}", f"{r.mean_higher_conflicts:.1f}",
            f"{r.mean_weighted_burden_rate:.3f}", f"{r.mean_passenger_time_s:.1f} s",
            f"{r.mean_freight_time_s:.1f} s", f"{r.mean_completion*100:.0f}%",
            f"{r.cost_tier_assumption} ({r.extra_width_m_assumption:.1f} m)",
        ])
        rc[ri] = MINT if r.intervention == "widened" else (CRIMSON_TINT if r.intervention == "targeted_speed_signal" else (CARD if ri % 2 == 0 else MIST))

    styled_table(
        s, ML, 4.48, CW, 2.28,
        ["Scenario", "Design", "Sim. Coll.", "High Confl.", "Burden / 1k veh-s", "Pass. Time", "Freight Time", "Comp.", "Cost Tier (Width*)"],
        trows, [0.92, 2.30, 1.05, 1.08, 1.55, 1.15, 1.18, 0.82, 2.28],
        font_size=9.2, row_colors=rc,
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
                    PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
    )
    rule(s, ML, 6.86, CW, color=RULE, pt=0.8)
    txt(s, ML, 6.94, CW, 0.34,
        "Caveat:  SUMO warned of bad internal lane geometry at junction J (crossing coverage incomplete).  Targeted signal scored worse on burden (1.12 day / 1.36 night) — reported openly.",
        size=10.0, color=MUTED, italic=True)

    # =========================================================================
    # SLIDE 9 — MODEL VALIDATION, ACCURACY & EXPLAINABILITY
    # =========================================================================
    s = slide_chrome(ppt, "Strict non-random holdouts across every model track",
                     "No leaky random splits. Failed calibration is disclosed honestly, and surrogate models never replace direct SUMO verification.")

    ic = models["indian_crash"]["models"]
    card(s, ML, 1.38, 7.52, 2.52, accent=CRIMSON, accent_side="top")
    txt(s, ML + 0.18, 1.51, 7.15, 0.26, "INDIAN HIGHWAY CRASH SEVERITY  ·  CORRIDOR HOLDOUT  (1,398 train → 1,855 test)", size=9.4, color=CRIMSON, bold=True)
    ic_rows = []
    for k, label in [("logistic_regression", "Logistic Regression"), ("random_forest", "Random Forest"),
                     ("xgboost", "XGBoost Classifier"), ("prevalence_baseline", "Prevalence Baseline")]:
        d = ic[k]
        tn, fp = d["confusion_matrix_0_1"][0]
        fn, tp = d["confusion_matrix_0_1"][1]
        acc = (tn + tp) / (tn + fp + fn + tp)
        ic_rows.append([label, f"{acc*100:.1f}%", f"{d['severe_recall']:.3f}", f"{d['severe_precision']:.3f}",
                        f"{d['severe_f1']:.3f}", f"{d['pr_auc']:.3f}", f"{d['brier']:.3f}"])
    styled_table(s, ML + 0.14, 1.84, 7.24, 1.56,
                 ["Model", "Accuracy", "Recall", "Precision", "F1", "PR-AUC", "Brier"],
                 ic_rows, [2.14, 0.90, 0.84, 0.90, 0.76, 0.88, 0.82],
                 font_size=9.5, row_colors={0: AMBER_TINT, 1: CARD, 2: MIST, 3: CRIMSON_TINT},
                 align_cols=[PP_ALIGN.LEFT] + [PP_ALIGN.RIGHT]*6)
    txt(s, ML + 0.18, 3.48, 7.15, 0.34, "Test severe prevalence = 50.6%. Cross-corridor discrimination is weak (PR-AUC 0.536 vs. 0.506) — not deployed.", size=9.1, color=MUTED, italic=True)

    cs = models["corridor_surrogates"]["targets"]
    card(s, ML, 4.06, 7.52, 3.12, accent=TEAL, accent_side="top")
    txt(s, ML + 0.18, 4.18, 7.15, 0.26, "3 KM CORRIDOR SUMO SURROGATES  ·  GROUPED HOLDOUT  (16 train / 4 test)", size=9.4, color=TEAL, bold=True)
    def _fm(v): return f"{v:.4f}" if v < 1 else (f"{v:.3f}" if v < 5 else f"{v:.2f}")
    cs_rows = [[lbl, _fm(cs[k]['mean_baseline_mae']), _fm(cs[k]['gaussian_process_mae']),
                _fm(cs[k]['random_forest_mae']), _fm(cs[k]['xgboost_mae'])] for k, lbl in [
        ("weighted_burden_per_1000_vehicle_seconds", "Burden / 1k veh-s"),
        ("higher_conflicts_per_1000_vehicle_seconds", "High conflicts / 1k veh-s"),
        ("passenger_travel_time_s", "Passenger time (s)"),
        ("freight_travel_time_s", "Freight time (s)"),
        ("queue_vehicle_seconds", "Queue (veh-s)"),
        ("hard_braking_events", "Hard braking events"),
        ("completion_fraction", "Completion fraction"),
    ]]
    styled_table(s, ML + 0.14, 4.50, 7.24, 2.24,
                 ["Target (MAE — lower better)", "Mean Base", "GP (Matérn)", "Random Forest", "XGBoost"],
                 cs_rows, [2.64, 1.15, 1.15, 1.15, 1.15],
                 font_size=9.4, align_cols=[PP_ALIGN.LEFT] + [PP_ALIGN.RIGHT]*4)
    txt(s, ML + 0.18, 6.80, 7.15, 0.30, "Exploratory only (10 distinct design-demand groups). Final candidates ALWAYS re-run in SUMO.", size=9.1, color=MUTED, italic=True)

    rx, rw = ML + 7.74, CW - 7.74
    card(s, rx, 1.38, rw, 3.04, accent=INDIGO, accent_side="top")
    s.shapes.add_picture(str(c_shap), Inches(rx + 0.08), Inches(1.48), width=Inches(rw - 0.16))
    txt(s, rx + 0.18, 4.08, rw - 0.36, 0.26, "Associations in XGBoost surrogate — NOT causal proof.", size=9.0, color=MUTED, italic=True)

    card(s, rx, 4.60, rw, 1.22, accent=INDIGO, accent_side="left", fill=BLUE_TINT)
    txt(s, rx + 0.20, 4.72, rw - 0.34, 0.24, "UK STATS19  ·  TEMPORAL HOLDOUT", size=9.4, color=INDIGO, bold=True)
    txt(s, rx + 0.20, 4.98, rw - 0.34, 0.74,
        "Jan–Sep → Oct–Dec 2024 (26,049 test)\nPR-AUC 0.323 vs. 0.240 prev. · Recall 0.619\nUK-only benchmark — never transferred to India.",
        size=10.1, color=BODY, line_spacing=1.24)

    card(s, rx, 5.96, rw, 1.22, accent=TERRA, accent_side="left", fill=CORAL_TINT)
    txt(s, rx + 0.20, 6.08, rw - 0.34, 0.24, "CHENNAI IDM  ·  PERIOD HOLDOUT  (FAILED)", size=9.4, color=TERRA, bold=True)
    txt(s, rx + 0.20, 6.34, rw - 0.34, 0.74,
        "Period 1 → Period 2 (40,617 test pairs)\nRMSE 1.095 vs. 0.965 m/s² constant baseline\nDisclosed & excluded from SUMO calibration.",
        size=10.1, color=NAVY, line_spacing=1.24)

    # =========================================================================
    # SLIDE 10 — FEASIBILITY, PILOT ROADMAP, LIMITATIONS & TEAM
    # =========================================================================
    s = slide_chrome(ppt, "Fresh-seed verification, pilot readiness & honest boundaries",
                     "Widening passed independent seeds in simulation — field survey, engineering review, and validation come next.")

    ver = [
        ("DAY FRESH-SEED BURDEN", f"{rec_day['fresh_seed_baseline']['mean_weighted_burden_rate']:.2f} → {rec_day['fresh_seed_candidate']['mean_weighted_burden_rate']:.2f}",
         f"Pass. {rec_day['fresh_seed_baseline']['mean_passenger_time_s']:.1f} → {rec_day['fresh_seed_candidate']['mean_passenger_time_s']:.1f} s  ·  Seeds 47, 59", TEAL, MINT),
        ("NIGHT FRESH-SEED BURDEN", f"{rec_ngt['fresh_seed_baseline']['mean_weighted_burden_rate']:.2f} → {rec_ngt['fresh_seed_candidate']['mean_weighted_burden_rate']:.2f}",
         f"Freight {rec_ngt['fresh_seed_baseline']['mean_freight_time_s']:.1f} → {rec_ngt['fresh_seed_candidate']['mean_freight_time_s']:.1f} s  ·  Seeds 47, 59", TEAL, MINT),
        ("ASSUMED CONSTRAINTS", "+3.2 m width",
         "High relative cost tier · Surveyed RoW required", INDIGO, BLUE_TINT),
    ]
    vw = (CW - 0.44) / 3
    for i, (lbl, val, sub, acc, tint) in enumerate(ver):
        vx = ML + i * (vw + 0.22)
        card(s, vx, 1.38, vw, 1.28, accent=acc, accent_side="top", fill=tint)
        txt(s, vx + 0.20, 1.52, vw - 0.40, 0.22, lbl, size=9.2, color=MUTED, bold=True)
        txt(s, vx + 0.20, 1.78, vw - 0.40, 0.48, val, size=26.5, color=NAVY, bold=True, font=SERIF)
        txt(s, vx + 0.20, 2.28, vw - 0.40, 0.26, sub, size=10.1, color=acc, bold=True)

    lw = 6.20
    card(s, ML, 2.84, lw, 3.12, accent=NAVY, accent_side="top")
    txt(s, ML + 0.20, 2.98, lw - 0.40, 0.34, "Three-Phase Pilot Roadmap  (NHAI · PWD · District)", size=13.8, color=NAVY, bold=True, font=SERIF)
    phases = [
        ("PHASE 1", "Measure Locally", "Classified hourly counts, night freight OD, surveyed OSM geometry, right-of-way, and pedestrian desire lines.", TEAL),
        ("PHASE 2", "Validate & Calibrate", "Resolve SSM junction geometry warnings; calibrate weak lane-discipline behaviour against field conflicts.", INDIGO),
        ("PHASE 3", "Engineer & Scale", "BoQ cost review, emergency/trauma access & drainage; extend via Bayesian Opt. / NSGA-II / TGNN.", CRIMSON),
    ]
    py = 3.40
    for ptag, phead, pdesc, acc in phases:
        rect(s, ML + 0.20, py, 1.00, 0.66, fill=acc, border=None)
        txt(s, ML + 0.22, py + 0.20, 0.96, 0.26, ptag, size=9.4, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        txt(s, ML + 1.36, py, lw - 1.58, 0.28, phead, size=12.6, color=NAVY, bold=True, font=SERIF)
        txt(s, ML + 1.36, py + 0.28, lw - 1.58, 0.46, pdesc, size=10.3, color=BODY, line_spacing=1.18)
        if ptag != "PHASE 3":
            rule(s, ML + 0.20, py + 0.75, lw - 0.40, color=BORDER, pt=0.7)
        py += 0.84

    rx, rw = ML + lw + 0.24, CW - lw - 0.24
    card(s, rx, 2.84, rw, 3.12, accent=CRIMSON, accent_side="top")
    txt(s, rx + 0.22, 2.98, rw - 0.44, 0.34, "Key Limitations & Non-Claims", size=13.8, color=NAVY, bold=True, font=SERIF)
    rule(s, rx + 0.22, 3.34, 1.05, color=CRIMSON, pt=1.1)
    rich_bullets(s, rx + 0.22, 3.46, rw - 0.44, 2.40, [
        ("Not construction-ready:", "Simulation-feasible only; no surveyed land or engineering quotation."),
        ("SSM crossing gaps:", "Junction J warnings leave crossing conflict coverage incomplete."),
        ("Missing field modes:", "No pedestrians, cyclists, close-passing, or trauma-access model yet."),
        ("Synthetic corridor:", "Day/night truck shares (10% / 35%) await local counts."),
        ("No fatality probability:", "Surrogate burden never converts directly to deaths or injuries."),
    ], size=10.4, space_after=5.8, bullet_color=CRIMSON)

    card(s, ML, 6.14, CW, 1.06, accent=TEAL, accent_side="left", fill=MIST)
    txt(s, ML + 0.22, 6.26, 6.1, 0.24, "TEAM & CONTRIBUTIONS  (Replace Placeholders Before Upload)", size=9.2, color=TEAL, bold=True)
    txt(s, ML + 0.22, 6.52, 6.15, 0.54,
        "[Team Member 1 Name] — [Role]   ·   [Team Member 2 Name] — [Role]\nPython · Eclipse SUMO 1.29 · scikit-learn · XGBoost · FastAPI · Streamlit",
        size=10.3, color=NAVY, line_spacing=1.32)
    vrule(s, ML + 6.55, 6.28, 0.76, color=RULE, pt=0.9)
    txt(s, ML + 6.76, 6.26, 5.35, 0.24, "PRIMARY SOURCES & LICENCES", size=9.2, color=TEAL, bold=True)
    txt(s, ML + 6.76, 6.52, 5.35, 0.54,
        "Zenodo 7773156 & 18341896 (CC BY 4.0) · UK STATS19 2024 (OGL v3.0)\nOSM (ODbL) · SUMO · FHWA SSAM · PIARC Safe System",
        size=9.6, color=BODY, line_spacing=1.32)

    target = OUT / "Card_04_Pitch_Deck.pptx"
    ppt.save(target)
    return target


if __name__ == "__main__":
    p = build_deck()
    print(f"Saved refined pitch deck: {p} ({p.stat().st_size:,} bytes)")
