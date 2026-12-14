#!/usr/bin/env python3
"""Increase only editable text in the larger-font deck; images stay byte-identical."""

from pathlib import Path

from pptx import Presentation
from pptx.util import Pt

SRC = Path("reports/S&P500_Multitask_Project_Overview_LargerFonts.pptx")
OUT = Path("reports/S&P500_Multitask_Project_Overview_TextOnlyLarger.pptx")
SCALE = 1.04


def scale_runs(text_frame):
    for paragraph in text_frame.paragraphs:
        for run in paragraph.runs:
            if run.font.size and run.font.size.pt < 20:
                run.font.size = Pt(run.font.size.pt * SCALE)


def scale_chart(chart):
    try:
        if chart.font.size:
            chart.font.size = Pt(chart.font.size.pt * SCALE)
    except Exception:
        pass
    try:
        scale_runs(chart.chart_title.text_frame)
    except Exception:
        pass
    try:
        for plot in chart.plots:
            if plot.has_data_labels and plot.data_labels.font.size:
                plot.data_labels.font.size = Pt(plot.data_labels.font.size.pt * SCALE)
    except Exception:
        pass
    for axis in (chart.category_axis, chart.value_axis):
        try:
            if axis.tick_labels.font.size:
                axis.tick_labels.font.size = Pt(axis.tick_labels.font.size.pt * SCALE)
        except Exception:
            pass


def main():
    prs = Presentation(SRC)
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                scale_runs(shape.text_frame)
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        scale_runs(cell.text_frame)
            if shape.has_chart:
                scale_chart(shape.chart)
    prs.save(OUT)
    print(f"Saved {OUT} with {len(prs.slides)} slides; text scale {SCALE}")


if __name__ == "__main__":
    main()
