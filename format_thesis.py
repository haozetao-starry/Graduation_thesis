import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


WORK_FILE = "thesis_work.docx"
OUTPUT_FILE = "电路模型探究装置设计与实现.docx"


CHAPTER_RE = re.compile(r"^第[1234567890一二三四五六七八九十]+章")
SECTION_RE = re.compile(r"^[1234567890]+\.[1234567890]+")


def set_run_font(run, east_asia, western, size, bold=False):
    run.font.name = western
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    run.bold = bold


def format_paragraph(paragraph):
    text = paragraph.text.strip()
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)

    if not text:
        return

    if text in {"摘  要", "ABSTRACT"}:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt.first_line_indent = Cm(0)
        fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE
        for run in paragraph.runs:
            set_run_font(run, "黑体", "Times New Roman", 18, True)
        return

    if CHAPTER_RE.match(text):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt.first_line_indent = Cm(0)
        fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE
        for run in paragraph.runs:
            set_run_font(run, "黑体", "Times New Roman", 16, True)
        return

    if SECTION_RE.match(text):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt.first_line_indent = Cm(0)
        fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE
        for run in paragraph.runs:
            set_run_font(run, "黑体", "Times New Roman", 14, True)
        return

    if text.startswith("关键词：") or text.startswith("KEY WORDS:"):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt.first_line_indent = Cm(0)
        fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        for run in paragraph.runs:
            if any("\u4e00" <= ch <= "\u9fff" for ch in run.text):
                set_run_font(run, "宋体", "Times New Roman", 12, False)
            else:
                set_run_font(run, "宋体", "Times New Roman", 12, False)
        return

    if text in {
        "DESIGN AND IMPLEMENTATION OF A CIRCUIT",
        "MODEL EXPLORATION DEVICE",
    }:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt.first_line_indent = Cm(0)
        fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE
        for run in paragraph.runs:
            set_run_font(run, "Times New Roman", "Times New Roman", 14, True)
        return

    if any("\u4e00" <= ch <= "\u9fff" for ch in text):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        fmt.first_line_indent = Cm(0.85)
        fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        for run in paragraph.runs:
            set_run_font(run, "宋体", "Times New Roman", 12, False)
    else:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        fmt.first_line_indent = Cm(0)
        fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        for run in paragraph.runs:
            set_run_font(run, "Times New Roman", "Times New Roman", 12, False)


def main():
    doc = Document(WORK_FILE)
    for para in doc.paragraphs[39:110]:
        format_paragraph(para)
    doc.save(WORK_FILE)
    doc.save(OUTPUT_FILE)


if __name__ == "__main__":
    main()
