#!/usr/bin/env python3
"""Build the English S&P 500 Multitask project presentation."""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(".")
REPORTS = ROOT / "reports"
OUTPUT = REPORTS / "S&P500_Multitask_Project_Overview_LargerFonts.pptx"
FONT_SCALE = 1.08


def fs(size: float) -> float:
    return size * FONT_SCALE

# ---------------------------------------------------------------- palette
NAVY = RGBColor(0x0B, 0x1F, 0x33)
NAVY_2 = RGBColor(0x12, 0x2D, 0x45)
INK = RGBColor(0x1F, 0x29, 0x37)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LIGHT = RGBColor(0x99, 0xF6, 0xE4)
TEAL_PALE = RGBColor(0xE6, 0xF7, 0xF4)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_PALE = RGBColor(0xFE, 0xF3, 0xC7)
RED = RGBColor(0xB9, 0x1C, 0x1C)
RED_PALE = RGBColor(0xFE, 0xE2, 0xE2)
GREEN = RGBColor(0x15, 0x80, 0x3D)
GREEN_PALE = RGBColor(0xDC, 0xFC, 0xE7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG = RGBColor(0xF7, 0xF9, 0xFC)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
SOFT = RGBColor(0xF1, 0xF5, 0xF9)
FONT = "Arial"

USED_IMAGES: set[str] = set()

# ---------------------------------------------------------------- primitives
def inches(v: float):
    return Inches(v)


def rect(slide, x, y, w, h, fill=WHITE, line=LINE, rounded=False, radius=0.04):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, inches(x), inches(y), inches(w), inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    if rounded:
        try:
            shape.adjustments[0] = radius
        except Exception:
            pass
    return shape


def text(
    slide,
    x,
    y,
    w,
    h,
    content,
    size=14,
    color=INK,
    bold=False,
    align=PP_ALIGN.LEFT,
    font=FONT,
    line=1.0,
    space=2,
    anchor=MSO_ANCHOR.TOP,
    italic=False,
):
    box = slide.shapes.add_textbox(inches(x), inches(y), inches(w), inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = content.split("\n")
    for i, line_text in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(space)
        p.space_before = Pt(0)
        run = p.add_run()
        run.text = line_text
        run.font.name = font
        run.font.size = Pt(fs(size))
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return box


def rich_text(slide, x, y, w, h, runs, size=13, color=INK, line=1.0, space=3):
    """runs: list of (bold_prefix, normal_text) or plain strings."""
    box = slide.shapes.add_textbox(inches(x), inches(y), inches(w), inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line
        p.space_after = Pt(space)
        p.space_before = Pt(0)
        if isinstance(item, tuple):
            prefix, rest = item
            r1 = p.add_run()
            r1.text = prefix
            r1.font.bold = True
            r1.font.name = FONT
            r1.font.size = Pt(fs(size))
            r1.font.color.rgb = color
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(fs(size))
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = item
            r.font.name = FONT
            r.font.size = Pt(fs(size))
            r.font.color.rgb = color
    return box


def line(slide, x, y, w, color=TEAL, thickness=1.2):
    shape = slide.shapes.add_connector(
        1, inches(x), inches(y), inches(x + w), inches(y)
    )
    shape.line.color.rgb = color
    shape.line.width = Pt(thickness)
    return shape


def pill(slide, x, y, w, h, label, fill=TEAL_PALE, color=TEAL, size=9):
    rect(slide, x, y, w, h, fill=fill, line=None, rounded=True, radius=0.5)
    text(slide, x + 0.12, y + 0.04, w - 0.24, h - 0.08, label, size=size, color=color, bold=True)


def header(slide, tag, title, subtitle=None, page=None, source=None, dark=False):
    bg = NAVY if dark else BG
    fg = WHITE if dark else NAVY
    sub = RGBColor(0xCB, 0xD5, 0xE1) if dark else SLATE
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = bg
    rect(slide, 0, 0, 13.333, 0.09, fill=TEAL, line=None)
    text(slide, 0.55, 0.28, 8.5, 0.28, tag.upper(), size=9.5, color=TEAL_LIGHT if dark else TEAL, bold=True)
    text(slide, 0.55, 0.55, 12.2, 0.65, title, size=25 if len(title) < 78 else 23, color=fg, bold=True, line=0.95)
    if subtitle:
        text(slide, 0.55, 1.17, 12.2, 0.35, subtitle, size=11.5, color=sub)
    if source:
        text(slide, 0.55, 7.16, 11.55, 0.22, f"Source: {source}", size=8, color=MUTED)


def footer(slide, page):
    line(slide, 0.55, 7.10, 12.23, color=LINE, thickness=0.6)
    text(slide, 12.35, 7.16, 0.5, 0.22, str(page), size=8, color=MUTED, align=PP_ALIGN.RIGHT)


def kpi(slide, x, y, w, h, value, label, note=None, accent=TEAL, value_size=23):
    rect(slide, x, y, w, h, fill=WHITE, line=LINE, rounded=True)
    rect(slide, x, y, 0.06, h, fill=accent, line=None)
    text(slide, x + 0.18, y + 0.13, w - 0.3, 0.45, value, size=value_size, color=NAVY, bold=True)
    text(slide, x + 0.18, y + 0.55, w - 0.3, 0.25, label.upper(), size=8.5, color=MUTED, bold=True)
    if note:
        text(slide, x + 0.18, y + 0.77, w - 0.3, 0.25, note, size=8, color=SLATE)


def picture_fit(slide, path, x, y, w, h, caption=None, border=True, pad=0.04):
    path = Path(path)
    USED_IMAGES.add(path.relative_to(ROOT).as_posix())
    with Image.open(path) as im:
        iw, ih = im.width, im.height
    cap_h = 0.22 if caption else 0.0
    avail_w = w - 2 * pad
    avail_h = h - 2 * pad - cap_h
    scale = min(avail_w / iw, avail_h / ih)
    dw, dh = iw * scale, ih * scale
    dx = x + pad + (avail_w - dw) / 2
    dy = y + pad + (avail_h - dh) / 2
    if border:
        rect(slide, x, y, w, h, fill=WHITE, line=LINE, rounded=False)
    slide.shapes.add_picture(str(path), inches(dx), inches(dy), inches(dw), inches(dh))
    if caption:
        text(slide, x + 0.08, y + h - 0.19, w - 0.16, 0.16, caption, size=7.2, color=MUTED, align=PP_ALIGN.CENTER)


def table(slide, rows, x, y, w, h, col_widths=None, font_size=8.8, header_fill=NAVY, highlight_rows=(), align_right_from=1):
    nrows, ncols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(nrows, ncols, inches(x), inches(y), inches(w), inches(h))
    tbl = shape.table
    tbl.first_row = True
    tbl.horz_banding = False
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(w * cw / total)
    row_h = h / nrows
    for r in range(nrows):
        tbl.rows[r].height = Inches(row_h)
        for c in range(ncols):
            cell = tbl.cell(r, c)
            cell.text = str(rows[r][c])
            cell.margin_left = Inches(0.035)
            cell.margin_right = Inches(0.035)
            cell.margin_top = Inches(0.01)
            cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if r == 0:
                fill = header_fill
                color = WHITE
                bold = True
            elif r in highlight_rows:
                fill = TEAL_PALE
                color = NAVY
                bold = True
            else:
                fill = WHITE if r % 2 else SOFT
                color = INK
                bold = False
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.RIGHT if c >= align_right_from else PP_ALIGN.LEFT
                p.line_spacing = 0.95
                for run in p.runs:
                    run.font.name = FONT
                    run.font.size = Pt(fs(font_size))
                    run.font.bold = bold
                    run.font.color.rgb = color
    return shape


def add_chart(slide, x, y, w, h, categories, values, title):
    data = CategoryChartData()
    data.categories = categories
    data.add_series("Share of UP signals (%)", values)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, inches(x), inches(y), inches(w), inches(h), data
    ).chart
    chart.has_title = True
    chart.chart_title.text_frame.text = title
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(fs(9))
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.chart_title.text_frame.paragraphs[0].font.color.rgb = NAVY
    chart.has_legend = False
    chart.font.name = FONT
    chart.font.size = Pt(fs(7.5))
    chart.font.color.rgb = SLATE
    plot = chart.plots[0]
    plot.gap_width = 55
    plot.has_data_labels = True
    plot.data_labels.font.size = Pt(fs(7))
    plot.data_labels.number_format = '0.0"%"'
    plot.data_labels.number_format_is_linked = False
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = TEAL
    plot.series[0].format.line.fill.background()
    chart.value_axis.minimum_scale = 0
    chart.value_axis.maximum_scale = 100
    chart.value_axis.has_major_gridlines = True
    chart.value_axis.major_gridlines.format.line.color.rgb = LINE
    chart.value_axis.tick_labels.number_format = '0"%"'
    chart.value_axis.tick_labels.number_format_is_linked = False
    chart.category_axis.tick_labels.font.size = Pt(fs(7.5))
    return chart


# ---------------------------------------------------------------- slides
def slide_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    rect(slide, 0, 0, 13.333, 7.5, fill=NAVY, line=None)
    rect(slide, 0, 0, 0.12, 7.5, fill=TEAL, line=None)
    text(slide, 0.65, 0.45, 6.0, 0.3, "S&P 500 MULTITASK ANALYTICS", size=10, color=TEAL_LIGHT, bold=True)
    text(slide, 0.65, 1.12, 6.1, 2.1, "Reading the Market\nin Five Layers", size=39, color=WHITE, bold=True, line=0.95)
    text(
        slide,
        0.65,
        3.17,
        5.7,
        1.05,
        "An end-to-end data science project spanning 30 years of S&P 500 history: cleaning, EDA, forecasting, direction classification, cost-aware backtesting, reinforcement learning, and volatility modeling.",
        size=13.5,
        color=RGBColor(0xCB, 0xD5, 0xE1),
        line=1.15,
    )
    line(slide, 0.65, 4.55, 5.1, color=TEAL, thickness=2)
    metrics = [("29.9 yrs", "market history"), ("7,546", "clean sessions"), ("5", "modules"), ("82", "report artifacts")]
    x = 0.65
    for value, label in metrics:
        text(slide, x, 4.82, 1.28, 0.35, value, size=20, color=WHITE, bold=True)
        text(slide, x, 5.18, 1.28, 0.32, label.upper(), size=7.5, color=TEAL_LIGHT, bold=True)
        x += 1.48
    text(slide, 0.65, 6.82, 5.6, 0.25, "Data Science Capstone  ·  Team Project  ·  2026", size=8.5, color=MUTED)

    card_x, card_y, card_w, card_h = 6.75, 1.05, 6.0, 4.05
    rect(slide, card_x, card_y, card_w, card_h, fill=WHITE, line=None, rounded=False)
    picture_fit(
        slide,
        REPORTS / "0_DataPreprocessing" / "01_price_volume.png",
        card_x + 0.12,
        card_y + 0.12,
        card_w - 0.24,
        card_h - 0.5,
        caption="S&P 500 close, 100-day moving average, and monthly volume",
        border=False,
        pad=0,
    )
    pill(slide, card_x + 0.25, card_y + 0.25, 1.45, 0.24, "30-YEAR VIEW", fill=NAVY, color=TEAL_LIGHT, size=7.5)
    text(slide, 0.65, 7.16, 12.0, 0.2, "Built with Python 3.13 · uv · pandas · NumPy · scikit-learn · XGBoost · PyTorch · Stable-Baselines3 · arch", size=7.8, color=MUTED)
    return slide


def slide_executive(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Executive summary",
        "One index, five lenses: fit vs economic value",
        "The deck follows the report order: data → forecasting → direction → backtesting → reinforcement learning → volatility.",
        page=2,
    )
    cards = [
        ("29.9 yrs", "Market history", "1996-11-14 → 2026-11-13"),
        ("7,546", "Clean sessions", "0.0000% missing after cleaning"),
        ("5 modules", "Plus data layer", "0–5, unified reporting"),
        ("82", "Report artifacts", "Images, tables, models, reports"),
    ]
    x = 0.55
    for value, label, note in cards:
        kpi(slide, x, 1.56, 2.96, 1.03, value, label, note, accent=TEAL)
        x += 3.08

    rect(slide, 0.55, 2.88, 7.25, 3.38, fill=WHITE, line=LINE, rounded=True)
    text(slide, 0.78, 3.05, 6.8, 0.28, "WHAT THE EVIDENCE SAYS", size=9, color=TEAL, bold=True)
    findings = [
        ("Forecasting: ", "LSTM is the best point forecaster, but only 0.6–2.2% below Naive on MAE; R² above 0.98 mostly reflects price level, not skill."),
        ("Direction: ", "The best test AUC is 0.526; the always-up baseline already reaches 53.6% accuracy. There is no strong standalone directional edge."),
        ("Backtesting: ", "The vol-target + trend rule (E) improves Sharpe to 1.03 and drawdown to −17.7%, but the excess return is concentrated in 2024."),
        ("RL & volatility: ", "Q-learning is an outlier at +425%; PPO is unstable (−6.8% latest run). EGARCH wins 1-day volatility; vol targeting cuts risk, not Sharpe."),
    ]
    rich_text(slide, 0.78, 3.40, 6.78, 2.55, findings, size=10.4, color=INK, line=1.06, space=8)

    rect(slide, 8.02, 2.88, 4.75, 3.38, fill=NAVY, line=None, rounded=True)
    text(slide, 8.25, 3.05, 4.3, 0.28, "DECK ROADMAP", size=9, color=TEAL_LIGHT, bold=True)
    roadmap = [
        ("00", "Data & EDA", "cleaning, risk, feature table"),
        ("01", "Forecasting", "5 / 20-session close paths"),
        ("02", "Direction", "next-day up / down"),
        ("03", "Backtest", "A–E rules, costs, financing"),
        ("04", "Reinforcement", "Q-learning vs PPO"),
        ("05", "Volatility", "GARCH family + vol target"),
    ]
    y = 3.42
    for num, name, note in roadmap:
        text(slide, 8.25, y, 0.38, 0.25, num, size=9, color=TEAL_LIGHT, bold=True)
        text(slide, 8.62, y - 0.01, 3.9, 0.24, name, size=9.8, color=WHITE, bold=True)
        text(slide, 8.62, y + 0.19, 3.9, 0.2, note, size=7.8, color=RGBColor(0xCB, 0xD5, 0xE1))
        y += 0.45
    footer(slide, 2)


def slide_dataset(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Dataset & features",
        "A 30-year, leak-free foundation for every model",
        "One raw price file, one cleaned table, one feature matrix — all aligned to the NYSE calendar and split chronologically.",
        page=3,
        source="reports/0_DataPreprocessing/eda_summary.md · data/processed/*.csv",
    )
    rect(slide, 0.55, 1.55, 6.15, 4.55, fill=WHITE, line=LINE, rounded=True)
    text(slide, 0.78, 1.72, 5.7, 0.28, "DATA LINEAGE", size=9, color=TEAL, bold=True)
    rows = [
        ["Layer", "Rows", "Period", "Key note"],
        ["Raw CSV", "7,547", "1996 → 2026", "Daily OHLCV"],
        ["Clean table", "7,546", "same", "0.0000% missing"],
        ["Feature table", "7,347", "after warm-up", "45 cols; 29 features"],
        ["Model splits", "5,083 / 1,132 / 1,132", "train / val / test", "chronological"],
    ]
    table(slide, rows, 0.78, 2.05, 5.7, 2.28, col_widths=[1.05, 1.3, 1.9, 1.7], font_size=8.2)
    text(slide, 0.78, 4.42, 5.7, 0.25, "SPLIT TIMELINE", size=9, color=TEAL, bold=True)
    split_y = 4.85
    widths = [3.7, 1.0, 1.0]
    colors = [TEAL, AMBER, RED]
    labels = [("Train 5,083", "1997-2017"), ("Val 1,132", "2017-2022"), ("Test 1,132", "2022-2026")]
    x = 0.78
    for width, color, (label, note) in zip(widths, colors, labels):
        rect(slide, x, split_y, width, 0.32, fill=color, line=None)
        text(slide, x + 0.07, split_y + 0.06, width - 0.14, 0.2, label, size=7.2, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        text(slide, x + 0.07, split_y + 0.38, width - 0.14, 0.2, note, size=6.6, color=MUTED, align=PP_ALIGN.CENTER)
        x += width + 0.08
    text(slide, 0.78, 5.82, 5.7, 0.25, "All rolling features use only information available at or before the signal date.", size=8, color=SLATE, italic=True)

    rect(slide, 6.92, 1.55, 5.85, 4.95, fill=WHITE, line=LINE, rounded=True)
    text(slide, 7.15, 1.72, 5.4, 0.28, "FEATURE FAMILIES", size=9, color=TEAL, bold=True)
    families = [
        ("Trend & location", "MA 5/10/20/50/200 · MA ratios · EMA 12/26 · Bollinger %B & width", TEAL_PALE, TEAL),
        ("Momentum", "RSI-14 · MACD · MACD signal · MACD histogram", AMBER_PALE, AMBER),
        ("Risk & volatility", "21/63-day annualized vol · ATR-14 · drawdown · daily VaR", RED_PALE, RED),
        ("Returns", "log return · simple return · 1–5 day lags · cumulative log return", SOFT, NAVY),
        ("Calendar & quality", "is_filled flag · segment label · NYSE session alignment", SOFT, NAVY),
    ]
    y = 2.08
    for name, detail, fill, accent in families:
        rect(slide, 7.15, y, 5.35, 0.68, fill=fill, line=None, rounded=True)
        rect(slide, 7.15, y, 0.05, 0.68, fill=accent, line=None)
        text(slide, 7.32, y + 0.07, 1.55, 0.22, name, size=8.6, color=NAVY, bold=True)
        text(slide, 8.9, y + 0.07, 3.45, 0.5, detail, size=7.3, color=SLATE)
        y += 0.76
    text(slide, 7.15, 5.95, 5.35, 0.25, "45 columns in total; 29 engineered features are used by models after the warm-up rows are dropped.", size=7.8, color=MUTED, italic=True)
    footer(slide, 3)


def module_overview(prs, num, title, subtitle, function_items, stack_items, workflow, kpis, source, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, f"Module {num}", title, subtitle, page=page, source=source)
    # faint module number
    text(slide, 11.55, 0.35, 1.25, 0.8, num.zfill(2), size=54, color=RGBColor(0xE7, 0xED, 0xF3), bold=True, align=PP_ALIGN.RIGHT)

    rect(slide, 0.55, 1.55, 7.35, 2.42, fill=WHITE, line=LINE, rounded=True)
    text(slide, 0.78, 1.7, 6.8, 0.25, "WHAT IT DOES", size=9, color=TEAL, bold=True)
    rich_text(slide, 0.78, 2.02, 6.85, 1.75, function_items, size=10.8, color=INK, line=1.05, space=7)

    text(slide, 0.55, 4.15, 7.3, 0.25, "TECH STACK & WHY", size=9, color=TEAL, bold=True)
    card_w = 2.33
    x = 0.55
    for name, reason in stack_items:
        rect(slide, x, 4.48, card_w, 1.55, fill=WHITE, line=LINE, rounded=True)
        rect(slide, x, 4.48, card_w, 0.05, fill=TEAL, line=None)
        text(slide, x + 0.13, 4.62, card_w - 0.26, 0.3, name, size=9.2, color=NAVY, bold=True)
        text(slide, x + 0.13, 4.94, card_w - 0.26, 0.95, reason, size=7.5, color=SLATE, line=1.02)
        x += card_w + 0.13

    rect(slide, 8.15, 1.55, 4.62, 3.42, fill=WHITE, line=LINE, rounded=True)
    text(slide, 8.38, 1.7, 4.1, 0.25, "WORKFLOW", size=9, color=TEAL, bold=True)
    y = 2.08
    for i, step in enumerate(workflow, 1):
        rect(slide, 8.38, y, 0.28, 0.28, fill=TEAL, line=None, rounded=True, radius=0.5)
        text(slide, 8.38, y + 0.035, 0.28, 0.2, str(i), size=7.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        text(slide, 8.78, y - 0.01, 3.75, 0.55, step, size=8.9, color=INK, line=1.0)
        y += 0.68

    rect(slide, 8.15, 5.12, 4.62, 1.82, fill=NAVY, line=None, rounded=True)
    text(slide, 8.38, 5.25, 4.0, 0.22, "AT A GLANCE", size=8.5, color=TEAL_LIGHT, bold=True)
    y = 5.48
    for value, label in kpis:
        text(slide, 8.38, y, 1.35, 0.28, value, size=13.5, color=WHITE, bold=True)
        text(slide, 9.68, y + 0.04, 2.75, 0.22, label, size=7.6, color=RGBColor(0xCB, 0xD5, 0xE1))
        y += 0.35
    footer(slide, page)
    return slide


def slide_m0_overview(prs):
    return module_overview(
        prs,
        "0",
        "Data engineering & exploratory analysis",
        "Turn a raw daily price file into a trustworthy, analysis-ready panel — before any model sees it.",
        [
            ("Clean: ", "deduplicate dates, validate OHLC, remove zero-volume rows, align NYSE sessions, and flag filled gaps."),
            ("Derive: ", "returns, cumulative log return, drawdown, range, dollar volume, moving averages, RSI, MACD, Bollinger bands, volatility, ATR."),
            ("Explain: ", "five EDA views and a metrics summary expose trend, tails, volatility clustering, and drawdown risk."),
        ],
        [
            ("pandas", "Time-aware joins, rolling windows, and CSV I/O with minimal glue code."),
            ("NumPy", "Vectorized returns, risk statistics, and array operations for speed and clarity."),
            ("Matplotlib", "Reproducible, publication-ready figures with a consistent visual language."),
        ],
        [
            "Load raw prices and remove invalid / zero-volume sessions.",
            "Align to NYSE sessions; distinguish holidays from data gaps.",
            "Derive returns, risk, and technical features.",
            "Export clean + feature tables and five EDA figures.",
        ],
        [("7,546", "clean sessions"), ("0.0000%", "missing ratio"), ("281", "holiday gaps kept"), ("29", "engineered features")],
        "reports/0_DataPreprocessing/eda_summary.md",
        4,
    )


def slide_m0_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 0 · Results",
        "Thirty years of price history: a long climb, a fat left tail, and clustered risk",
        "The EDA is not decoration — it sets the modelling agenda: non-stationarity, heavy tails, and volatility clustering.",
        page=5,
        source="reports/0_DataPreprocessing/01–05 PNGs · eda_metrics.csv · eda_summary.md",
    )
    images = [
        ("01_price_volume.png", "Price, 100-day MA & volume", 0.55, 1.52, 3.95, 2.36),
        ("02_return_distribution.png", "Daily return distribution & VaR", 4.62, 1.52, 3.95, 2.36),
        ("03_rolling_volatility.png", "21/63-day rolling volatility", 0.55, 3.98, 2.55, 1.65),
        ("04_annual_return_heatmap.png", "Annual × monthly return heatmap", 3.22, 3.98, 2.55, 1.65),
        ("05_max_drawdown.png", "Drawdown path & worst episode", 5.89, 3.98, 2.55, 1.65),
    ]
    for name, caption, x, y, w, h in images:
        picture_fit(slide, REPORTS / "0_DataPreprocessing" / name, x, y, w, h, caption=caption)
    rect(slide, 0.55, 5.78, 7.9, 0.95, fill=NAVY, line=None, rounded=True)
    text(slide, 0.75, 5.89, 7.5, 0.3, "READ-ACROSS", size=8, color=TEAL_LIGHT, bold=True)
    text(slide, 0.75, 6.10, 7.5, 0.5, "CAGR 8.1% with 19.2% volatility; max drawdown −56.8%. Fat tails and vol clustering make risk control a first-class problem, not an afterthought.", size=9.2, color=WHITE, line=1.05)

    rect(slide, 8.7, 1.52, 4.08, 5.21, fill=WHITE, line=LINE, rounded=True)
    text(slide, 8.93, 1.67, 3.6, 0.25, "FULL-SAMPLE RISK SNAPSHOT", size=8.5, color=TEAL, bold=True)
    rows = [
        ["Metric", "Value"],
        ["Total return", "927.6%"],
        ["CAGR", "8.09%"],
        ["Annual volatility", "19.18%"],
        ["Sharpe / Sortino", "0.406 / 0.51"],
        ["Max drawdown", "−56.78%"],
        ["Longest underwater (days)", "1,802"],
        ["Up-day ratio", "53.66%"],
        ["Skew / excess kurtosis", "−0.36 / 10.05"],
        ["Daily VaR / CVaR (95%)", "−1.84% / −2.92%"],
        ["Best / worst year", "1997 +31% / 2008 −38%"],
    ]
    table(slide, rows, 8.93, 1.98, 3.62, 4.4, col_widths=[1.9, 1.7], font_size=8.2, highlight_rows=(5,))
    text(slide, 8.93, 6.45, 3.6, 0.2, "Drawdown peak: 2009-03-09", size=7.3, color=MUTED, italic=True)
    footer(slide, 5)


def slide_m1_overview(prs):
    return module_overview(
        prs,
        "1",
        "Time-series forecasting: 5 and 20 sessions ahead",
        "Predict the path of the index close, not the next return — and compare against a deliberately strong Naive baseline.",
        [
            ("Task: ", "direct multi-step forecasts of closing price for the next 5 or 20 trading sessions."),
            ("Models: ", "Naive (last close), XGBoost (one model per step), LSTM (30-day sequence → one path)."),
            ("Protocol: ", "5-day uses a fixed model; 20-day refits on expanding history. All windows are non-overlapping and NYSE-aligned."),
        ],
        [
            ("XGBoost", "Strong tabular learner for nonlinear interactions; cheap to refit at each cutoff."),
            ("PyTorch LSTM", "Captures short-memory dynamics across 30 days; one network outputs the full horizon."),
            ("exchange-calendars", "NYSE session alignment prevents fake trading days and look-ahead in window construction."),
        ],
        [
            "Build 30-day feature windows with NYSE checks.",
            "Fit Naive, per-step XGBoost, and LSTM.",
            "Score MAE / RMSE / R² / MAPE by step.",
            "Emit a 5-day forecast for the requested window.",
        ],
        [("219 / 54", "test windows, 5d / 20d"), ("3", "model families"), ("2", "forecast horizons"), ("30", "lookback days")],
        "reports/1_TimeSerialAnalyze/metrics/*.json",
        6,
    )


def slide_m1_metrics(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 1 · Results",
        "LSTM wins on MAE — but the margin over Naive is small",
        "The model ranking is consistent across horizons; the economic difference is modest. R² is dominated by the price level.",
        page=7,
        source="reports/1_TimeSerialAnalyze/metrics/5_*.json, 20_*.json · overall_mae_improvement.png · step_mae_improvement_heatmap.png",
    )
    rows5 = [
        ["5-day", "Val MAE", "Test MAE", "Test RMSE", "Test R²", "MAPE"],
        ["Naive", "45.05", "68.31", "95.75", "0.9941", "1.300%"],
        ["XGBoost", "44.80", "68.01", "95.47", "0.9941", "1.295%"],
        ["LSTM", "44.46", "67.74", "95.39", "0.9941", "1.291%"],
    ]
    rows20 = [
        ["20-day", "Val MAE", "Test MAE", "Test RMSE", "Test R²", "MAPE"],
        ["Naive", "74.81", "119.56", "158.67", "0.9835", "2.282%"],
        ["XGBoost", "72.95", "117.62", "157.41", "0.9837", "2.248%"],
        ["LSTM", "72.26", "116.97", "156.89", "0.9839", "2.237%"],
    ]
    table(slide, rows5, 0.55, 1.52, 3.95, 2.0, col_widths=[0.95, 0.8, 0.85, 0.9, 0.8, 0.8], font_size=8.2, highlight_rows=(3,))
    table(slide, rows20, 4.62, 1.52, 3.95, 2.0, col_widths=[0.95, 0.8, 0.85, 0.9, 0.8, 0.8], font_size=8.2, highlight_rows=(3,))
    rect(slide, 8.75, 1.52, 4.03, 2.0, fill=NAVY, line=None, rounded=True)
    text(slide, 8.98, 1.66, 3.6, 0.25, "THE HONEST READ", size=8.5, color=TEAL_LIGHT, bold=True)
    rich_text(
        slide,
        8.98,
        1.96,
        3.6,
        1.45,
        [
            ("5-day: ", "LSTM MAE 67.74 vs 68.31 Naive (−0.84%)."),
            ("20-day: ", "116.97 vs 119.56 (−2.17%)."),
            ("But: ", "R² ≈ 0.99 because price levels are high; MAE/MAPE are the decision-relevant metrics."),
        ],
        size=9.3,
        color=WHITE,
        line=1.05,
        space=6,
    )
    picture_fit(slide, REPORTS / "1_TimeSerialAnalyze" / "overall_mae_improvement.png", 0.55, 3.82, 6.0, 2.95, caption="Overall MAE improvement vs Naive")
    picture_fit(slide, REPORTS / "1_TimeSerialAnalyze" / "step_mae_improvement_heatmap.png", 6.77, 3.82, 6.0, 2.95, caption="Step-level MAE improvement heatmap")
    footer(slide, 7)


def slide_m1_window(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 1 · Forecast & diagnostics",
        "A flat five-day path for 16–20 November 2026",
        "The delivered window is a direct multi-step forecast from the latest available cutoff; diagnostics separate model design from evaluation protocol.",
        page=8,
        source="reports/1_TimeSerialAnalyze/forecast_window.csv · test_percentage_errors.json · slide1–3 PNGs",
    )
    for i, (name, caption) in enumerate(
        [
            ("slide1_data_preparation.png", "Data preparation & regime view"),
            ("slide2_direct_forecasting.png", "Direct multi-step model design"),
            ("slide3_evaluation_protocol.png", "Fixed vs expanding evaluation"),
        ]
    ):
        picture_fit(slide, REPORTS / "1_TimeSerialAnalyze" / name, 0.55 + i * 3.88, 1.5, 3.7, 2.15, caption=caption)

    rows_forecast = [
        ["Date", "Step", "Predicted close"],
        ["2026-11-16", "1", "7,564.23"],
        ["2026-11-17", "2", "7,559.15"],
        ["2026-11-18", "3", "7,564.55"],
        ["2026-11-19", "4", "7,568.79"],
        ["2026-11-20", "5", "7,567.23"],
    ]
    table(slide, rows_forecast, 0.55, 4.05, 3.35, 1.85, col_widths=[1.2, 0.55, 1.35], font_size=8.5)
    rows_mape = [
        ["Horizon", "Model", "MAPE", "Median APE", "P90 APE"],
        ["5d", "Naive", "1.300%", "0.927%", "2.862%"],
        ["5d", "LSTM", "1.291%", "0.908%", "2.834%"],
        ["20d", "Naive", "2.282%", "1.792%", "4.809%"],
        ["20d", "LSTM", "2.237%", "1.738%", "4.577%"],
    ]
    table(slide, rows_mape, 4.12, 4.05, 4.4, 1.85, col_widths=[0.75, 0.95, 0.9, 1.05, 1.0], font_size=8.2, highlight_rows=(2, 4))
    rect(slide, 8.75, 4.05, 4.03, 1.85, fill=TEAL_PALE, line=None, rounded=True)
    text(slide, 8.98, 4.18, 3.55, 0.25, "WHAT IT MEANS", size=8.5, color=TEAL, bold=True)
    rich_text(
        slide,
        8.98,
        4.47,
        3.55,
        1.3,
        [
            ("Small edge: ", "the LSTM improves MAE by <2.2% and MAPE by <0.05 pp."),
            ("Harder 20-day: ", "errors roughly double; the ranking survives."),
            ("Not a trading signal: ", "point accuracy does not translate directly into returns."),
        ],
        size=9.2,
        color=INK,
        line=1.02,
        space=5,
    )
    footer(slide, 8)


def slide_m2_overview(prs):
    return module_overview(
        prs,
        "2",
        "Next-day direction: up or down?",
        "A deliberately small feature set and three classifiers test whether the next close can be classified better than an always-up baseline.",
        [
            ("Label: ", "next close > current close → 1 (up), otherwise 0 (flat or down)."),
            ("Features: ", "lagged log return, 20-day MA deviation, 21-day annualized volatility."),
            ("Output: ", "probability of an up day and a binary signal; the best validation-AUC model is carried to the test period."),
        ],
        [
            ("scikit-learn", "Pipelines, scaling, classification reports, and a clean logistic baseline."),
            ("XGBoost", "A nonlinear tabular alternative that can capture interactions the linear model cannot."),
            ("joblib", "Serializes the selected scaler + model as one portable artifact."),
        ],
        [
            "Build labels within each chronological segment.",
            "Fit logistic, random forest, and XGBoost on train.",
            "Select by validation ROC AUC, freeze, and score test.",
            "Export 1,131 test signals for the backtest.",
        ],
        [("1,131", "test signals"), ("3", "classifiers + baseline"), ("3", "input features"), ("2", "classes")],
        "reports/2_RiseFallForecast/metrics/*.csv, signals/*.csv",
        9,
    )


def slide_m2_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 2 · Results",
        "The classifiers learn to say “up” — not to separate up from down",
        "Accuracy barely beats the base rate; AUC is close to 0.5. The high recall on up days is mostly a class-imbalance artefact.",
        page=10,
        source="reports/2_RiseFallForecast/metrics/test_metrics.csv, validation_metrics.csv, *_report.txt · figures/*.png · signals/test_signals.csv",
    )
    rows = [
        ["Model", "Val acc", "Val AUC", "Test acc", "Test F1", "Test AUC"],
        ["Always up", "55.26%", "0.500", "53.58%", "0.698", "0.500"],
        ["Logistic", "55.44%", "0.501", "53.58%", "0.688", "0.512"],
        ["Random forest", "55.88%", "0.500", "54.38%", "0.691", "0.526"],
        ["XGBoost", "54.82%", "0.500", "53.23%", "0.679", "0.514"],
    ]
    table(slide, rows, 0.55, 1.52, 6.1, 2.16, col_widths=[1.45, 0.92, 0.88, 0.92, 0.88, 0.88], font_size=8.2, highlight_rows=(3,))
    rows_class = [
        ["Logistic test", "Precision", "Recall", "F1", "N"],
        ["Down / flat", "0.50", "0.05", "0.09", "525"],
        ["Up", "0.54", "0.96", "0.69", "606"],
    ]
    table(slide, rows_class, 0.55, 3.95, 5.35, 1.55, col_widths=[1.55, 1.0, 0.8, 0.7, 0.8], font_size=8.3)
    rect(slide, 0.55, 5.72, 6.1, 0.9, fill=NAVY, line=None, rounded=True)
    text(slide, 0.75, 5.82, 5.7, 0.25, "SIGNAL HANDOFF", size=8, color=TEAL_LIGHT, bold=True)
    text(slide, 0.75, 6.04, 5.7, 0.5, "1,131 signals · 95.4% predicted UP · 52 down calls · 2 missing-signal days passed as flat.", size=8.8, color=WHITE, line=1.0)

    picture_fit(slide, REPORTS / "2_RiseFallForecast" / "figures" / "validation_confusion_matrices.png", 6.95, 1.52, 5.8, 1.62, caption="Validation confusion matrices")
    picture_fit(slide, REPORTS / "2_RiseFallForecast" / "figures" / "test_confusion_matrices.png", 6.95, 3.26, 5.8, 1.62, caption="Test confusion matrices")
    add_chart(
        slide,
        6.95,
        5.02,
        5.8,
        1.85,
        ["2022", "2023", "2024", "2025", "2026"],
        [83.95, 99.60, 100.0, 93.20, 96.33],
        "Share of UP signals by year (%) — an always-up tendency",
    )
    footer(slide, 10)


def slide_m3_overview(prs):
    return module_overview(
        prs,
        "3",
        "Cost-aware strategy backtesting",
        "Five rules, one signal set, explicit costs: does the classifier create economic value after 10 bps per side and financing?",
        [
            ("Rules: ", "A Buy & Hold; B signal long/flat; C signal long/short; D volatility target (cap 1.75); E volatility + trend cap (1.4/0.5)."),
            ("Accounting: ", "positions at t close earn t→t+1 return; 0.1% one-way cost; 3% financing on leverage; 0.30 position buffer."),
            ("Diagnostics: ", "CAGR, volatility, Sharpe, max drawdown, Calmar, turnover, cost drag, and 2025 drawdown anatomy."),
        ],
        [
            ("NumPy + pandas", "Vectorized positions, P&L, drawdowns, and trade logs with explicit t→t+1 alignment."),
            ("Custom engine", "No hidden backtester: costs, financing, and signal gaps are handled transparently."),
            ("Matplotlib", "Equity, drawdown, and year-by-year diagnostics in a consistent visual style."),
        ],
        [
            "Read module 2 signals and daily closes.",
            "Build A–E positions with the 0.30 buffer.",
            "Apply costs and financing; compute metrics.",
            "Stress-test financing, drawdown window, and years.",
        ],
        [("1,133", "test trading days"), ("5", "strategies"), ("0.1%", "one-way cost"), ("86", "trades")],
        "reports/3_TradingStrategy_Backtesting/metrics/*.json · positions/*.csv",
        11,
    )


def slide_m3_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 3 · Results",
        "Only E improves return, Sharpe, drawdown, and Calmar together",
        "The signal rules B and C do not beat Buy & Hold; leverage (D) buys return at the cost of a deeper drawdown.",
        page=12,
        source="reports/3_TradingStrategy_Backtesting/metrics/test_metrics.json, benchmark_comparison.json · positions/*.csv",
    )
    rows = [
        ["Strategy", "CAGR", "Vol", "Sharpe", "Max DD", "Calmar", "Avg pos", "Trades"],
        ["A  Buy & Hold", "15.61%", "16.54%", "0.960", "−18.90%", "0.826", "1.00", "1"],
        ["B  Long / flat", "14.27%", "16.31%", "0.900", "−18.90%", "0.755", "0.95", "18"],
        ["C  Long / short", "12.86%", "16.56%", "0.813", "−18.90%", "0.680", "0.90", "36"],
        ["D  Vol target", "18.47%", "19.84%", "0.954", "−24.71%", "0.747", "1.33", "10"],
        ["E  Vol + trend", "15.94%", "15.55%", "1.029", "−17.71%", "0.900", "1.11", "21"],
    ]
    table(slide, rows, 0.55, 1.5, 12.2, 2.2, col_widths=[2.5, 0.95, 0.9, 0.9, 1.0, 0.9, 0.9, 0.8], font_size=8.6, highlight_rows=(5,))
    picture_fit(slide, REPORTS / "3_TradingStrategy_Backtesting" / "equity_drawdown.png", 0.55, 3.9, 3.75, 2.2, caption="Equity & drawdown: five rules")
    picture_fit(slide, REPORTS / "3_TradingStrategy_Backtesting" / "overall_return_improvement.png", 4.55, 3.9, 3.75, 2.2, caption="Relative improvement vs Buy & Hold")
    picture_fit(slide, REPORTS / "3_TradingStrategy_Backtesting" / "year_by_year_excess.png", 8.55, 3.9, 3.75, 2.2, caption="Yearly excess return")
    rect(slide, 0.55, 6.28, 12.2, 0.55, fill=TEAL_PALE, line=None, rounded=True)
    text(slide, 0.75, 6.38, 11.8, 0.3, "E is the only rule that improves all four headline metrics — but its edge is small and, as the next slide shows, highly concentrated in 2024.", size=9.4, color=TEAL, bold=True)
    footer(slide, 12)


def slide_m3_robustness(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 3 · Robustness",
        "Where the edge comes from — and why it may not travel",
        "Same volatility rule, one trend overlay: E cuts the 2025 drawdown by 7 pp versus D. But excluding 2024, E lags Buy & Hold.",
        page=13,
        source="reports/3_TradingStrategy_Backtesting/metrics/{benchmark_comparison,cost_sensitivity,drawdown_window_2025}.json · trades_test.csv",
    )
    for i, (name, caption) in enumerate(
        [
            ("drawdown_anatomy_2025.png", "2025 drawdown: positions & net value"),
            ("slide1_data_and_signal.png", "Data preparation & signal"),
            ("slide2_position_rules.png", "Position rules A–E"),
            ("slide3_backtest_protocol.png", "Backtest protocol"),
        ]
    ):
        x = 0.55 + (i % 2) * 3.62
        y = 1.5 + (i // 2) * 2.28
        picture_fit(slide, REPORTS / "3_TradingStrategy_Backtesting" / name, x, y, 3.45, 2.12, caption=caption)

    rows_b = [
        ["E vs A", "ΔCAGR", "ΔSharpe", "ΔMDD"],
        ["Excess", "+0.33pp", "+0.070", "+1.19pp"],
    ]
    table(slide, rows_b, 7.95, 1.5, 4.8, 0.72, col_widths=[1.1, 1.1, 1.1, 1.1], font_size=7.8, align_right_from=1)
    rows_fin = [
        ["Financing", "E CAGR", "E Sharpe", "E MDD"],
        ["3.0%", "15.94%", "1.029", "−17.71%"],
        ["4.5%", "15.56%", "1.008", "−17.74%"],
        ["6.0%", "15.18%", "0.987", "−17.76%"],
    ]
    table(slide, rows_fin, 7.95, 2.38, 4.8, 1.3, col_widths=[0.95, 1.05, 1.0, 1.0], font_size=7.6)
    rows_dd = [
        ["2025 drawdown", "Avg pos", "Window return"],
        ["A / B / C", "1.00", "−18.98%"],
        ["D", "1.33", "−24.83%"],
        ["E", "0.88", "−17.82%"],
    ]
    table(slide, rows_dd, 7.95, 3.85, 4.8, 1.25, col_widths=[1.55, 1.0, 1.15], font_size=7.6, highlight_rows=(3,))
    rect(slide, 7.95, 5.27, 4.8, 1.25, fill=AMBER_PALE, line=None, rounded=True)
    text(slide, 8.15, 5.38, 4.4, 0.22, "CONCENTRATION RISK", size=8, color=AMBER, bold=True)
    text(slide, 8.15, 5.62, 4.4, 0.8, "2024 contributes most of E’s excess. Excluding 2024: A +55.1% vs E +48.2% cumulative — a ~7 pp lag. The risk improvement persists; the return edge does not.", size=7.6, color=INK, line=1.02)
    footer(slide, 13)


def slide_m4_overview(prs):
    return module_overview(
        prs,
        "4",
        "Reinforcement learning for long-term allocation",
        "Can an agent learn when to be 0%, 50%, or 100% invested — and does it survive the out-of-sample test?",
        [
            ("Environment: ", "10-day feature window + current position (51-dim state); actions {0, 0.5, 1.0}; reward = net return after 10 bps."),
            ("Agents: ", "tabular Q-learning on 4 discrete trend/volatility states vs PPO with two 128-unit hidden layers, early-stopped on validation Sharpe."),
            ("Benchmark: ", "Buy & Hold, with the same test window and cost assumption."),
        ],
        [
            ("Gymnasium", "A standard env API keeps the state/action/reward contract explicit and testable."),
            ("Stable-Baselines3 PPO", "A reliable PPO implementation with vectorized rollouts and early stopping."),
            ("PyTorch + NumPy", "PPO backend; the compact Q-table baseline is implemented with NumPy arrays."),
        ],
        [
            "Build the env from the feature panel.",
            "Train Q-learning (30 epochs) and PPO (100k steps).",
            "Select on validation Sharpe; roll out on test.",
            "Compare return, Sharpe, and max drawdown.",
        ],
        [("100k", "PPO training steps"), ("4", "Q-learning states"), ("3", "action levels"), ("1", "test window")],
        "reports/4_Long-termBenefits/test_metrics.csv · train_curve.png",
        14,
    )


def slide_m4_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 4 · Results",
        "A spectacular Q-learning result — and a fragile PPO",
        "The latest test artifact is the source of truth: Q-learning is strong, PPO is negative, Buy & Hold is the stable middle ground.",
        page=15,
        source="reports/4_Long-termBenefits/test_metrics.csv · train_curve.png, long_term_comparison.png, drawdown.png, return_hist.png",
    )
    rows = [
        ["Strategy", "Cumulative return", "Sharpe", "Max drawdown"],
        ["PPO", "−6.84%", "−0.096", "−25.20%"],
        ["Q-learning", "425.44%", "3.775", "−3.72%"],
        ["Buy & Hold", "92.44%", "0.979", "−18.90%"],
    ]
    table(slide, rows, 0.55, 1.52, 5.2, 1.6, col_widths=[1.2, 1.5, 1.1, 1.3], font_size=8.8, highlight_rows=(2,))
    rect(slide, 0.55, 3.35, 5.2, 2.85, fill=NAVY, line=None, rounded=True)
    text(slide, 0.78, 3.48, 4.7, 0.25, "READ WITH CAUTION", size=8.5, color=TEAL_LIGHT, bold=True)
    rich_text(
        slide,
        0.78,
        3.78,
        4.7,
        2.2,
        [
            ("Q-learning: ", "425% looks extraordinary, but a 4-state trend/volatility rule in a strong bull window is a regime bet, not a general policy."),
            ("PPO: ", "test return is −6.8%; across observed runs the same setup ranged from +43.3% to −6.8%. The variance is the finding."),
            ("Deployment: ", "neither agent is robust enough to treat as alpha; Buy & Hold remains the honest baseline."),
        ],
        size=9.0,
        color=WHITE,
        line=1.05,
        space=6,
    )
    picture_fit(slide, REPORTS / "4_Long-termBenefits" / "train_curve.png", 6.0, 1.52, 3.4, 1.95, caption="PPO validation Sharpe during training")
    picture_fit(slide, REPORTS / "4_Long-termBenefits" / "long_term_comparison.png", 9.55, 1.52, 3.35, 1.95, caption="Long-term net value")
    picture_fit(slide, REPORTS / "4_Long-termBenefits" / "drawdown.png", 6.0, 3.62, 3.4, 1.95, caption="Dynamic drawdown")
    picture_fit(slide, REPORTS / "4_Long-termBenefits" / "return_hist.png", 9.55, 3.62, 3.35, 1.95, caption="Step-return distribution")
    text(slide, 6.0, 5.75, 6.9, 0.8, "Observed PPO cumulative returns across runs: +43.3%, +25.9%, +12.5%, −6.8%. The narrative report records yet another seed → always re-read the latest CSV.", size=8.2, color=SLATE, italic=True, line=1.05)
    footer(slide, 15)


def slide_m5_overview(prs):
    return module_overview(
        prs,
        "5",
        "Volatility modeling, forecasting, and volatility targeting",
        "Model the conditional variance of returns — then use the forecast for position sizing rather than price direction.",
        [
            ("Models: ", "GARCH(1,1), EGARCH(1,1), and GJR-GARCH(1,1); 1/5/10-day rolling forecasts with 20-day re-estimation."),
            ("Evaluation: ", "RMSE, MAE, QLIKE, Mincer–Zarnowitz R², and Diebold–Mariano tests against GARCH; RV20 naive is the baseline."),
            ("Use case: ", "vol-target weight min(15% / forecast vol, 1.0), with 10 bps one-way cost and a 3% financing rate."),
        ],
        [
            ("arch", "Maximum-likelihood GARCH-family fitting, filtering, and simulation in one mature package."),
            ("statsmodels + SciPy", "Ljung–Box diagnostics, distributions, and the statistical tests behind the forecast comparison."),
            ("pandas + NumPy", "Return construction, rolling realized volatility, and panel joins at daily frequency."),
        ],
        [
            "Build log returns and calendar splits.",
            "Fit the three GARCH-family models on train.",
            "Roll 1/5/10-step forecasts on val + test.",
            "Score, backtest vol targeting, and stress costs.",
        ],
        [("5,567", "train sessions"), ("757", "validation"), ("1,221", "test"), ("4", "models incl. RV20")],
        "reports/5_VolatilityModelingAndForecasting/summary.md · forecast_metrics.csv",
        16,
    )


def slide_m5_accuracy(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 5 · Forecast accuracy",
        "EGARCH wins at one day; GJR-GARCH wins at five and ten days",
        "The ranking depends on the loss function. RMSE favors EGARCH at h=1; QLIKE favors GJR at h=5/10. RV20 is a hard baseline.",
        page=17,
        source="reports/5_VolatilityModelingAndForecasting/forecast_metrics.csv, dm_test.csv, model_parameters.csv · 01,02,05 PNGs",
    )
    rows_rmse = [
        ["Test RMSE", "h=1", "h=5", "h=10"],
        ["GARCH", "12.34", "7.47", "6.83"],
        ["EGARCH", "11.96", "6.51", "6.45"],
        ["GJR-GARCH", "12.12", "6.91", "6.41"],
        ["RV20 naive", "12.50", "8.04", "7.35"],
    ]
    table(slide, rows_rmse, 0.55, 1.5, 5.55, 1.85, col_widths=[1.55, 0.9, 0.9, 0.9], font_size=8.4, highlight_rows=(2,))
    rows_q = [
        ["Test QLIKE", "h=1", "h=5", "h=10"],
        ["GARCH", "1.573", "0.358", "0.278"],
        ["EGARCH", "1.530", "0.374", "0.450"],
        ["GJR-GARCH", "1.530", "0.321", "0.251"],
        ["RV20 naive", "1.669", "0.457", "0.375"],
    ]
    table(slide, rows_q, 0.55, 3.55, 5.55, 1.85, col_widths=[1.55, 0.9, 0.9, 0.9], font_size=8.4)
    rect(slide, 0.55, 5.62, 5.55, 1.0, fill=NAVY, line=None, rounded=True)
    text(slide, 0.75, 5.72, 5.2, 0.22, "DIEBOLD–MARIANO VS GARCH", size=8, color=TEAL_LIGHT, bold=True)
    text(slide, 0.75, 5.96, 5.2, 0.55, "EGARCH h=1 p=0.0013 · h=5 p=0.00034 · h=10 p=0.36\nGJR h=5 p=0.018 · h=1 p=0.10 · h=10 p=0.087", size=7.6, color=WHITE, line=1.0)

    picture_fit(slide, REPORTS / "5_VolatilityModelingAndForecasting" / "01_conditional_volatility.png", 6.55, 1.5, 6.2, 3.0, caption="Conditional volatility: forecast vs realized")
    picture_fit(slide, REPORTS / "5_VolatilityModelingAndForecasting" / "02_forecast_accuracy.png", 6.55, 4.65, 4.0, 1.75, caption="Forecast accuracy by horizon")
    picture_fit(slide, REPORTS / "5_VolatilityModelingAndForecasting" / "05_forecast_vs_realized.png", 10.72, 4.65, 2.02, 2.0, caption="Forecast vs realized")
    footer(slide, 17)


def slide_m5_backtest(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Module 5 · Volatility targeting",
        "Volatility forecasts cut risk — but not improve Sharpe",
        "The EGARCH-tilted portfolio cuts volatility and drawdown, but gives up return; RV20 captures much of the benefit with lower turnover.",
        page=18,
        source="reports/5_VolatilityModelingAndForecasting/backtest_metrics.csv, cost_sensitivity.csv, model_parameters.csv · 03,04 PNGs",
    )
    rows_b = [
        ["Strategy", "Total", "CAGR", "Vol", "Sharpe", "Max DD", "Turnover"],
        ["Buy & Hold", "58.49%", "9.97%", "17.17%", "0.639", "−25.43%", "0.21"],
        ["Vol target (EGARCH)", "41.77%", "7.47%", "12.99%", "0.620", "−19.42%", "6.71"],
        ["Vol target (RV20)", "46.43%", "8.19%", "13.67%", "0.644", "−20.12%", "2.74"],
    ]
    table(slide, rows_b, 0.55, 1.5, 6.15, 1.5, col_widths=[1.6, 0.8, 0.8, 0.8, 0.8, 0.9, 0.8], font_size=7.8)
    rows_cost = [
        ["EGARCH cost", "Total", "CAGR", "Sharpe", "Max DD"],
        ["0.0%", "46.45%", "8.19%", "0.671", "−18.67%"],
        ["0.1%", "41.77%", "7.47%", "0.620", "−19.42%"],
        ["0.2%", "37.23%", "6.75%", "0.568", "−20.17%"],
    ]
    table(slide, rows_cost, 0.55, 3.15, 6.15, 1.25, col_widths=[1.2, 1.1, 1.0, 1.0, 1.0], font_size=7.8)
    rows_par = [
        ["Model", "α", "γ", "β", "ν", "Persist.", "AIC"],
        ["GARCH", "0.107", "—", "0.881", "—", "0.988", "15,542.6"],
        ["EGARCH", "0.137", "−0.148", "0.982", "7.35", "0.982", "15,079.5"],
        ["GJR", "≈0", "0.177", "0.901", "7.38", "0.990", "15,117.4"],
    ]
    table(slide, rows_par, 0.55, 4.62, 6.15, 1.2, col_widths=[1.0, 0.8, 0.8, 0.8, 0.65, 0.85, 1.0], font_size=7.2)
    text(slide, 0.55, 6.02, 6.15, 0.7, "EGARCH selected on validation RMSE (h=1: 13.99) and stored in selected_model.json. Annual turnover 6.7× makes the strategy cost-sensitive.", size=7.8, color=SLATE, italic=True)

    picture_fit(slide, REPORTS / "5_VolatilityModelingAndForecasting" / "03_equity_and_drawdown.png", 7.0, 1.5, 5.75, 3.35, caption="Equity and drawdown: Buy & Hold vs vol targeting")
    picture_fit(slide, REPORTS / "5_VolatilityModelingAndForecasting" / "04_weights.png", 7.0, 4.98, 4.45, 2.0, caption="Weights vs forecast and historical volatility")
    rect(slide, 11.6, 4.98, 1.15, 2.0, fill=TEAL_PALE, line=None, rounded=True)
    text(slide, 11.7, 5.1, 0.95, 1.7, "−4.4 pp\nvol\n\n−6.0 pp\ndrawdown\n\n−0.02\nSharpe", size=8.2, color=TEAL, bold=True, align=PP_ALIGN.CENTER, line=1.05)
    footer(slide, 18)


def slide_synthesis(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Synthesis",
        "The most transportable result is risk control — not point accuracy",
        "Across five modules, statistical fit improves more reliably than economic value. The strongest deployable idea is a volatility/trend overlay.",
        page=19,
        source="Cross-module synthesis of reports/0–5 and run_summary.md",
    )
    steps = ["Data", "Features", "Forecast", "Direction", "Backtest", "RL / Vol"]
    x = 0.55
    for i, step in enumerate(steps):
        rect(slide, x, 1.5, 1.82, 0.55, fill=NAVY if i in (0, 5) else WHITE, line=LINE, rounded=True)
        text(slide, x + 0.1, 1.59, 1.62, 0.25, step.upper(), size=7.6, color=TEAL_LIGHT if i in (0, 5) else NAVY, bold=True, align=PP_ALIGN.CENTER)
        if i < len(steps) - 1:
            text(slide, x + 1.82, 1.58, 0.22, 0.25, "→", size=11, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
        x += 2.04

    cards = [
        ("Statistical fit", "LSTM MAE 67.74 vs 68.31 Naive; R² > 0.98. A real but small edge in point forecasts.", TEAL),
        ("Economic edge", "Best test AUC 0.526; E Sharpe 1.03 vs 0.96. The signal alone is not a strategy.", AMBER),
        ("Risk control", "E drawdown −17.7% vs −18.9%; EGARCH vol target −19.4% vs −25.4%. The most consistent gain.", GREEN),
    ]
    for i, (title, body, color) in enumerate(cards):
        x = 0.55 + i * 4.08
        rect(slide, x, 2.35, 3.9, 1.55, fill=WHITE, line=LINE, rounded=True)
        rect(slide, x, 2.35, 3.9, 0.05, fill=color, line=None)
        text(slide, x + 0.18, 2.48, 3.55, 0.28, title, size=11, color=NAVY, bold=True)
        text(slide, x + 0.18, 2.82, 3.55, 0.95, body, size=8.7, color=SLATE, line=1.04)

    rect(slide, 0.55, 4.18, 6.0, 2.0, fill=TEAL_PALE, line=None, rounded=True)
    text(slide, 0.78, 4.31, 5.5, 0.25, "WHAT WE CAN CLAIM", size=8.6, color=TEAL, bold=True)
    rich_text(
        slide,
        0.78,
        4.6,
        5.5,
        1.45,
        [
            ("LSTM: ", "best point forecast at both horizons, with a small MAE/MAPE gain."),
            ("E rule: ", "improves Sharpe and drawdown at 3% financing; risk benefit survives higher financing."),
            ("EGARCH: ", "best 1-day volatility RMSE and a significant DM test vs GARCH."),
        ],
        size=8.9,
        color=INK,
        line=1.02,
        space=5,
    )
    rect(slide, 6.78, 4.18, 6.0, 2.0, fill=RED_PALE, line=None, rounded=True)
    text(slide, 7.01, 4.31, 5.5, 0.25, "WHAT WE CANNOT CLAIM", size=8.6, color=RED, bold=True)
    rich_text(
        slide,
        7.01,
        4.6,
        5.5,
        1.45,
        [
            ("Direction: ", "no stable AUC above 0.53; high up-recall is a class-imbalance artefact."),
            ("RL alpha: ", "Q-learning is regime-specific; PPO varies from +43% to −7% across runs."),
            ("Robustness: ", "E’s return edge is concentrated in 2024; no 2008/2020 stress test in this window."),
        ],
        size=8.9,
        color=INK,
        line=1.02,
        space=5,
    )
    footer(slide, 19)


def slide_limitations(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(
        slide,
        "Limitations & next steps",
        "Strengthening the analysis — without overclaiming",
        "The project is a transparent research prototype, not an execution-ready strategy. These are the main gaps and the next experiments.",
        page=20,
        source="reports/1–5 narrative reports · run_summary.md",
    )
    limits = [
        ("One index, one test window", "S&P 500, 2022-05 → 2026-11; a strong bull regime. Conclusions may not survive 2008/2020-style stress."),
        ("Signal-level execution", "Close-to-close fills, no bid–ask spread, slippage, futures roll, or margin constraints; index is not directly tradable."),
        ("Model stability", "PPO varies widely across runs; Q-learning’s 4-state policy is a regime bet; direction AUC is fragile."),
        ("Multiple comparisons", "Many models/metrics increase false-discovery risk; no formal correction across the module set."),
    ]
    for i, (title, body) in enumerate(limits):
        x = 0.55 + (i % 2) * 6.16
        y = 1.55 + (i // 2) * 1.75
        rect(slide, x, y, 5.98, 1.55, fill=WHITE, line=LINE, rounded=True)
        rect(slide, x, y, 0.06, 1.55, fill=RED if i < 2 else AMBER, line=None)
        text(slide, x + 0.22, y + 0.14, 5.45, 0.28, title, size=10.5, color=NAVY, bold=True)
        text(slide, x + 0.22, y + 0.48, 5.45, 0.9, body, size=8.7, color=SLATE, line=1.04)

    text(slide, 0.55, 5.2, 12.2, 0.25, "NEXT EXPERIMENTS", size=9, color=TEAL, bold=True)
    nexts = [
        ("Walk-forward", "Re-fit and re-select every year, not once."),
        ("Regime-aware", "Condition on volatility / trend regimes."),
        ("Execution model", "Add slippage, spread, and market impact."),
        ("Ensemble", "Combine LSTM, XGBoost, and volatility signals."),
    ]
    x = 0.55
    for title, body in nexts:
        rect(slide, x, 5.55, 2.94, 1.2, fill=TEAL_PALE, line=None, rounded=True)
        text(slide, x + 0.16, 5.66, 2.65, 0.25, title, size=9.2, color=TEAL, bold=True)
        text(slide, x + 0.16, 5.94, 2.65, 0.7, body, size=7.8, color=INK, line=1.0)
        x += 3.08
    footer(slide, 20)


def _report_files():
    files = [p for p in REPORTS.rglob("*") if p.is_file() and p.suffix.lower() != ".pptx"]
    return sorted(files, key=lambda p: p.as_posix().lower())


def _group_lines(groups):
    lines = []
    for label, files in groups:
        lines.append(("header", f"{label}  ({len(files)} files)"))
        for f in files:
            rel = f.relative_to(REPORTS).as_posix()
            lines.append(("file", rel))
    return lines


def appendix_slide(prs, title, subtitle, groups, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "Appendix · Evidence inventory", title, subtitle, page=page, source="All paths relative to reports/")
    lines = _group_lines(groups)
    # split roughly in half, keeping group headers in order
    half = (len(lines) + 1) // 2
    columns = [lines[:half], lines[half:]]
    for ci, column in enumerate(columns):
        x = 0.55 + ci * 6.15
        y = 1.55
        for kind, text_value in column:
            if kind == "header":
                text(slide, x, y, 5.9, 0.24, text_value.upper(), size=8.6, color=TEAL, bold=True)
                y += 0.28
            else:
                text(slide, x, y, 5.9, 0.22, text_value, size=8.4, color=INK if ci == 0 else SLATE, line=0.95)
                y += 0.275
    footer(slide, page)


def slide_appendix(prs):
    files = _report_files()
    groups = {
        "M0": [p for p in files if p.relative_to(REPORTS).parts[0] == "0_DataPreprocessing"],
        "M1": [p for p in files if p.relative_to(REPORTS).parts[0] == "1_TimeSerialAnalyze"],
        "M2": [p for p in files if p.relative_to(REPORTS).parts[0] == "2_RiseFallForecast"],
        "M3": [p for p in files if p.relative_to(REPORTS).parts[0] == "3_TradingStrategy_Backtesting"],
        "M4": [p for p in files if p.relative_to(REPORTS).parts[0] == "4_Long-termBenefits"],
        "M5": [p for p in files if p.relative_to(REPORTS).parts[0] == "5_VolatilityModelingAndForecasting"],
    }
    top = [p for p in files if len(p.relative_to(REPORTS).parts) == 1]
    appendix_slide(
        prs,
        "Modules 0–1: every output file",
        "EDA figures, cleaned tables, metrics, predictions, models, and the narrative report.",
        [
            ("Module 0 · DataPreprocessing", groups["M0"]),
            ("Module 1 · TimeSerialAnalyze", groups["M1"]),
        ],
        21,
    )
    appendix_slide(
        prs,
        "Modules 2–3: every output file",
        "Classification reports, confusion matrices, signals, strategy metrics, positions, trades, figures, and narrative reports.",
        [
            ("Module 2 · RiseFallForecast", groups["M2"]),
            ("Module 3 · TradingStrategy_Backtesting", groups["M3"]),
        ],
        22,
    )
    appendix_slide(
        prs,
        "Modules 4–5 and top-level: every output file",
        "RL model/metrics/figures, volatility tables and diagnostics, plus the run-level summary and report index.",
        [
            ("Module 4 · Long-termBenefits", groups["M4"]),
            ("Module 5 · VolatilityModelingAndForecasting", groups["M5"]),
            ("Top level · reports/", top),
        ],
        23,
    )


def slide_closing(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    rect(slide, 0, 0, 0.12, 7.5, fill=TEAL, line=None)
    text(slide, 0.65, 0.55, 5.5, 0.28, "THANK YOU", size=10, color=TEAL_LIGHT, bold=True)
    text(slide, 0.65, 1.2, 9.5, 1.2, "Questions & discussion", size=36, color=WHITE, bold=True)
    text(slide, 0.65, 2.55, 5.7, 1.2, "The deck is generated from the report artifacts, so every chart and table can be traced back to reports/0–5.", size=13, color=RGBColor(0xCB, 0xD5, 0xE1), line=1.1)
    line(slide, 0.65, 3.95, 5.0, color=TEAL, thickness=2)
    text(slide, 0.65, 4.2, 5.5, 0.3, "REPRODUCE", size=9, color=TEAL_LIGHT, bold=True)
    text(slide, 0.65, 4.55, 5.6, 1.1, "uv sync\nuv run python main.py\n\nreports/run_summary.md", size=11, color=WHITE, font="Consolas", line=1.15)
    rect(slide, 7.0, 1.1, 5.7, 5.4, fill=NAVY_2, line=None, rounded=True)
    text(slide, 7.28, 1.35, 5.1, 0.3, "ONE-SLIDE TAKEAWAY", size=9, color=TEAL_LIGHT, bold=True)
    text(slide, 7.28, 1.8, 5.05, 1.7, "Risk control travels.\nPoint accuracy does not.", size=25, color=WHITE, bold=True, line=1.05)
    text(slide, 7.28, 3.75, 5.05, 1.7, "The strongest evidence is a volatility/trend overlay that cuts drawdown without claiming a new source of alpha. Direction and RL edges remain fragile.", size=10.2, color=RGBColor(0xCB, 0xD5, 0xE1), line=1.12)
    text(slide, 0.65, 7.16, 12.0, 0.2, "S&P 500 Multitask Analytics · Data Science Capstone · 2026", size=8, color=MUTED)
    return slide


# ---------------------------------------------------------------- build
def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "Reading the Market in Five Layers"
    prs.core_properties.subject = "S&P 500 Multitask Analytics — project overview"
    prs.core_properties.author = "S&P 500 Multitask Team"
    prs.core_properties.comments = "English project deck built from reports/0–5."
    slide_title(prs)
    slide_executive(prs)
    slide_dataset(prs)
    slide_m0_overview(prs)
    slide_m0_results(prs)
    slide_m1_overview(prs)
    slide_m1_metrics(prs)
    slide_m1_window(prs)
    slide_m2_overview(prs)
    slide_m2_results(prs)
    slide_m3_overview(prs)
    slide_m3_results(prs)
    slide_m3_robustness(prs)
    slide_m4_overview(prs)
    slide_m4_results(prs)
    slide_m5_overview(prs)
    slide_m5_accuracy(prs)
    slide_m5_backtest(prs)
    slide_synthesis(prs)
    slide_limitations(prs)
    slide_appendix(prs)
    slide_closing(prs)
    prs.save(OUTPUT)

    all_pngs = {p.relative_to(ROOT).as_posix() for p in REPORTS.rglob("*.png")}
    missing = all_pngs - USED_IMAGES
    if missing:
        raise RuntimeError(f"Unused report images: {sorted(missing)}")
    print(f"Saved {OUTPUT} with {len(prs.slides)} slides")
    print(f"Used {len(USED_IMAGES)} / {len(all_pngs)} report images")


if __name__ == "__main__":
    build()
