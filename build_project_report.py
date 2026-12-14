#!/usr/bin/env python3
"""Build the English S&P 500 Multitask project report (DOCX)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(".")
REPORTS = ROOT / "reports"
OUT = REPORTS / "S&P500_Multitask_Project_Report.docx"

NAVY = RGBColor(0x0B, 0x1F, 0x33)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
INK = RGBColor(0x1F, 0x29, 0x37)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = "F5F7FA"
HEADER_FILL = "0B1F33"
BODY_FONT = "Times New Roman"
HEAD_FONT = "Arial"
CONTENT_W = 16.6  # cm

fig_no = 0
tab_no = 0


# --------------------------------------------------------------------- helpers
def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{tag}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tc_pr.append(mar)


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def no_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def add_run(paragraph, text, *, bold=False, italic=False, size=10.5, color=INK, font=BODY_FONT, eastasia=False):
    run = paragraph.add_run(text)
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), font)
    rfonts.set(qn("w:hAnsi"), font)
    if eastasia:
        rfonts.set(qn("w:eastAsia"), "SimSun")
    return run


def body(text, *, space_after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first=False):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.widow_control = True
    add_run(p, text, size=10.5)
    return p


def bullet(text, *, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.03
    if bold_lead:
        add_run(p, bold_lead, bold=True, size=10.2)
    add_run(p, text, size=10.2)
    return p


def heading(text, level=1, *, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_heading(level=level)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(4)
    add_run(p, text, bold=True, size={1: 14, 2: 11.5, 3: 10.5}[level], color=NAVY, font=HEAD_FONT)
    # bottom rule for level 1
    if level == 1:
        p_pr = p._p.get_or_add_pPr()
        borders = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "3")
        bottom.set(qn("w:color"), "0F766E")
        borders.append(bottom)
        p_pr.append(borders)
    return p


def caption(text, *, kind="Figure", source=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_with_next = False
    prefix = f"{kind} {fig_no if kind == 'Figure' else tab_no}. "
    add_run(p, prefix, bold=True, size=8.8, color=NAVY)
    add_run(p, text, size=8.8, color=SLATE, italic=True)
    if source:
        add_run(p, "  Source: " + source, size=7.8, color=MUTED, italic=True)
    return p


def figure(path, text, *, width=15.4, source=None):
    global fig_no
    fig_no += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width))
    caption(text, kind="Figure", source=source)


def table_caption(text):
    global tab_no
    tab_no += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    add_run(p, f"Table {tab_no}. ", bold=True, size=9.0, color=NAVY)
    add_run(p, text, bold=False, size=9.0, color=SLATE, italic=True)


def table(headers, rows, widths, *, font=8.2, right_cols=(), source=None, first_col_bold=False, keep_together=False):
    global tab_no
    if source:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        add_run(p, "Source: " + source, size=7.4, color=MUTED, italic=True)
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    t.autofit = False
    t.allow_autofit = False
    total = sum(widths)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    hdr = t.rows[0]
    repeat_header(hdr)
    no_row_split(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEADER_FILL)
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i in right_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        add_run(p, h, bold=True, size=font, color=WHITE, font=HEAD_FONT)
    for r_idx, row in enumerate(rows):
        tr = t.add_row()
        no_row_split(tr)
        for i, value in enumerate(row):
            cell = tr.cells[i]
            cell.width = Cm(widths[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)
            if r_idx % 2 == 1:
                set_cell_shading(cell, LIGHT)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i in right_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 0.98
            add_run(
                p,
                str(value),
                bold=(first_col_bold and i == 0),
                size=font,
                color=INK,
                eastasia=True,
            )
    if source:
        # Source is printed before the table so it cannot be orphaned by a page break.
        pass
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    if keep_together:
        for row in t.rows[:-1]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    add_run(p, "Page ", size=8, color=MUTED)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "16")
    rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)
    add_run(p, " of ", size=8, color=MUTED)
    fld2 = OxmlElement("w:fldSimple")
    fld2.set(qn("w:instr"), "NUMPAGES")
    r2 = OxmlElement("w:r")
    rpr2 = OxmlElement("w:rPr")
    sz2 = OxmlElement("w:sz")
    sz2.set(qn("w:val"), "16")
    rpr2.append(sz2)
    r2.append(rpr2)
    t2 = OxmlElement("w:t")
    t2.text = "1"
    r2.append(t2)
    fld2.append(r2)
    p._p.append(fld2)


def add_header(section):
    header = section.header
    p = header.paragraphs[0]
    p.paragraph_format.tab_stops.add_tab_stop(Cm(CONTENT_W), alignment=2)  # right
    p.paragraph_format.space_after = Pt(0)
    add_run(p, "Reading the Market in Five Layers", size=8, color=NAVY, bold=True)
    add_run(p, "\tS&P 500 Multitask  ·  Project Report", size=8, color=MUTED)
    p_pr = p._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), "D7DEE7")
    borders.append(bottom)
    p_pr.append(borders)


# --------------------------------------------------------------------- document
doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(1.9)
section.bottom_margin = Cm(1.9)
section.left_margin = Cm(2.2)
section.right_margin = Cm(2.2)
section.header_distance = Cm(0.9)
section.footer_distance = Cm(0.9)
section.different_first_page_header_footer = True
add_header(section)
add_page_number_footer(section)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = BODY_FONT
normal.font.size = Pt(10.5)
normal.font.color.rgb = INK
normal.paragraph_format.line_spacing = 1.08
normal.paragraph_format.space_after = Pt(4)

doc.core_properties.title = "Reading the Market in Five Layers: An End-to-End S&P 500 Multitask Analytics Project"
doc.core_properties.author = "S&P 500 Multitask Team"
doc.core_properties.subject = "Project report"
doc.core_properties.keywords = "S&P 500; forecasting; classification; backtesting; reinforcement learning; GARCH; reproducibility"

# --------------------------------------------------------------------- cover
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
p.paragraph_format.space_after = Pt(0)
add_run(p, "DATA SCIENCE CAPSTONE  ·  PROJECT REPORT", size=9.5, color=TEAL, bold=True, font=HEAD_FONT)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(22)
p.paragraph_format.space_after = Pt(4)
p.paragraph_format.line_spacing = 0.92
add_run(p, "Reading the Market", size=31, color=NAVY, bold=True, font=HEAD_FONT)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(10)
p.paragraph_format.line_spacing = 0.92
add_run(p, "in Five Layers", size=31, color=NAVY, bold=True, font=HEAD_FONT)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(6)
add_run(p, "An End-to-End S&P 500 Multitask Analytics Project", size=14, color=SLATE, font=HEAD_FONT)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(14)
add_run(p, "From data engineering and exploratory analysis to forecasting, direction classification, cost-aware backtesting, reinforcement learning, and volatility modeling.", size=10.5, color=MUTED, italic=True)

# rule
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(14)
p_pr = p._p.get_or_add_pPr()
borders = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "12")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), "0F766E")
borders.append(bottom)
p_pr.append(borders)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
add_run(p, "TEAM", size=8.5, color=TEAL, bold=True, font=HEAD_FONT)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(8)
add_run(p, "S&P 500 Multitask", size=13, color=NAVY, bold=True, font=HEAD_FONT)

cover_members = [
    ("#1", "Fanjing Lin (林凡景)", "Modules 0 and 5"),
    ("#2", "Junheng Su (苏隽恒)", "Module 1"),
    ("#3", "Zhitao Wang (王志涛)", "Module 2"),
    ("#4", "Zongyi Lü (吕宗熠)", "Module 3"),
    ("#5", "Linying Li (李林瑛)", "Module 4"),
]

t = doc.add_table(rows=1, cols=3)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
t.autofit = False
for i, w in enumerate([1.6, 7.5, 7.5]):
    t.columns[i].width = Cm(w)
for i, h in enumerate(["#", "Member", "Primary module(s)"]):
    c = t.rows[0].cells[i]
    c.width = Cm([1.6, 7.5, 7.5][i])
    set_cell_shading(c, HEADER_FILL)
    set_cell_margins(c)
    c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    add_run(p, h, bold=True, size=9, color=WHITE)
for idx, (num, name, module) in enumerate(cover_members):
    row = t.add_row()
    for i, val in enumerate([num, name, module]):
        c = row.cells[i]
        c.width = Cm([1.6, 7.5, 7.5][i])
        set_cell_margins(c)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        if idx % 2 == 1:
            set_cell_shading(c, LIGHT)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        add_run(p, val, size=9.5, color=INK, eastasia=True)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(20)
p.paragraph_format.space_after = Pt(0)
add_run(p, "Course: ", size=9.5, color=MUTED, bold=True)
add_run(p, "Data Science Capstone", size=9.5, color=INK)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
add_run(p, "Date: ", size=9.5, color=MUTED, bold=True)
add_run(p, "14 December 2026", size=9.5, color=INK)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
add_run(p, "Workspace: ", size=9.5, color=MUTED, bold=True)
add_run(p, "sp500-multitask", size=9.5, color=INK)

doc.add_page_break()

# --------------------------------------------------------------------- abstract
heading("Abstract", 1)
body(
    "This report documents a reproducible, end-to-end study of almost thirty years of daily S&P 500 data. "
    "Starting from 7,547 raw observations, we build a leakage-free panel of 7,546 sessions and a 29-feature matrix, "
    "then use one shared data and feature contract for five analytical modules: 5- and 20-session point forecasting, "
    "next-day direction classification, cost-aware strategy backtesting, reinforcement learning for allocation, and "
    "GARCH-family volatility forecasting. The study combines statistical evaluation with economic evaluation: MAE, "
    "RMSE, R² and MAPE for point forecasts; accuracy, precision, recall, F1 and AUC for classification; CAGR, volatility, "
    "Sharpe, drawdown, Calmar and turnover for strategies; and RMSE, QLIKE and Diebold–Mariano tests for volatility. "
    "The main findings are deliberately mixed. LSTM is the best point forecaster but improves MAE over Naive by less than 3%. "
    "Directional classifiers have no stable edge beyond the always-up base rate. The volatility-plus-trend rule improves "
    "Sharpe and drawdown, but its excess return is concentrated in 2024. Q-learning produces an exceptional test result "
    "that is not robust, while PPO is unstable across runs. EGARCH is best at one day and GJR-GARCH at five and ten days; "
    "volatility targeting reduces risk but not Sharpe. The report also documents the methods that failed and why. "
    "The central contribution is not a new prediction algorithm, but a disciplined, integrated evaluation pipeline that "
    "separates statistical fit from economic value."
)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(4)
p.paragraph_format.space_after = Pt(10)
add_run(p, "Keywords: ", bold=True, size=9.5, color=NAVY)
add_run(p, "S&P 500; time-series forecasting; direction classification; backtesting; reinforcement learning; GARCH; reproducibility", size=9.5, italic=True)

heading("Contents", 2)
contents = [
    "1. Introduction",
    "2. Methods",
    "3. Results and Discussions",
    "4. Conclusion",
    "References",
    "Appendix: Team Contributions",
]
for item in contents:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(1)
    add_run(p, item, size=9.8, color=SLATE)

# --------------------------------------------------------------------- 1 intro
heading("1. Introduction", 1)
heading("1.1 Problem Statement and Background", 2)
body(
    "The S&P 500 is the most widely followed benchmark for U.S. large-cap equity risk. Its daily history is long enough "
    "to contain several distinct regimes: the dot-com boom and bust, the 2008 financial crisis, the 2020 pandemic shock, "
    "the 2022 inflation-driven drawdown, and the 2023–2026 recovery. For an investor, the practical questions are not "
    "only “where will the index close?” but also “what is the probability of an up day?”, “which position should I hold?”, "
    "and “how much risk am I taking?” These questions are related but not identical. A model can forecast the price level "
    "accurately and still fail to produce a useful trading rule after costs, and a strategy can produce a high return by "
    "taking hidden tail risk. This project treats those distinctions as the core of the problem."
)
body(
    "The academic literature is divided on how predictable equity returns are. Fama's efficient-market framework [1] "
    "implies that publicly available information should already be reflected in prices, while Lo and MacKinlay [2] show "
    "that returns are not a pure random walk and that some predictable structure exists. The practical question is "
    "therefore not whether predictability exists at all, but whether it is large, stable, and economically exploitable. "
    "The S&P 500 also exhibits volatility clustering and fat tails: large losses arrive in clusters, and the normal "
    "distribution underestimates the frequency of extreme moves. This makes risk modeling as important as point forecasting."
)
body(
    "The project addresses five research questions. RQ1: Can a direct multi-step model improve 5- and 20-session close "
    "forecasts over a Naive benchmark? RQ2: Can a small feature set classify the next-day direction better than an "
    "always-up baseline? RQ3: Do the resulting signals create economic value after transaction costs and financing? "
    "RQ4: Can reinforcement learning learn a robust allocation policy out of sample? RQ5: Do GARCH-family forecasts add "
    "value for volatility targeting? Across all five questions, the evaluation is chronological and deliberately "
    "conservative: training, validation, and test periods are strictly separated, and the test set is not used for tuning."
)
body(
    "The unit of analysis is the daily S&P 500 close from 14 November 1996 to 13 November 2026, a span of about 29.9 years "
    "and 7,546 clean trading sessions. The project is intentionally limited to one index and one daily frequency. That "
    "limitation keeps the scope tractable, but it also means that the conclusions are conditional on this market and this "
    "sample; they should not be generalized to other asset classes without further evidence."
)

heading("1.2 Motivation and Project Plan", 2)
body(
    "The motivation for the project is both methodological and practical. Methodologically, student projects often "
    "optimize a single metric on a single model and report only the best result. That approach hides the most important "
    "lesson: a model can be statistically accurate and economically useless. Practically, an investor needs a chain of "
    "decisions — data, features, forecast, signal, position, risk — and errors can enter at any link. We therefore built "
    "one shared pipeline rather than five disconnected notebooks. The same cleaned table and the same 29-feature matrix "
    "feed every module, and every module reports its out-of-sample result with the same discipline."
)
body(
    "The plan has six stages. First, clean the raw file and align it to a business-day calendar. Second, derive returns, "
    "drawdown, and technical features, and split the data chronologically into 70% training, 15% validation, and 15% test. "
    "Third, build a point-forecasting module for 5- and 20-session horizons. Fourth, build a direction classifier and "
    "convert its probabilities into trading signals. Fifth, evaluate the signals in a cost-aware backtest and compare "
    "them with Buy & Hold and volatility-target rules. Sixth, add a reinforcement-learning allocation policy and a "
    "GARCH-family volatility module, then synthesize the evidence. The entire pipeline is runnable from the project root, "
    "and its outputs are written under `reports/` for reproducibility."
)
body(
    "The project also has an explicit negative-results objective. If a method does not work, the report should say so and "
    "show the metric that led to that conclusion. This is important in finance, where backtest overfitting and selective "
    "reporting are common [15]. The report therefore includes failed classifiers, rejected strategy variants, unstable "
    "PPO runs, and a volatility model that wins only at short horizons."
)

heading("1.3 Related Work", 2)
body(
    "The first relevant strand is the efficient-market and predictability literature. Fama [1] formalized the idea that "
    "prices incorporate available information, which makes systematic excess returns difficult to sustain. Lo and "
    "MacKinlay [2] rejected the pure random-walk specification using variance-ratio tests, showing that returns can have "
    "predictable components even in a broadly efficient market. This tension motivates a modest, evidence-based approach: "
    "test whether a model beats a strong naive baseline, rather than assuming that any positive R² implies a tradable edge."
)
body(
    "The second strand is machine learning for asset prices. Gu, Kelly, and Xiu [3] show that flexible machine-learning "
    "models can improve cross-sectional return prediction relative to linear benchmarks, but their setting is a large "
    "cross-section of stocks, not a single index time series. Fischer and Krauss [4] apply LSTM networks to financial "
    "market prediction and report improvements over conventional models, while also emphasizing the difficulty of "
    "out-of-sample stability. XGBoost [5] and random forests [7] are strong tabular learners that can capture nonlinear "
    "interactions without requiring a sequence model; LSTM [6] adds a memory mechanism for sequential dependence. Our "
    "design uses XGBoost and LSTM as complementary inductive biases and keeps a Naive benchmark to prevent overstating "
    "the value of complexity."
)
body(
    "The third strand concerns direction classification. Direction is a binary problem with a strong class imbalance in "
    "equity data: up days are more frequent than down days in the long run. Accuracy alone is therefore misleading. A "
    "model that always predicts “up” can achieve roughly 54% accuracy on the test period without learning anything. "
    "Precision, recall, F1, and ROC AUC are more informative, and the always-up baseline should be reported explicitly. "
    "This is why the classification module uses the base rate as a first-class benchmark rather than a footnote."
)
body(
    "The fourth strand is backtesting and overfitting. Bailey et al. [15] show that repeated backtests can produce "
    "apparently excellent strategies even when the underlying signal is weak, because the researcher implicitly searches "
    "over many specifications. Transaction costs, financing costs, and the distinction between signal-level and "
    "executable returns are essential. The Sharpe ratio [17] is a convenient summary, but it is not sufficient on its own; "
    "drawdown, Calmar, turnover, and cost sensitivity are also reported here."
)
body(
    "The fifth strand is reinforcement learning for trading. Q-learning [14] provides a simple, interpretable discrete "
    "policy, while PPO [13] is a policy-gradient method designed for stable updates in high-dimensional action spaces. "
    "Moody and Saffell [16] demonstrate direct reinforcement learning for trading, but the literature also documents "
    "severe overfitting and regime dependence. Our experiment therefore compares a deliberately simple Q-table with a "
    "deep PPO policy and a Buy & Hold benchmark, and it reports the run-to-run variance instead of a single lucky seed."
)
body(
    "The sixth strand is volatility modeling. GARCH [8] captures volatility clustering; EGARCH [9] allows asymmetric "
    "shocks and models log variance; GJR-GARCH [10] adds an explicit leverage threshold. Forecast evaluation should use "
    "a loss that is robust to noisy volatility proxies, such as QLIKE [11], and should test differences with the "
    "Diebold–Mariano procedure [12]. These methods are the basis of Module 5, which asks whether a better variance "
    "forecast improves a volatility-target portfolio."
)
body(
    "The gap addressed by this project is integration and honesty rather than a new estimator. Most studies examine one "
    "of these questions in isolation. Here, the same 29-feature panel and the same chronological split feed forecasting, "
    "classification, backtesting, RL, and volatility models; the same test period is used for the final comparison; and "
    "the negative results are reported with the same detail as the positive ones. This makes the project useful as a "
    "reproducible teaching case and as a template for evaluating financial machine-learning claims."
)

heading("1.4 Contributions and Innovations", 2)
bullet("a single, leakage-free data and feature contract that feeds all five modules, with 29 engineered features and explicit warm-up handling.", bold_lead="Unified pipeline: ")
bullet("a Naive point forecast, an always-up direction baseline, a Buy & Hold strategy, and an RV20 volatility baseline, so that every complex model is judged against a strong simple alternative.", bold_lead="Strong baselines: ")
bullet("a cost-aware backtest with 10 bps per side, 3% financing, volatility targeting, trend caps, and year-by-year and drawdown-window diagnostics, rather than a return-only backtest.", bold_lead="Economic evaluation: ")
bullet("documented failures of direction classifiers, the long/short and leverage strategies, PPO, and EGARCH at longer horizons, with the metrics and reasoning behind each rejection.", bold_lead="Negative results: ")
bullet("a fully reproducible CPU pipeline with a single command, versioned feature definitions, saved models, and an artifact inventory; runtime is reported and the main computational bottleneck is identified.", bold_lead="Reproducibility: ")
body(
    "The innovation is therefore not a new neural architecture. It is the combination of a shared feature contract, "
    "strict temporal evaluation, cost-aware comparison, and an explicit account of what did not work. That combination is "
    "what allows the project to make a credible claim about the limits of prediction on a single index."
)

# --------------------------------------------------------------------- 2 methods
heading("2. Methods", 1)
heading("2.1 Data Acquisition and Cleaning", 2)
body(
    "The raw input is a daily S&P 500 OHLCV file with 7,547 rows. We do not call an external API at run time; the file is "
    "the single source of truth. The raw sample runs from 14 November 1996 to 13 November 2026. The cleaning stage removes "
    "duplicate dates, validates that prices are positive, enforces `High ≥ max(Open, Close)` and `Low ≤ min(Open, Close)`, "
    "and drops zero-volume sessions. It then aligns the series to a business-day calendar. A gap of up to four business "
    "days is treated as a market holiday and kept as a non-trading day; a longer gap is treated as a data dropout and is "
    "forward-filled from past values with an `is_filled` flag. In the delivered data, the cleaned table has 7,546 sessions, "
    "one zero-volume row is removed, and 281 holiday gaps are preserved."
)
body(
    "The cleaned table adds eight derived columns: simple return, log return, cumulative log return, dollar volume, "
    "intraday range, gap, running maximum, and drawdown. The split is strictly chronological: 70% training, 15% validation, "
    "and 15% test, with no shuffling and explicit checks that the three blocks do not overlap. On the 7,546 clean rows this "
    "gives 5,282 / 1,132 / 1,132. The feature matrix then removes the first 199 rows (the 200-day moving-average warm-up), "
    "all from the training block, giving 5,083 / 1,132 / 1,132. Table 1 summarizes the partitions."
)
table_caption("Chronological data partitions. The 199-row warm-up is removed only from the training block.")
table(
    ["Layer", "Train", "Validation", "Test", "Period / note"],
    [
        ["Clean panel", "5,282", "1,132", "1,132", "1996-11-14 → 2026-11-13"],
        ["Feature matrix", "5,083", "1,132", "1,132", "1997-08-29 → 2026-11-13"],
        ["Share", "70%", "15%", "15%", "chronological; no shuffle"],
    ],
    [3.4, 2.5, 2.6, 2.2, 5.9],
    right_cols=(1, 2, 3),
    source="`data/processed/sp500_clean.csv` and `sp500_features.csv`.",
)

heading("2.2 Feature Engineering", 2)
body(
    "The feature builder is implemented as a `FeatureEngineer` class and a `build_features()` wrapper. It accepts the "
    "cleaned OHLCV table and returns a wide table containing the raw prices, derived columns, quality flags, and 29 "
    "technical features. All rolling and exponentially weighted calculations are trailing: no centered window is used, "
    "and every lag is a positive `shift(k)`. The final matrix has 45 columns including the date index: five OHLCV columns, "
    "eight derived columns, two flags (`is_filled` and `segment`), and 29 engineered features. Table 2 lists the feature "
    "families and formulas."
)
table_caption("The 29 engineered features. All windows use information available at or before the signal date.")
table(
    ["Family", "Feature(s)", "Definition / window", "Purpose"],
    [
        ["Trend", "ma_5, 10, 20, 50, 200", "rolling mean of Close; min_periods = window", "multi-scale trend"],
        ["Trend", "ma_ratio_*", "Close / MA − 1", "scale-free price location"],
        ["Trend", "ema_12, ema_26", "EWMA, span 12/26, adjust=False", "responsive trend"],
        ["Momentum", "rsi_14", "Wilder-style RSI, α = 1/14", "overbought / oversold"],
        ["Momentum", "macd, macd_signal, macd_hist", "EMA12 − EMA26; EMA9 signal; histogram", "trend acceleration"],
        ["Volatility", "bb_mid/upper/lower_20, bb_pctb_20, bb_width_20", "20-day SMA ± 2σ; %B; width", "band position and width"],
        ["Risk", "vol_21_ann, vol_63_ann", "log-return std (ddof=1) × √252", "short/medium risk"],
        ["Returns", "log_ret_lag_1 … 5", "log return shifted by 1–5 days", "short-memory dynamics"],
        ["Range", "atr_14", "max(H−L, |H−C₋₁|, |L−C₋₁|), Wilder smoothing", "tradable range"],
    ],
    [2.2, 4.4, 6.6, 3.4],
    font=7.8,
    source="`src/0_DataPreprocessing/DataDescription.py`.",
)
body(
    "The formulas follow standard definitions. The moving average is `MA_t = mean(Close_{t-w+1..t})`; the ratio is "
    "`Close_t / MA_t − 1`. RSI uses the Wilder smoothing approximation with `α = 1/14`. MACD is the difference between "
    "the 12- and 26-day EMAs; its signal line is a 9-day EMA of MACD, and the histogram is MACD minus signal. Bollinger "
    "bands use a 20-day SMA and two rolling standard deviations (`ddof=0`); `%B` locates the close inside the band and "
    "the width is `(upper − lower) / mid`. Volatility is the standard deviation of log returns over 21 or 63 days, "
    "annualized by √252. ATR uses the maximum of the high–low range and the two gap terms, smoothed with `α = 1/14`."
)
body(
    "After construction, `build(dropna=True)` removes rows with any missing indicator. This is why the feature matrix "
    "starts on 29 August 1997 rather than 14 November 1996. The warm-up rows are not imputed because doing so would "
    "introduce artificial values into the most trend-sensitive features. The `segment` column is carried through for "
    "downstream splitting, but it is never used as a model input. The feature table is the shared interface: every module "
    "selects a subset rather than recomputing indicators from raw prices."
)
body(
    "The selection is deliberately task-specific. Module 1 uses ten features: `ma_ratio_5`, `ma_ratio_20`, `rsi_14`, "
    "`bb_pctb_20`, `vol_21_ann`, and `log_ret_lag_1` through `log_ret_lag_5`. Module 2 uses only three: "
    "`log_ret_lag_1`, `ma_ratio_20`, and `vol_21_ann`. Module 4 uses five: `log_ret`, `ma_ratio_20`, `rsi_14`, "
    "`macd_hist`, and `vol_21_ann`. Module 5 uses the log-return series directly and does not consume the 29-feature "
    "matrix. Module 3 does not train on features; it consumes the Module 2 signal file and derives 40-day volatility and "
    "the 200-day moving average from the price series."
)

heading("2.3 Point Forecasting (Module 1)", 2)
body(
    "Module 1 predicts the closing index level 5 or 20 trading sessions ahead. The target is the change from the cutoff "
    "close to each future close, and the predicted path is added back to the cutoff level. Three methods are compared. "
    "Naive carries the last close forward for every step. XGBoost fits one regression model per step (5 or 20 models) "
    "with 100 trees, maximum depth 2, learning rate 0.03, and the `reg:absoluteerror` objective. LSTM reads the most recent "
    "30 rows × 10 features, passes them through a 16-unit LSTM layer, and outputs the entire horizon in one forward pass. "
    "It is trained for 25 epochs with batch size 128, Adam at 0.003, and L1 loss; the target is divided by 100 for "
    "numerical stability and multiplied back at prediction time."
)
body(
    "The evaluation protocol respects the time order. The 5-day experiment fits the model on the training block and keeps "
    "it fixed while rolling the cutoff through validation and test. The 20-day experiment refits on expanding history at "
    "each cutoff, because a 20-step-ahead model needs a longer history and because the later cutoffs are closer to the "
    "test regime. In both cases, every input row is at or before the cutoff and every target row is after it. Windows are "
    "non-overlapping in their target dates, and a window is included only if the input and target sessions are contiguous "
    "on the NYSE calendar. The test set has 219 valid 5-day windows and 54 valid 20-day windows."
)
body(
    "The primary metrics are MAE, RMSE, R², and MAPE. MAE is the main criterion because it is in index points and is easy "
    "to interpret; RMSE gives more weight to large errors; R² measures fit to the price level and is therefore inflated "
    "when prices are high; MAPE normalizes the error by the price level. A model is considered useful only if it improves "
    "MAE and MAPE over Naive, not merely if it has a high R²."
)

heading("2.4 Direction Classification (Module 2)", 2)
body(
    "Module 2 asks whether the next close will be higher than the current close. The label is 1 for an up day and 0 for "
    "a flat or down day; the last row of each chronological segment is dropped because its target lies outside the "
    "segment. The feature set is deliberately small: the lagged log return (`log_ret_lag_1`), the deviation from the "
    "20-day moving average (`ma_ratio_20`), and 21-day annualized volatility (`vol_21_ann`). These three variables "
    "represent short-term direction, price location, and risk without giving the classifier hundreds of correlated inputs."
)
body(
    "Four models are compared: an always-up baseline, logistic regression with a standard scaler, a random forest, and "
    "XGBoost. The baseline is essential: it shows what accuracy is achievable without any signal. The three learned models "
    "use the same training rows and the same three features. The model with the highest validation ROC AUC is selected, "
    "frozen, and applied to the test period; the test set is not used to choose the model or the threshold. Evaluation "
    "uses accuracy, precision, recall, F1, and ROC AUC, and the per-class report is retained because the classes are "
    "imbalanced. The fitted scaler and classifier are saved together so that the signal file can be reproduced."
)

heading("2.5 Cost-Aware Backtesting (Module 3)", 2)
body(
    "Module 3 converts the test-period direction signals into five position rules. A is Buy & Hold. B is long when the "
    "signal is 1 and flat when it is 0. C is long when the signal is 1 and short when it is 0. D is a volatility-target "
    "rule: weight = min(20% / 40-day annualized volatility, 1.75), with a 0.30 buffer. E uses the same volatility rule but "
    "caps leverage at 1.4 when the close is above its 200-day moving average and at 0.5 when it is below. D and E differ "
    "only in the trend cap, so their difference isolates the value of the trend overlay."
)
body(
    "The accounting is explicit. A position is set at the close of day t and earns the return from t to t+1. One-way "
    "transaction cost is 10 bps of the absolute position change; financing costs 3% per year on the leveraged part only. "
    "The evaluation window is 11 May 2022 to 13 November 2026, 1,133 trading days. Two days without a signal are treated "
    "as flat, which affects only B and C. Reported metrics are CAGR, annualized volatility, Sharpe, maximum drawdown, "
    "Calmar, average position, number of trades, turnover, and annual cost drag. The backtest is signal-level rather than "
    "execution-level: it assumes full execution at the close and does not model bid–ask spread, slippage, or futures roll."
)

heading("2.6 Reinforcement Learning (Module 4)", 2)
body(
    "Module 4 treats allocation as a sequential decision problem. The environment state is the last 10 days of five "
    "standardized features plus the current position, giving 51 dimensions. The action space is three target weights: "
    "0.0, 0.5, and 1.0. The reward is the net portfolio return after a 10 bps transaction cost: `r_t = a_t · ret_t − "
    "|a_t − a_{t−1}| · 0.001`. The benchmark is Buy & Hold with the same cost."
)
body(
    "Two agents are trained. Tabular Q-learning discretizes the market into four states — above/below the 20-day moving "
    "average, and above/below the training-median volatility — and learns a Q-table over the two actions (flat or fully "
    "invested) for 30 epochs. PPO uses an MLP policy with two 128-unit hidden layers, 100,000 steps, and early stopping "
    "every 20,000 steps on validation Sharpe. Features are standardized with training-set statistics only and clipped to "
    "[-5, 5]. A preliminary DQN variant was also explored; its validation Sharpe was unstable, so PPO was retained as the "
    "deep-RL candidate. The test set is untouched until the final comparison."
)

heading("2.7 Volatility Modeling (Module 5)", 2)
body(
    "Module 5 models conditional variance rather than price direction. Three GARCH-family models are fitted to daily log "
    "returns: GARCH(1,1) as a symmetric baseline, EGARCH(1,1) for asymmetric shocks and log variance, and GJR-GARCH(1,1) "
    "for an explicit leverage threshold. A 20-day realized volatility (RV20) is the naive benchmark. The models produce "
    "1-, 5-, and 10-day-ahead forecasts and are re-estimated every 20 days. The data are split chronologically into 5,567 "
    "training sessions, 757 validation sessions, and 1,221 test sessions."
)
body(
    "Forecasts are evaluated with RMSE, MAE, QLIKE, and the Mincer–Zarnowitz regression. QLIKE is important because "
    "volatility is latent and because it penalizes under-forecasting more heavily than over-forecasting [11]. Differences "
    "from GARCH are tested with Diebold–Mariano [12]. The economic use case is a volatility-target portfolio: weight = "
    "min(15% / forecast volatility, 1.0), with 10 bps one-way cost and 3% financing. This isolates the value of the "
    "variance forecast from the value of the direction signal."
)

heading("2.8 Methods Explored and Rejected", 2)
body(
    "Several methods were tried and rejected. Reporting them is part of the contribution because it prevents the final "
    "pipeline from looking cleaner than the research process."
)
bullet(
    "Logistic regression, random forest, and XGBoost all failed to beat the always-up baseline on test AUC. The best test "
    "AUC was 0.5255 (random forest), and the selected logistic model had 0.5125; validation AUC was 0.5009. The models "
    "mostly learned to predict “up”, with high up-class recall but very low down-class recall. With only three features "
    "and a low signal-to-noise ratio, nonlinearity did not create a stable edge.",
    bold_lead="Direction classifiers: ",
)
bullet(
    "The long/short rule C reduced CAGR to 12.86% and Sharpe to 0.813, with the same −18.90% drawdown as Buy & Hold. The "
    "volatility-target rule D raised CAGR to 18.47% but increased drawdown to −24.71% and lowered Sharpe to 0.954, below "
    "Buy & Hold's 0.960. Leverage bought return, not risk-adjusted return. Both variants were rejected in favor of E, the "
    "volatility-plus-trend rule.",
    bold_lead="Strategy variants B, C, and D: ",
)
bullet(
    "PPO's latest test run returned 12.84% with Sharpe 0.316 and a −20.96% drawdown, far below Buy & Hold. Across observed "
    "runs the same setup ranged from roughly −7% to +43%, so the result is a draw from a high-variance distribution, not a "
    "stable estimate. The policy overfits the training regime and does not generalize.",
    bold_lead="PPO: ",
)
bullet(
    "Q-learning returned 425.44% with Sharpe 3.775 and a −3.72% drawdown. This is an outlier, not a deployable result: the "
    "agent uses only four trend/volatility states, and the test window contains exactly the kind of drawdowns that reward a "
    "simple defensive rule. It is reported as a warning about regime dependence, not as evidence of a general policy.",
    bold_lead="Q-learning: ",
)
bullet(
    "A preliminary DQN experiment produced a validation Sharpe curve that failed to converge — it fell below −0.2 around "
    "12,500 steps and never stabilised — so the implementation was discarded before the final comparison. PPO was chosen "
    "as the deep-RL candidate because it supports a stable policy update, but PPO itself did not survive the out-of-sample "
    "test.",
    bold_lead="DQN: ",
)
bullet(
    "EGARCH is best at one day but not at five or ten days: its test QLIKE at h=10 is 0.450, versus 0.251 for GJR-GARCH. "
    "The model's log-variance specification is useful for short-horizon asymmetry, but the multi-step simulation adds "
    "error and the ranking is loss-dependent.",
    bold_lead="EGARCH at longer horizons: ",
)
bullet(
    "The 20-day LSTM improves MAE over Naive by only 2.17% (116.97 vs 119.56 points) and MAPE by 0.045 pp. The direction "
    "of the improvement is consistent, but the economic magnitude is small. This is why the report treats point "
    "forecasting as a statistical result, not a trading strategy.",
    bold_lead="20-day point forecasting: ",
)

# --------------------------------------------------------------------- 3 results
heading("3. Results and Discussions", 1)
heading("3.1 Data and Exploratory Analysis", 2)
body(
    "The cleaned sample contains 7,546 sessions over 29.9 years. The full-sample CAGR is 8.09%, annualized volatility is "
    "19.18%, and the Sharpe ratio is 0.406; Sortino is 0.51. The maximum drawdown is −56.78%, with the trough on 9 March "
    "2009, and the longest underwater period is 1,802 trading days. The up-day ratio is 53.66%, skewness is −0.36, and "
    "excess kurtosis is 10.05. Daily VaR at 95% is −1.84% and CVaR is −2.92%. The best year is 1997 (+31.0%) and the worst "
    "is 2008 (−38.5%)."
)
figure(
    REPORTS / "0_DataPreprocessing" / "01_price_volume.png",
    "S&P 500 close, 100-day moving average, and monthly volume, 1996–2026. The log scale makes the long-run climb visible; the lower panel shows that volume spikes cluster around stress periods.",
    width=15.0,
    source="`reports/0_DataPreprocessing/01_price_volume.png`.",
)
body(
    "The price chart shows a long upward trend interrupted by deep drawdowns. The return distribution is not normal: the "
    "left tail is heavier than the right, and extreme days occur more often than a Gaussian model would predict. The "
    "rolling volatility chart shows persistence — high-volatility periods cluster, and quiet periods are followed by "
    "sudden spikes. The annual heatmap confirms that 2008 was an outlier, while the drawdown chart shows that the index "
    "took years to recover. These facts motivate the risk-aware design of Modules 3 and 5. A model that only maximizes "
    "average return would miss the central risk of the data."
)

heading("3.2 Point Forecasting", 2)
body(
    "Table 3 reports the test results for both horizons. The LSTM has the lowest MAE at both horizons: 67.74 versus "
    "68.31 for Naive at 5 days, and 116.97 versus 119.56 at 20 days. The relative improvements are 0.84% and 2.17%, "
    "respectively. XGBoost sits between Naive and LSTM at 5 days and is slightly better than Naive at 20 days. The "
    "validation MAE ordering is the same: at 5 days, Naive 45.05, XGBoost 44.80, LSTM 44.46; at 20 days, 74.81, 72.95, "
    "and 72.26."
)
table_caption("Point-forecast test performance. MAE and RMSE are in index points; MAPE is a percentage.")
table(
    ["Horizon", "Model", "MAE", "RMSE", "R²", "MAPE"],
    [
        ["5-day", "Naive", "68.31", "95.75", "0.9941", "1.300%"],
        ["5-day", "XGBoost", "68.01", "95.47", "0.9941", "1.295%"],
        ["5-day", "LSTM", "67.74", "95.39", "0.9941", "1.291%"],
        ["20-day", "Naive", "119.56", "158.67", "0.9835", "2.282%"],
        ["20-day", "XGBoost", "117.62", "157.41", "0.9837", "2.248%"],
        ["20-day", "LSTM", "116.97", "156.89", "0.9839", "2.237%"],
    ],
    [2.2, 3.1, 2.6, 2.6, 2.6, 3.1],
    right_cols=(2, 3, 4, 5),
    source="`reports/1_TimeSerialAnalyze/metrics/5_test.json` and `20_test.json`.",
)
body(
    "The high R² values (about 0.994 and 0.984) are not evidence of a highly skilled model. They mostly reflect the fact "
    "that the S&P 500 level is persistent and that the cutoff close is already close to the future close. A naive model "
    "that carries the last price forward also achieves R² above 0.98. The decision-relevant metrics are MAE and MAPE, and "
    "they show a small but consistent LSTM advantage. The 5-day forecast window for 16–20 November 2026 is nearly flat: "
    "7,564.23, 7,559.15, 7,564.55, 7,568.79, and 7,567.23. The path is plausible, but the error bars are large relative to "
    "the expected move, so it should not be read as a precise market call."
)
body(
    "The 20-day experiment is harder: MAE roughly doubles, and the percent error rises from about 1.3% to 2.24%. The "
    "ranking survives, but the economic value does not. A 117-point MAE on an index near 7,500 is about 1.6% of the level, "
    "which is larger than many realistic trading edges. This is the first clear example of the report's central theme: "
    "statistical improvement over a baseline can be real and still too small to trade."
)

heading("3.3 Direction Classification", 2)
body(
    "Table 4 reports validation and test performance. The always-up baseline already achieves 53.58% test accuracy. "
    "Logistic regression matches that accuracy, and random forest reaches 54.38%; XGBoost is slightly worse at 53.23%. "
    "The best test AUC is 0.5255 for random forest, followed by 0.5142 for XGBoost and 0.5125 for logistic regression. "
    "On validation, logistic regression has the highest AUC (0.5009) and is therefore selected for the signal file, even "
    "though random forest has a slightly higher test AUC. This is the correct protocol: selection is based on validation, "
    "not on the test result."
)
table_caption("Direction-classification performance. The baseline predicts “up” on every day.")
table(
    ["Model", "Val acc.", "Val AUC", "Test acc.", "Test F1", "Test AUC"],
    [
        ["Always up", "55.26%", "0.500", "53.58%", "0.698", "0.500"],
        ["Logistic", "55.44%", "0.501", "53.58%", "0.688", "0.512"],
        ["Random forest", "55.88%", "0.500", "54.38%", "0.691", "0.526"],
        ["XGBoost", "54.82%", "0.500", "53.23%", "0.679", "0.514"],
    ],
    [3.2, 2.7, 2.6, 2.7, 2.6, 2.7],
    right_cols=(1, 2, 3, 4, 5),
    source="`reports/2_RiseFallForecast/metrics/validation_metrics.csv` and `test_metrics.csv`.",
)
figure(
    REPORTS / "2_RiseFallForecast" / "figures" / "test_confusion_matrices.png",
    "Test confusion matrices for logistic regression, random forest, and XGBoost. The models capture most up days but miss most down days.",
    width=15.0,
    source="`reports/2_RiseFallForecast/figures/test_confusion_matrices.png`.",
)
body(
    "The confusion matrices explain why accuracy is misleading. For the selected logistic model, down/flat precision is "
    "0.50 and recall is only 0.05; up precision is 0.54 and recall is 0.96. In other words, the model almost always says "
    "“up”, and it is right about the majority class but nearly blind to declines. The signal file contains 1,131 test "
    "signals, of which 95.4% are up predictions. This is not a useful standalone market-timing signal. It is, at best, a "
    "weak filter that must be combined with a risk overlay."
)
body(
    "The failure has a clear explanation. The features are available at the close, but the next-day direction is dominated "
    "by noise. With three features and a class imbalance, the learned decision boundary collapses toward the majority "
    "class. More flexible models do not solve the problem; they simply fit slightly different versions of the same "
    "always-up tendency. The result is consistent with the weak-form efficiency literature [1], [2]: any directional edge "
    "is small and unstable at the daily horizon."
)

heading("3.4 Cost-Aware Backtesting", 2)
body(
    "Table 5 reports the five strategies over 1,133 test days. Buy & Hold (A) earns 15.61% CAGR with 16.54% volatility, "
    "a 0.960 Sharpe, and a −18.90% maximum drawdown. The long/flat signal (B) earns 14.27% and the long/short signal (C) "
    "earns 12.86%; both have the same −18.90% drawdown as A, because the signal never provides a sustained down-side "
    "exposure during the 2025 drawdown. The volatility-target rule (D) earns the highest CAGR, 18.47%, but its volatility "
    "rises to 19.84%, its drawdown deepens to −24.71%, and its Sharpe is 0.954, slightly below A. Leverage is not free."
)
table_caption("Strategy performance over the test period. Costs are 10 bps per side and financing is 3% per year.")
table(
    ["Strategy", "CAGR", "Vol", "Sharpe", "Max DD", "Calmar", "Avg pos", "Trades"],
    [
        ["A  Buy & Hold", "15.61%", "16.54%", "0.960", "−18.90%", "0.826", "1.00", "1"],
        ["B  Long / flat", "14.27%", "16.31%", "0.900", "−18.90%", "0.755", "0.95", "18"],
        ["C  Long / short", "12.86%", "16.56%", "0.813", "−18.90%", "0.680", "0.90", "36"],
        ["D  Vol target", "18.47%", "19.84%", "0.954", "−24.71%", "0.747", "1.33", "10"],
        ["E  Vol + trend", "15.94%", "15.55%", "1.029", "−17.71%", "0.900", "1.11", "21"],
    ],
    [3.6, 2.0, 1.9, 1.9, 2.1, 1.9, 1.8, 1.4],
    right_cols=(1, 2, 3, 4, 5, 6, 7),
    source="`reports/3_TradingStrategy_Backtesting/metrics/test_metrics.json`.",
    keep_together=True,
)
body(
    "E is the only rule that improves return, Sharpe, drawdown, and Calmar together: 15.94% CAGR, 1.029 Sharpe, "
    "−17.71% drawdown, and 0.900 Calmar. The improvement over A is modest — +0.33 pp CAGR, +0.070 Sharpe, and +1.19 pp "
    "drawdown. The economic result is concentrated in 2024, when E gains about 7.5 pp over A; in 2023, 2025, and 2026, E "
    "lags by roughly 3.6, 3.1, and 1.0 pp. Excluding 2024, A returns 55.1% cumulatively while E returns 48.2%, so E lags by "
    "about 7 pp. The risk improvement is real, but the return edge is not robust."
)
body(
    "The 2025 drawdown window is the cleanest diagnostic. From 19 February to 7 April 2025, the index falls 18.98%. A, B, "
    "and C lose the same amount because their positions are effectively full. D averages 1.33× exposure and loses 24.83%. "
    "E cuts its cap to 0.5 when the index is below its 200-day moving average, averages 0.88×, and loses 17.82%. The trend "
    "overlay improves the drawdown by 7.00 pp relative to D, at the cost of about 2.53 pp of CAGR. This is the clearest "
    "piece of evidence that risk management, rather than signal precision, is the source of value."
)
body(
    "Financing costs weaken the return advantage. At 4.5%, E's excess over A is −0.05 pp; at 6%, it is −0.43 pp. The "
    "drawdown improvement and the Sharpe advantage survive both higher rates, which supports the interpretation that E "
    "is changing the risk structure rather than generating alpha. The strategy is a risk overlay, not a standalone alpha "
    "engine."
)

heading("3.5 Reinforcement Learning", 2)
body(
    "Table 6 reports the latest test run. PPO returns 12.84% with Sharpe 0.316 and a −20.96% drawdown. Q-learning returns "
    "425.44% with Sharpe 3.775 and a −3.72% drawdown. Buy & Hold returns 92.44% with Sharpe 0.979 and a −18.90% drawdown. "
    "The Q-learning number is spectacular, but it is not a credible general policy: the agent has only four states, and "
    "the test period contains several sharp drawdowns that a simple defensive rule can avoid. It is a regime bet, not "
    "evidence that RL has learned a robust allocation rule."
)
table_caption("Reinforcement-learning test performance. The PPO value is the latest run; PPO is stochastic across runs.")
table(
    ["Strategy", "Cumulative return", "Sharpe", "Max drawdown"],
    [["PPO", "12.84%", "0.316", "−20.96%"], ["Q-learning", "425.44%", "3.775", "−3.72%"], ["Buy & Hold", "92.44%", "0.979", "−18.90%"]],
    [4.2, 4.8, 3.4, 4.2],
    right_cols=(1, 2, 3),
    source="`reports/4_Long-termBenefits/test_metrics.csv`.",
)
figure(
    REPORTS / "4_Long-termBenefits" / "long_term_comparison.png",
    "Test-set net value for PPO, Q-learning, and Buy & Hold. Q-learning is an outlier; PPO is far below the market benchmark in this run.",
    width=15.0,
    source="`reports/4_Long-termBenefits/long_term_comparison.png`.",
)
body(
    "The PPO result is also unstable across runs. In repeated executions of the same setup, the test return ranged from "
    "roughly −7% to +43%; the latest run is 12.84%, and the narrative report records an earlier run at 3.29%. A method "
    "whose sign changes across seeds cannot be treated as a reliable strategy. The early-stopping curve shows why: "
    "validation Sharpe peaks and then declines, which is the signature of overfitting to a particular training regime. "
    "The model learns the training path, not a general market rule."
)
body(
    "The honest conclusion for Module 4 is negative. Q-learning's result is interesting as a diagnostic, but it should not "
    "be deployed; PPO is too unstable; Buy & Hold remains the robust benchmark. This is a useful finding because it "
    "prevents the project from presenting a high-return RL result without its context."
)

heading("3.6 Volatility Modeling", 2)
body(
    "Table 7 reports test RMSE and QLIKE. EGARCH has the lowest one-day RMSE, 11.96, versus 12.12 for GJR, 12.34 for "
    "GARCH, and 12.50 for RV20. At five days, EGARCH is best at 6.51, ahead of GJR at 6.91, GARCH at 7.47, and RV20 at "
    "8.04. At ten days, GJR is best at 6.41, just ahead of EGARCH at 6.45. QLIKE gives a similar but not identical ranking: "
    "EGARCH and GJR are tied at one day (1.530), while GJR is best at five and ten days (0.321 and 0.251). The ranking is "
    "therefore loss-dependent, which is why both RMSE and QLIKE are reported."
)
table_caption("Volatility forecast accuracy on the test set. Lower is better; RMSE is in annualized volatility points.")
table(
    ["Model", "RMSE h=1", "RMSE h=5", "RMSE h=10", "QLIKE h=1", "QLIKE h=5", "QLIKE h=10"],
    [
        ["GARCH", "12.34", "7.47", "6.83", "1.573", "0.358", "0.278"],
        ["EGARCH", "11.96", "6.51", "6.45", "1.530", "0.374", "0.450"],
        ["GJR-GARCH", "12.12", "6.91", "6.41", "1.530", "0.321", "0.251"],
        ["RV20", "12.50", "8.04", "7.35", "1.669", "0.457", "0.375"],
    ],
    [3.0, 2.2, 2.2, 2.2, 2.2, 2.2, 2.2],
    right_cols=(1, 2, 3, 4, 5, 6),
    source="`reports/5_VolatilityModelingAndForecasting/forecast_metrics.csv`.",
)
body(
    "The Diebold–Mariano tests show that the short-horizon gains are not noise. EGARCH versus GARCH has p = 0.0013 at one "
    "day and p = 0.00034 at five days. At ten days, p = 0.36, so the difference is not significant. GJR versus GARCH is "
    "significant at five days (p = 0.0178) but not at one or ten days at the 5% level. The selected model is EGARCH, "
    "chosen on validation RMSE at one day (13.99)."
)
figure(
    REPORTS / "5_VolatilityModelingAndForecasting" / "01_conditional_volatility.png",
    "Conditional volatility forecasts versus realized volatility. The models track the major spikes but smooth through the quiet periods, as a conditional-variance model should.",
    width=15.0,
    source="`reports/5_VolatilityModelingAndForecasting/01_conditional_volatility.png`.",
)
body(
    "The economic test is a volatility-target portfolio. Buy & Hold earns 58.49% total, 9.97% CAGR, 17.17% volatility, "
    "0.639 Sharpe, and a −25.43% drawdown. EGARCH targeting earns 41.77%, 7.47%, 12.99%, 0.620 Sharpe, and −19.42% "
    "drawdown. RV20 targeting earns 46.43%, 8.19%, 13.67%, 0.644 Sharpe, and −20.12% drawdown. The risk reduction is "
    "large and consistent: volatility falls by 4.2 pp and drawdown by about 6 pp. The return reduction is also large, and "
    "Sharpe does not improve. This is the volatility analogue of the Module 3 result: risk control works, alpha does not."
)
table_caption("Volatility-target backtest and cost sensitivity. The target volatility is 15%, with 10 bps one-way cost.")
table(
    ["Strategy", "Total", "CAGR", "Vol", "Sharpe", "Max DD", "Turnover"],
    [
        ["Buy & Hold", "58.49%", "9.97%", "17.17%", "0.639", "−25.43%", "0.21"],
        ["Vol target (EGARCH)", "41.77%", "7.47%", "12.99%", "0.620", "−19.42%", "6.71"],
        ["Vol target (RV20)", "46.43%", "8.19%", "13.67%", "0.644", "−20.12%", "2.74"],
    ],
    [4.0, 2.2, 2.2, 2.2, 2.2, 2.4, 2.2],
    right_cols=(1, 2, 3, 4, 5, 6),
    source="`reports/5_VolatilityModelingAndForecasting/backtest_metrics.csv`.",
)
body(
    "Costs matter because the EGARCH strategy turns over 6.7 times per year. At 10 bps, the annual cost drag is 0.67%; at "
    "20 bps, CAGR falls from 7.47% to 6.75% and Sharpe from 0.620 to 0.568. RV20 has a similar Sharpe (0.644) with much "
    "lower turnover (2.74), which makes it the more practical benchmark. The incremental value of the model forecast over "
    "a simple realized-volatility rule is therefore limited. This is consistent with the volatility literature: better "
    "variance forecasts improve risk measurement more reliably than they improve expected returns [11], [12]."
)

heading("3.7 Runtime, Memory, and Reproducibility", 2)
body(
    "The end-to-end pipeline runs from the project root with `uv run python main.py`. The run summary records the "
    "following module times: Module 1 10.8 s, Module 2 3.2 s, Module 3 3.0 s, Module 4 88.2 s, and Module 5 32.9 s. "
    "The total for Modules 1–5 is 138.1 s, about 2.3 minutes on a CPU-only laptop. Module 4 accounts for about 64% of "
    "the total because PPO trains for 100,000 steps. Module 2 processes 1,131 signals in 3.2 s, roughly 354 signals per "
    "second; Module 5 processes 1,221 test days in 32.9 s, roughly 37 days per second."
)
table_caption("Measured runtime of the pipeline. Module 0 is not separately timed in the run summary.")
table(
    ["Stage", "Runtime", "Main work"],
    [
        ["Module 1", "10.8 s", "5/20-day XGBoost and LSTM forecasts"],
        ["Module 2", "3.2 s", "1,131 test signals"],
        ["Module 3", "3.0 s", "5 strategies × 1,133 days"],
        ["Module 4", "88.2 s", "PPO 100k steps + Q-learning"],
        ["Module 5", "32.9 s", "GARCH/EGARCH/GJR + RV20"],
        ["Modules 1–5", "138.1 s", "CPU-only, PyTorch 2 threads"],
    ],
    [3.4, 3.0, 10.0],
    right_cols=(1,),
    source="`reports/run_summary.md` (2026-12-01 run).",
)
body(
    "Memory was not instrumented in this version, so the report does not claim a peak-RSS number. The qualitative "
    "profile is clear: Modules 0–3 are lightweight pandas/NumPy workloads; Module 5 adds the `arch` fitting and "
    "simulation; Module 4 is the memory and time bottleneck because it holds the PPO rollout buffer and the neural "
    "network. A production version should add `memory_profiler` or `psutil` sampling around each module. This is an "
    "honest limitation rather than a hidden assumption."
)
body(
    "Reproducibility is supported by a single `uv` environment, a lock file, fixed random seeds where the library allows, "
    "saved model artifacts, and a `run_summary.md` that records status and runtime. PPO remains stochastic even with a "
    "seed because of the interaction between the environment, the vectorized rollout, and the optimizer; the report "
    "therefore treats PPO as a distribution of outcomes, not a deterministic number."
)

heading("3.8 Discussion", 2)
body(
    "The first lesson is that statistical fit and economic value are different objects. The LSTM improves MAE by less "
    "than 3%, and its R² is above 0.98, but neither fact implies a tradable edge. The direction classifier reaches a test "
    "AUC of 0.526, which is barely above chance. The backtest then shows why: a signal that is right about the majority "
    "class but blind to declines cannot improve a long-only strategy. The project's most important contribution may be "
    "the discipline of reporting both layers."
)
body(
    "The second lesson is that risk control is more robust than return prediction. E improves drawdown and Sharpe even "
    "when financing costs rise, while its return advantage disappears. The volatility-target portfolio cuts volatility and "
    "drawdown but not Sharpe. Both results point in the same direction: the value is in the risk structure, not in a "
    "better point forecast. This is a more defensible conclusion than claiming a new alpha source."
)
body(
    "The third lesson is that regime dependence is pervasive. E's excess return is concentrated in 2024; excluding that "
    "year, it lags Buy & Hold by about 7 pp. Q-learning's 425% result depends on a four-state rule that happens to fit the "
    "2022–2026 drawdowns. PPO's test return changes sign across runs. These are not minor caveats; they are the central "
    "reason why the project does not recommend deploying any of the learned allocation policies."
)
body(
    "The fourth lesson is that costs and implementation matter. The volatility-target strategy turns over 6.7 times per "
    "year, and its cost drag is 0.67% at 10 bps. The backtest is signal-level: it assumes full execution at the close and "
    "does not model bid–ask spread, slippage, futures roll, or margin. The S&P 500 is a price index and is not directly "
    "tradable; a practical implementation would use SPY or ES futures, with different financing and liquidity profiles. "
    "These frictions would make the already-small edges even smaller."
)
body(
    "The fifth lesson is methodological. The project uses one test block, many models, and several metrics. This creates "
    "a multiple-comparisons problem: with enough specifications, some will look good by chance [15]. The report mitigates "
    "this by fixing the test set, selecting on validation, and reporting negative results, but it does not apply a formal "
    "family-wise correction. A longer walk-forward study with pre-registered specifications would be stronger. The single "
    "index and the 2022–2026 test window are also limitations; the conclusions should not be generalized to other assets "
    "or to a full market cycle without further evidence."
)

# --------------------------------------------------------------------- 4 conclusion
heading("4. Conclusion", 1)
body(
    "This project asked whether a single, reproducible pipeline could turn thirty years of S&P 500 data into useful "
    "forecasts, signals, and risk estimates. The answer is nuanced. The pipeline succeeds as an engineering and evaluation "
    "artefact: 7,546 clean sessions, 29 features, chronological splits, five modules, saved models, and a runtime of about "
    "2.3 minutes for Modules 1–5. It also succeeds as a source of evidence about what does not work. Directional "
    "classification is weak, PPO is unstable, and the leverage strategy buys return at the cost of drawdown. The strongest "
    "positive result is not a high-return model but a risk overlay: E improves Sharpe and drawdown, and volatility "
    "targeting reduces risk even when it does not improve Sharpe."
)
body(
    "The point-forecasting result is statistically real but economically small. LSTM is the best model at both horizons, "
    "with MAE improvements of 0.84% and 2.17% over Naive. The direction result is negative: the best test AUC is 0.526, "
    "and the always-up baseline already achieves 53.58% accuracy. The backtest result is conditional: E improves all four "
    "headline metrics, but its return edge is concentrated in 2024 and disappears at higher financing costs. The RL result "
    "is a cautionary tale: Q-learning's 425% is a regime bet, and PPO's return varies from about −7% to +43% across runs. "
    "The volatility result is the most consistent: EGARCH is best at one day, GJR at five and ten days, and volatility "
    "targeting cuts volatility and drawdown but not Sharpe."
)
body(
    "The main conclusion is that risk control travels and point accuracy does not. A model that predicts the index level "
    "well can still be a poor trading model; a model that predicts direction poorly can still be useful as a risk filter "
    "when combined with a volatility overlay. The project's contribution is the integration of these questions into one "
    "pipeline and the honesty of its evaluation, not a new state-of-the-art predictor."
)
body(
    "Future work should proceed in four directions. First, replace the single 70/15/15 split with a rolling walk-forward "
    "protocol and pre-register the model set. Second, add regime-aware features and a formal multiple-comparisons "
    "correction. Third, improve the execution model with bid–ask spread, slippage, market impact, and futures roll. Fourth, "
    "extend the analysis to multiple indices or assets and to intraday data. A production system would also need memory "
    "profiling, monitoring, and a paper-trading period before any capital is allocated."
)

# --------------------------------------------------------------------- references
heading("References", 1)
refs = [
    "E. F. Fama, “Efficient capital markets: A review of theory and empirical work,” Journal of Finance, vol. 25, no. 2, pp. 383–417, May 1970.",
    "A. W. Lo and A. C. MacKinlay, “Stock market prices do not follow random walks: Evidence from a simple specification test,” Review of Financial Studies, vol. 1, no. 1, pp. 41–66, 1988.",
    "S. Gu, B. Kelly, and D. Xiu, “Empirical asset pricing via machine learning,” Review of Financial Studies, vol. 33, no. 5, pp. 2223–2273, May 2020.",
    "T. Fischer and C. Krauss, “Deep learning with long short-term memory networks for financial market predictions,” European Journal of Operational Research, vol. 270, no. 2, pp. 654–669, Oct. 2018.",
    "T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in Proc. 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016, pp. 785–794.",
    "S. Hochreiter and J. Schmidhuber, “Long short-term memory,” Neural Computation, vol. 9, no. 8, pp. 1735–1780, Nov. 1997.",
    "L. Breiman, “Random forests,” Machine Learning, vol. 45, no. 1, pp. 5–32, Oct. 2001.",
    "T. Bollerslev, “Generalized autoregressive conditional heteroskedasticity,” Journal of Econometrics, vol. 31, no. 3, pp. 307–327, 1986.",
    "D. B. Nelson, “Conditional heteroskedasticity in asset returns: A new approach,” Econometrica, vol. 59, no. 2, pp. 347–370, Mar. 1991.",
    "L. R. Glosten, R. Jagannathan, and D. E. Runkle, “On the relation between the expected value and the volatility of the nominal excess return on stocks,” Journal of Finance, vol. 48, no. 5, pp. 1779–1801, Dec. 1993.",
    "A. J. Patton, “Volatility forecast comparison using imperfect volatility proxies,” Journal of Econometrics, vol. 160, no. 1, pp. 246–256, Jan. 2011.",
    "F. X. Diebold and R. S. Mariano, “Comparing predictive accuracy,” Journal of Business & Economic Statistics, vol. 13, no. 3, pp. 253–263, Jul. 1995.",
    "J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov, “Proximal policy optimization algorithms,” arXiv:1707.06347, 2017.",
    "C. J. C. H. Watkins and P. Dayan, “Q-learning,” Machine Learning, vol. 8, pp. 279–292, 1992.",
    "D. H. Bailey, J. M. Borwein, M. López de Prado, and Q. J. Zhu, “Pseudo-mathematics and financial charlatanism: The effects of backtest overfitting on out-of-sample performance,” Notices of the American Mathematical Society, vol. 61, no. 5, pp. 458–471, May 2014.",
    "J. Moody and M. Saffell, “Learning to trade via direct reinforcement,” IEEE Transactions on Neural Networks, vol. 12, no. 4, pp. 875–889, Jul. 2001.",
    "W. F. Sharpe, “The Sharpe ratio,” Journal of Portfolio Management, vol. 21, no. 1, pp. 49–58, Fall 1994.",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_run(p, f"[{i}] ", size=8.8, color=NAVY, bold=True)
    add_run(p, ref, size=8.8, color=INK)

# --------------------------------------------------------------------- appendix
heading("Appendix: Team Contributions", 1, page_break=True)
body(
    "The following breakdown reflects module ownership plus shared integration, testing, and report work. The percentages "
    "sum to 100%. All members should confirm the final allocation before submission."
)
table_caption("Team contribution breakdown.")
table(
    ["#", "Member", "Primary modules", "Main work", "%"],
    [
        ["#1", "Fanjing Lin (林凡景)", "0, 5", "data cleaning/EDA, feature engineering, volatility models, integration, final report", "30%"],
        ["#2", "Junheng Su (苏隽恒)", "1", "point forecasting, LSTM/XGBoost experiments, forecast evaluation", "18%"],
        ["#3", "Zhitao Wang (王志涛)", "2", "direction classification, model selection, signal generation", "17%"],
        ["#4", "Zongyi Lü (吕宗熠)", "3", "strategy rules, backtest engine, cost and drawdown diagnostics", "18%"],
        ["#5", "Linying Li (李林瑛)", "4", "RL environment, Q-learning/PPO training, RL evaluation", "17%"],
    ],
    [1.2, 4.0, 2.3, 8.0, 1.4],
    font=7.8,
    right_cols=(4,),
    source="Module ownership provided by the team; shared work includes integration and testing.",
)
body(
    "The module percentages are not a claim that the work was mechanically separable. Module 0 and Module 5 share the "
    "same owner, and the integration work — building the common feature contract, checking the splits, running the full "
    "pipeline, and reconciling the report with the latest outputs — is included in #1's allocation. The other owners "
    "contributed their module code, experiments, and interpretation, and all members contributed to testing and review."
)
body(
    "A reproducibility note: the full pipeline can be run from the project root with `uv run python main.py`; the feature "
    "table is generated by the Module 0 scripts, and every module writes its results under `reports/`. The report uses the "
    "latest available test artifacts at the time of writing. PPO is stochastic, so its numeric result should be read as a "
    "draw from a distribution rather than a fixed property of the code."
)

# --------------------------------------------------------------------- save
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f"Saved {OUT}")
print(f"Figures: {fig_no}; tables: {tab_no}")
