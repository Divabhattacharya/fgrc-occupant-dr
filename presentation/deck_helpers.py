"""Build the black-and-white FGRC presentation (python-pptx).
Run:  python build_deck.py   ->  FGRC_Presentation.pptx
All numbers are taken from the compiled manuscript (paper.pdf)."""
import copy
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree

HERE = Path(__file__).parent
IMG = HERE / "img_bw"
FONT = "Arial"
BLACK = RGBColor(0, 0, 0)
INK = RGBColor(0x11, 0x11, 0x11)
GREY = RGBColor(0x55, 0x55, 0x55)
MID = RGBColor(0x80, 0x80, 0x80)
LIGHT = RGBColor(0xF2, 0xF2, 0xF2)
RULE = RGBColor(0xBF, 0xBF, 0xBF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FOOT = "Feasibility-graded MPC for comfort-protected cooling demand response"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W = 13.333
state = {"n": 0}


# ---------------------------------------------------------------- helpers
def _run_fmt(run, size, bold=False, italic=False, color=INK):
    f = run.font
    f.name, f.size, f.bold, f.italic = FONT, Pt(size), bold, italic
    f.color.rgb = color


def _bullet(p, char="•", indent=0.22):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Emu(Inches(indent))))
    pPr.set("indent", str(-Emu(Inches(indent))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    bf = etree.SubElement(pPr, qn("a:buFont"))
    bf.set("typeface", FONT)
    bc = etree.SubElement(pPr, qn("a:buChar"))
    bc.set("char", char)


def text(slide, x, y, w, h, paras, size=15, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, space=6, line=1.08, name=None):
    """paras: list of items. item = str | dict(t=..., b=bool, i=bool, s=size,
    c=color, bullet=bool, runs=[(text, {b,i})])"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for k, item in enumerate(paras):
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = item.get("align", align)
        p.space_after = Pt(item.get("space", space))
        p.line_spacing = line
        if item.get("bullet"):
            _bullet(p, item.get("char", "•"))
        runs = item.get("runs") or [(item.get("t", ""), {})]
        for rt, ro in runs:
            r = p.add_run()
            r.text = rt
            _run_fmt(r, item.get("s", size), ro.get("b", item.get("b", False)),
                     ro.get("i", item.get("i", False)), item.get("c", color))
    return tb


def box(slide, x, y, w, h, fill=None, line=BLACK, lw=0.75, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    s.text_frame.text = ""
    return s


def arrow(slide, x1, y1, x2, y2, lw=1.25, color=BLACK):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(lw)
    ln = c.line._get_or_add_ln()
    te = etree.SubElement(ln, qn("a:tailEnd"))
    te.set("type", "triangle")
    return c


def hline(slide, x, y, w, lw=0.75, color=BLACK):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y), Inches(x + w), Inches(y))
    c.line.color.rgb = color
    c.line.width = Pt(lw)
    return c


def image(slide, name, x, y, w, h, align="center"):
    """Fit image inside the box (x,y,w,h) preserving aspect."""
    p = IMG / name
    iw, ih = Image.open(p).size
    r = iw / ih
    if w / h > r:
        hh, ww = h, h * r
    else:
        ww, hh = w, w / r
    xx = x + (w - ww) / 2 if align == "center" else x
    yy = y + (h - hh) / 2
    pic = slide.shapes.add_picture(str(p), Inches(xx), Inches(yy), Inches(ww), Inches(hh))
    return pic, (xx, yy, ww, hh)


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def content_slide(title, section=None):
    state["n"] += 1
    s = prs.slides.add_slide(BLANK)
    if section:
        text(s, 0.6, 0.32, 9, 0.3, [{"t": section.upper(), "s": 11, "c": GREY, "b": True}])
    text(s, 0.6, 0.58, 12.1, 0.75, [{"t": title, "s": 28, "b": True, "c": BLACK}], line=1.0)
    text(s, 0.6, 7.0, 9.5, 0.3, [{"t": FOOT, "s": 10, "c": MID}])
    text(s, 11.73, 7.0, 1.0, 0.3, [{"t": str(state["n"] + 1), "s": 10, "c": MID, "align": PP_ALIGN.RIGHT}])
    return s


def caption(slide, x, y, w, t, h=0.5):
    text(slide, x, y, w, h, [{"t": t, "s": 11, "c": GREY, "i": True}])


def table(slide, rows, x, y, w, colw, size=12, rowh=0.3, bold_rows=(), header=True,
          align_right_from=1, group_rows=()):
    nr, nc = len(rows), len(rows[0])
    gf = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rowh * nr))
    tbl = gf.table
    # remove built-in style (blue banding) -> "No Style, No Grid"
    tblPr = tbl._tbl.tblPr
    tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tblPr, qn("a:tableStyleId"))
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    tot = sum(colw)
    for j, cw in enumerate(colw):
        tbl.columns[j].width = Inches(w * cw / tot)
    for i in range(nr):
        tbl.rows[i].height = Inches(rowh)
        for j in range(nc):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.06)
            c.margin_top = c.margin_bottom = Inches(0.02)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            val = rows[i][j]
            tf = c.text_frame
            tf.word_wrap = True
            tf.paragraphs[0].text = ""
            r = tf.paragraphs[0].add_run()
            r.text = str(val)
            isb = (header and i == 0) or i in bold_rows or (i in group_rows)
            _run_fmt(r, size, bold=isb, italic=(i in group_rows), color=INK)
            tf.paragraphs[0].alignment = (PP_ALIGN.RIGHT if (j >= align_right_from and i not in group_rows)
                                          else PP_ALIGN.LEFT)
            if (header and i == 0):
                c.fill.solid(); c.fill.fore_color.rgb = LIGHT
            elif i in bold_rows:
                c.fill.solid(); c.fill.fore_color.rgb = LIGHT
            else:
                c.fill.background()
    # rules: top, below header, bottom (booktabs style)
    def rule(i, side, wpt):
        for j in range(nc):
            tcPr = tbl.cell(i, j)._tc.get_or_add_tcPr()
            tag = {"top": "a:lnT", "bottom": "a:lnB"}[side]
            ln = etree.SubElement(tcPr, qn(tag))
            ln.set("w", str(int(wpt * 12700)))
            sf = etree.SubElement(ln, qn("a:solidFill"))
            clr = etree.SubElement(sf, qn("a:srgbClr")); clr.set("val", "000000")
    rule(0, "top", 1.25)
    if header:
        rule(0, "bottom", 0.75)
    rule(nr - 1, "bottom", 1.25)
    # tcPr children must come in schema order: lnL lnR lnT lnB ... solidFill
    for i in range(nr):
        for j in range(nc):
            tcPr = tbl.cell(i, j)._tc.get_or_add_tcPr()
            order = ["lnL", "lnR", "lnT", "lnB", "lnTlToBr", "lnBlToTr", "cell3D",
                     "noFill", "solidFill", "gradFill", "blipFill", "pattFill", "grpFill", "headers", "extLst"]
            kids = list(tcPr)
            kids.sort(key=lambda e: order.index(etree.QName(e).localname) if etree.QName(e).localname in order else 99)
            for e in kids:
                tcPr.remove(e)
            for e in kids:
                tcPr.append(e)
    return gf


def stat(slide, x, y, w, h, big, label, big_size=32, label_size=12, outline=True):
    if outline:
        box(slide, x, y, w, h, line=BLACK, lw=0.75)
    text(slide, x + 0.2, y + 0.15, w - 0.4, 0.7, [{"t": big, "s": big_size, "b": True, "c": BLACK}], line=1.0)
    text(slide, x + 0.2, y + 0.15 + big_size / 72 * 1.25, w - 0.4, h - 0.3 - big_size / 72 * 1.25,
         [{"t": label, "s": label_size, "c": GREY}], line=1.05)


def style_chart(chart, size=12, legend=True):
    chart.font.name = FONT
    chart.font.size = Pt(size)
    chart.font.color.rgb = INK
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(size)
    va = chart.value_axis
    va.major_gridlines.format.line.color.rgb = RULE
    va.major_gridlines.format.line.width = Pt(0.5)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(size)
    va.tick_labels.font.color.rgb = GREY
    ca = chart.category_axis
    ca.format.line.color.rgb = BLACK
    ca.tick_labels.font.size = Pt(size)
    ca.tick_labels.font.color.rgb = INK
    ca.has_major_gridlines = False


def dark_slide(lines_fn):
    state["n"] += 1
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid(); bg.fore_color.rgb = BLACK
    lines_fn(s)
    return s


def section_slide(num, title, sub):
    def f(s):
        text(s, 0.9, 2.55, 2.0, 1.2, [{"t": num, "s": 54, "b": True, "c": WHITE}], line=1.0)
        text(s, 2.6, 2.7, 9.8, 0.9, [{"t": title, "s": 34, "b": True, "c": WHITE}], line=1.0)
        text(s, 2.6, 3.65, 9.6, 1.6, [{"t": sub, "s": 16, "c": RGBColor(0xD0, 0xD0, 0xD0)}], line=1.15)
    return dark_slide(f)


