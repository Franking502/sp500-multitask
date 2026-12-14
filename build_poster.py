#!/usr/bin/env python3
"""Build a one-page A3 landscape project poster."""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(".")
REPORTS = ROOT / "reports"
OUT = REPORTS / "S&P500_Multitask_Poster.pptx"

NAVY = RGBColor(0x0B, 0x1F, 0x33)
NAVY2 = RGBColor(0x12, 0x2D, 0x45)
INK = RGBColor(0x1F, 0x29, 0x37)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LIGHT = RGBColor(0x99, 0xF6, 0xE4)
PALE = RGBColor(0xF7, 0xF9, 0xFC)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
AMBER = RGBColor(0xD9, 0x77, 0x06)
RED = RGBColor(0xB9, 0x1C, 0x1C)
FONT = "Arial"


def rect(slide, x, y, w, h, fill=CARD, line=LINE, rounded=True):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(0.8)
    shp.shadow.inherit = False
    return shp


def txt(slide, x, y, w, h, s, size=12, color=INK, bold=False, line=1.0, align=PP_ALIGN.LEFT, font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, part in enumerate(s.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = line; p.space_after = Pt(2)
        r = p.add_run(); r.text = part
        r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return box


def pill(slide, x, y, w, h, s, fill=TEAL, color=RGBColor(0xFF,0xFF,0xFF), size=8):
    rect(slide, x, y, w, h, fill=fill, line=None)
    txt(slide, x + 0.08, y + 0.03, w - 0.16, h - 0.06, s, size=size, color=color, bold=True, align=PP_ALIGN.CENTER)


def kpi(slide, x, y, w, h, value, label, note, accent=TEAL):
    rect(slide, x, y, w, h, fill=CARD, line=LINE)
    rect(slide, x, y, 0.07, h, fill=accent, line=None)
    txt(slide, x + 0.18, y + 0.10, w - 0.3, 0.38, value, size=20, color=NAVY, bold=True)
    txt(slide, x + 0.18, y + 0.48, w - 0.3, 0.22, label.upper(), size=7.2, color=MUTED, bold=True)
    txt(slide, x + 0.18, y + 0.69, w - 0.3, 0.30, note, size=7.2, color=SLATE)


def image_fit(slide, path, x, y, w, h, caption=None):
    path = Path(path)
    with Image.open(path) as im:
        iw, ih = im.width, im.height
    cap = 0.20 if caption else 0
    aw, ah = w - 0.10, h - 0.10 - cap
    sc = min(aw / iw, ah / ih)
    dw, dh = iw * sc, ih * sc
    dx, dy = x + 0.05 + (aw - dw) / 2, y + 0.05 + (ah - dh) / 2
    rect(slide, x, y, w, h, fill=CARD, line=LINE, rounded=False)
    slide.shapes.add_picture(str(path), Inches(dx), Inches(dy), Inches(dw), Inches(dh))
    if caption:
        txt(slide, x + 0.05, y + h - 0.19, w - 0.10, 0.16, caption, size=6.8, color=MUTED, align=PP_ALIGN.CENTER)


def build():
    prs = Presentation()
    # A3 landscape
    prs.slide_width = Inches(16.54)
    prs.slide_height = Inches(11.69)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = PALE

    # Header band
    rect(slide, 0, 0, 16.54, 1.55, fill=NAVY, line=None, rounded=False)
    rect(slide, 0, 0, 0.10, 11.69, fill=TEAL, line=None, rounded=False)
    txt(slide, 0.42, 0.18, 10.2, 0.28, "DATA SCIENCE CAPSTONE  ·  PROJECT POSTER", size=8.5, color=TEAL_LIGHT, bold=True)
    txt(slide, 0.42, 0.47, 10.8, 0.60, "Reading the Market in Five Layers", size=31, color=RGBColor(0xFF,0xFF,0xFF), bold=True)
    txt(slide, 0.42, 1.06, 10.8, 0.28, "An End-to-End S&P 500 Multitask Analytics Project  ·  1996–2026", size=10.5, color=RGBColor(0xCB,0xD5,0xE1))
    txt(slide, 11.30, 0.30, 4.8, 0.50, "Team S&P 500 Multitask", size=10, color=RGBColor(0xFF,0xFF,0xFF), bold=True, align=PP_ALIGN.RIGHT)
    txt(slide, 11.30, 0.56, 4.8, 0.65, "Fanjing Lin  ·  Junheng Su  ·  Zhitao Wang\nZongyi Lü  ·  Linying Li", size=7.5, color=RGBColor(0xCB,0xD5,0xE1), align=PP_ALIGN.RIGHT, line=1.1)

    # three columns
    X1, X2, X3 = 0.42, 5.77, 11.12
    W = 5.05

    # ---------------- left: problem / data / pipeline
    txt(slide, X1, 1.80, W, 0.28, "THE PROBLEM", size=9, color=TEAL, bold=True)
    txt(slide, X1, 2.08, W, 0.82,
        "Can one reproducible pipeline turn 30 years of S&P 500 data into useful forecasts, signals, and risk estimates — and does any model survive costs and out-of-sample testing?",
        size=9.2, color=INK, line=1.08)
    kpi(slide, X1, 3.00, 1.58, 1.02, "7,546", "sessions", "1996–2026")
    kpi(slide, X1 + 1.72, 3.00, 1.58, 1.02, "29", "features", "45 columns")
    kpi(slide, X1 + 3.44, 3.00, 1.58, 1.02, "5", "modules", "one contract")

    txt(slide, X1, 4.18, W, 0.25, "ONE SHARED PIPELINE", size=9, color=TEAL, bold=True)
    steps = ["DATA", "FEATURES", "FORECAST", "DIRECTION", "BACKTEST", "RL / VOL"]
    yy = 4.48
    for i, s in enumerate(steps):
        pill(slide, X1, yy, 1.55, 0.34, s, fill=(NAVY if i in (0,5) else CARD), color=(TEAL_LIGHT if i in (0,5) else NAVY), size=7)
        yy += 0.39
    txt(slide, X1 + 1.72, 4.48, 3.25, 2.15,
        "Data cleaning + EDA\n29 engineered features\nChronological 70/15/15 split\nPoint + direction + strategy\nRL allocation + GARCH volatility\nCosts, drawdown, turnover",
        size=8.2, color=SLATE, line=1.12)
    image_fit(slide, REPORTS / "0_DataPreprocessing" / "01_price_volume.png", X1, 6.70, W, 2.55, "S&P 500 close, 100-day MA, and volume")

    txt(slide, X1, 9.38, W, 0.25, "DATA DISCIPLINE", size=9, color=TEAL, bold=True)
    txt(slide, X1, 9.65, W, 0.95,
        "No shuffle. No future leakage. Features use only current and past data; scalers are fit on the training block; the test block is untouched until the final evaluation.",
        size=8.0, color=SLATE, line=1.08)

    # ---------------- middle: modules 1–3
    txt(slide, X2, 1.80, W, 0.28, "MODULES 1–3  ·  FORECAST → SIGNAL → BACKTEST", size=9, color=TEAL, bold=True)
    kpi(slide, X2, 2.12, 2.42, 1.05, "67.74", "LSTM 5-day MAE", "Naive 68.31 (−0.84%)")
    kpi(slide, X2 + 2.55, 2.12, 2.42, 1.05, "0.526", "best test AUC", "always-up 53.58%")
    kpi(slide, X2, 3.30, 2.42, 1.05, "1.029", "E Sharpe", "A 0.960 · D 0.954")
    kpi(slide, X2 + 2.55, 3.30, 2.42, 1.05, "−17.71%", "E max drawdown", "A −18.90%")
    txt(slide, X2, 4.50, W, 0.95,
        "LSTM wins on MAE but the margin is <3% and R² is inflated by price level. Direction is weak: the classifier mostly says “up”. The volatility-plus-trend rule E is the only strategy that improves return, Sharpe, drawdown, and Calmar together — but the edge is concentrated in 2024.",
        size=8.2, color=INK, line=1.08)
    image_fit(slide, REPORTS / "2_RiseFallForecast" / "figures" / "test_confusion_matrices.png", X2, 5.65, W, 2.00, "Test confusion matrices: high up-recall, low down-recall")

    txt(slide, X2, 7.88, W, 0.24, "WHY THE SIGNAL FAILS", size=9, color=TEAL, bold=True)
    txt(slide, X2, 8.14, W, 1.25,
        "With three features and a strong up-day base rate, the boundary collapses to the majority class. The models achieve 53–54% accuracy and test AUC 0.512–0.526, but down-class recall is only 0.05–0.07. Accuracy is not edge.",
        size=8.0, color=SLATE, line=1.08)
    txt(slide, X2, 9.55, W, 0.24, "STRATEGY RESULT", size=9, color=TEAL, bold=True)
    txt(slide, X2, 9.82, W, 0.9,
        "E: 15.94% CAGR · 15.55% vol · 1.029 Sharpe · −17.71% MDD\nB/C fail; D buys return with a −24.71% drawdown. At 4.5%/6% financing, E's excess disappears but the risk improvement survives.",
        size=8.0, color=SLATE, line=1.08)

    # ---------------- right: modules 4–5 / conclusion
    txt(slide, X3, 1.80, W, 0.28, "MODULES 4–5  ·  RL & VOLATILITY", size=9, color=TEAL, bold=True)
    kpi(slide, X3, 2.12, 2.42, 1.05, "425%", "Q-learning return", "Sharpe 3.775 · MDD −3.72%")
    kpi(slide, X3 + 2.55, 2.12, 2.42, 1.05, "12.84%", "PPO latest run", "Sharpe 0.316 · MDD −20.96%")
    kpi(slide, X3, 3.30, 2.42, 1.05, "11.96", "EGARCH h=1 RMSE", "RV20 12.50")
    kpi(slide, X3 + 2.55, 3.30, 2.42, 1.05, "6.41", "GJR h=10 RMSE", "EGARCH 6.45")
    txt(slide, X3, 4.50, W, 0.95,
        "Q-learning is a four-state regime bet, not a deployable policy. PPO is unstable across runs. EGARCH wins at one day; GJR wins at five and ten days. Volatility targeting cuts risk, but not Sharpe.",
        size=8.2, color=INK, line=1.08)
    image_fit(slide, REPORTS / "5_VolatilityModelingAndForecasting" / "01_conditional_volatility.png", X3, 5.65, W, 2.20, "Conditional volatility: forecasts vs realized")

    # conclusion band
    rect(slide, X3, 8.10, W, 1.55, fill=NAVY, line=None)
    txt(slide, X3 + 0.18, 8.24, W - 0.36, 0.25, "ONE-SLIDE TAKEAWAY", size=7.8, color=TEAL_LIGHT, bold=True)
    txt(slide, X3 + 0.18, 8.52, W - 0.36, 0.50, "Risk control travels.\nPoint accuracy does not.", size=17, color=RGBColor(0xFF,0xFF,0xFF), bold=True, line=1.0)
    txt(slide, X3 + 0.18, 9.20, W - 0.36, 0.32, "The deployable insight is a volatility/trend overlay — not a new alpha model.", size=7.6, color=RGBColor(0xCB,0xD5,0xE1), line=1.0)

    txt(slide, X3, 9.85, W, 0.24, "DATA & REPRODUCIBILITY", size=9, color=TEAL, bold=True)
    txt(slide, X3, 10.12, W, 0.95,
        "7,546 sessions · 29 features · 5,083 / 1,132 / 1,132 split\nPython 3.13 · uv · pandas · scikit-learn · PyTorch · arch\nAll outputs under reports/0–5; 4 figures, 10 tables, full appendix.",
        size=7.8, color=SLATE, line=1.1)

    # footer
    rect(slide, 0, 11.35, 16.54, 0.34, fill=NAVY, line=None, rounded=False)
    txt(slide, 0.42, 11.43, 11.0, 0.18, "S&P 500 Multitask  ·  Data Science Capstone  ·  14 December 2026", size=7, color=RGBColor(0xCB,0xD5,0xE1))
    txt(slide, 11.55, 11.43, 4.4, 0.18, "All results from the project report artifacts", size=7, color=RGBColor(0xCB,0xD5,0xE1), align=PP_ALIGN.RIGHT)

    prs.core_properties.title = "Reading the Market in Five Layers — Project Poster"
    prs.core_properties.author = "S&P 500 Multitask Team"
    prs.save(OUT)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    build()
