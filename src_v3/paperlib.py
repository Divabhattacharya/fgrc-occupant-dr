"""Tiny two-target writer: the same block list becomes a .docx and a .tex file.

Blocks: ('title', t) ('authors', t) ('affil', t) ('abstract', t) ('keywords', t) ('highlights', [..])
        ('h1', t) ('h2', t) ('p', t) ('eq', latex, number) ('fig', path_png, path_pdf, caption, width_in)
        ('table', header, rows, caption) ('bullets', [..]) ('refs', [..])
Inline markup in text: *italic*, **bold**. Math in running text is written in Unicode.
"""
import re
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = 'Times New Roman'


def eq_png(latex, path):
    fig = plt.figure(figsize=(0.01, 0.01)); fig.text(0, 0, f'${latex}$', fontsize=11, family='serif')
    plt.rcParams['mathtext.fontset'] = 'stix'
    fig.savefig(path, dpi=300, bbox_inches='tight', pad_inches=0.02, transparent=False); plt.close(fig)


def _runs(par, text, size=None):
    for part in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text):
        if not part: continue
        if part.startswith('**'): r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith('*'): r = par.add_run(part[1:-1]); r.italic = True
        else: r = par.add_run(part)
        r.font.name = FONT
        if size: r.font.size = Pt(size)


def _cols(section, n):
    sp = section._sectPr; cols = sp.find(qn('w:cols'))
    if cols is None: cols = OxmlElement('w:cols'); sp.append(cols)
    cols.set(qn('w:num'), str(n)); cols.set(qn('w:space'), '340')


def _borders(table):
    tbl = table._tbl; pr = tbl.tblPr; b = OxmlElement('w:tblBorders')
    for edge, val in [('top', 'single'), ('bottom', 'single'), ('insideH', 'nil'), ('insideV', 'nil'), ('left', 'nil'), ('right', 'nil')]:
        e = OxmlElement(f'w:{edge}'); e.set(qn('w:val'), val); e.set(qn('w:sz'), '8'); e.set(qn('w:color'), '000000'); b.append(e)
    pr.append(b)


def to_docx(blocks, out, tmp):
    tmp = Path(tmp); tmp.mkdir(parents=True, exist_ok=True)
    d = Document(); st = d.styles['Normal']; st.font.name = FONT; st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
    st.paragraph_format.space_after = Pt(3); st.paragraph_format.line_spacing = 1.0
    s0 = d.sections[0]; s0.page_width, s0.page_height = Cm(21), Cm(29.7)
    for s in d.sections: s.left_margin = s.right_margin = Cm(1.9); s.top_margin = Cm(2.0); s.bottom_margin = Cm(2.0)
    two = False; eqn = 0
    def center(text, size, bold=False, italic=False, after=4):
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run(text); r.font.size = Pt(size)
        r.bold = bold; r.italic = italic; r.font.name = FONT; p.paragraph_format.space_after = Pt(after); return p
    for b in blocks:
        k = b[0]
        if k in ('h1', 'p', 'h2', 'eq', 'fig', 'table', 'bullets', 'refs') and not two:
            sec = d.add_section(WD_SECTION.CONTINUOUS); _cols(sec, 2); two = True
        if k == 'title': center(b[1], 16, bold=True, after=6)
        elif k == 'authors': center(b[1], 11)
        elif k == 'affil': center(b[1], 9, italic=True, after=10)
        elif k == 'highlights':
            p = d.add_paragraph(); _runs(p, '**Highlights**')
            for h in b[1]:
                q = d.add_paragraph(style='List Bullet'); _runs(q, h, 9.5)
        elif k == 'abstract':
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; _runs(p, '**Abstract** — ' + b[1], 9.5)
        elif k == 'keywords':
            p = d.add_paragraph(); _runs(p, '**Keywords:** ' + b[1], 9.5); p.paragraph_format.space_after = Pt(10)
        elif k == 'h1':
            p = d.add_paragraph(); r = p.add_run(b[1].upper()); r.bold = True; r.font.size = Pt(10); r.font.name = FONT
            p.paragraph_format.space_before = Pt(8); p.paragraph_format.keep_with_next = True
        elif k == 'h2':
            p = d.add_paragraph(); r = p.add_run(b[1]); r.bold = True; r.italic = True; r.font.size = Pt(10); r.font.name = FONT
            p.paragraph_format.space_before = Pt(4); p.paragraph_format.keep_with_next = True
        elif k == 'p':
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; _runs(p, b[1])
            p.paragraph_format.first_line_indent = Cm(0.4)
        elif k == 'bullets':
            for h in b[1]:
                q = d.add_paragraph(style='List Bullet'); q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; _runs(q, h)
        elif k == 'eq':
            eqn += 1; png = tmp/f'eq{eqn}.png'; eq_png(b[1], png)
            t = d.add_table(rows=1, cols=2); t.autofit = False
            c0, c1 = t.rows[0].cells; c0.width = Cm(7.2); c1.width = Cm(1.0)
            c0.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            from PIL import Image
            w, h = Image.open(png).size; width = min(w/300*0.82, 2.95)
            c0.paragraphs[0].add_run().add_picture(str(png), width=Inches(width))
            c1.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT; r = c1.paragraphs[0].add_run(f'({eqn})'); r.font.name = FONT
        elif k == 'fig':
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(str(b[1]), width=Inches(min(b[4], 3.3)))
            c = d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; _runs(c, b[3], 8.5)
        elif k == 'table':
            c = d.add_paragraph(); _runs(c, b[3], 8.5); c.paragraph_format.keep_with_next = True
            t = d.add_table(rows=1+len(b[2]), cols=len(b[1])); _borders(t)
            for i, row in enumerate([b[1]]+b[2]):
                for j, v in enumerate(row):
                    cell = t.cell(i, j); cell.text = ''; par = cell.paragraphs[0]
                    par.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
                    _runs(par, ('**'+str(v)+'**') if i == 0 else str(v), 7.5)
            # rule under header
            for cell in t.rows[0].cells:
                tcPr = cell._tc.get_or_add_tcPr(); bd = OxmlElement('w:tcBorders'); e = OxmlElement('w:bottom')
                e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '6'); bd.append(e); tcPr.append(bd)
            d.add_paragraph().paragraph_format.space_after = Pt(2)
        elif k == 'refs':
            p = d.add_paragraph(); r = p.add_run('REFERENCES'); r.bold = True; r.font.size = Pt(10); r.font.name = FONT
            for i, ref in enumerate(b[1], 1):
                q = d.add_paragraph(); q.paragraph_format.left_indent = Cm(0.5); q.paragraph_format.first_line_indent = Cm(-0.5)
                _runs(q, f'[{i}] ' + ref, 8)
    d.save(out)


def _tex(s):
    s = s.replace('\\', r'\textbackslash{}').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#').replace('_', r'\_')
    s = re.sub(r'\*\*([^*]+)\*\*', r'\\textbf{\1}', s); s = re.sub(r'\*([^*]+)\*', r'\\emph{\1}', s)
    return s


def to_tex(blocks, out):
    L = [r'\documentclass[10pt,a4paper,twocolumn]{article}', r'\usepackage[margin=1.9cm]{geometry}',
         r'\usepackage{fontspec}\setmainfont{Times New Roman}', r'\usepackage{amsmath,graphicx,booktabs,caption}',
         r'\captionsetup{font=small}', r'\setlength{\columnsep}{0.6cm}', r'\begin{document}']
    head, body = [], []
    for b in blocks:
        k = b[0]
        if k == 'title': head.append(r'\title{\textbf{' + _tex(b[1]) + '}}')
        elif k == 'authors': head.append(r'\author{' + _tex(b[1]))
        elif k == 'affil': head[-1] += r'\\ \small\emph{' + _tex(b[1]) + '}}'
        elif k == 'highlights': body.append(r'\noindent\textbf{Highlights}\begin{itemize}' + ''.join(r'\item ' + _tex(h) for h in b[1]) + r'\end{itemize}')
        elif k == 'abstract': body.append(r'\noindent\textbf{Abstract} --- ' + _tex(b[1]) + r'\par')
        elif k == 'keywords': body.append(r'\noindent\textbf{Keywords:} ' + _tex(b[1]) + r'\par\medskip')
        elif k == 'h1': body.append(r'\section{' + _tex(re.sub(r'^\d+\s*', '', b[1])) + '}')
        elif k == 'h2': body.append(r'\subsection{' + _tex(re.sub(r'^[\d.]+\s*', '', b[1])) + '}')
        elif k == 'p': body.append(_tex(b[1]) + '\n')
        elif k == 'bullets': body.append(r'\begin{itemize}' + ''.join(r'\item ' + _tex(h) for h in b[1]) + r'\end{itemize}')
        elif k == 'eq': body.append(r'\begin{equation}' + b[1] + r'\end{equation}')
        elif k == 'fig':
            env = 'figure*' if b[4] > 3.4 else 'figure'
            body.append(rf'\begin{{{env}}}[t]\centering\includegraphics[width={"\\textwidth" if env == "figure*" else "\\columnwidth"}]{{{Path(b[2]).name}}}\caption{{{_tex(b[3])}}}\end{{{env}}}')
        elif k == 'table':
            spec = 'l' + 'c'*(len(b[1])-1)
            rows = r'\\ '.join(' & '.join(_tex(str(v)) for v in r) for r in b[2])
            body.append(r'\begin{table*}[t]\centering\caption{' + _tex(b[3]) + r'}\footnotesize\begin{tabular}{' + spec + r'}\toprule ' +
                        ' & '.join(r'\textbf{' + _tex(h) + '}' for h in b[1]) + r'\\\midrule ' + rows + r'\\\bottomrule\end{tabular}\end{table*}')
        elif k == 'refs':
            body.append(r'\begin{thebibliography}{99}\small' + ''.join(r'\bibitem{r' + str(i) + '} ' + _tex(r) for i, r in enumerate(b[1], 1)) + r'\end{thebibliography}')
    L += head + [r'\date{}', r'\maketitle'] + body + [r'\end{document}']
    Path(out).write_text('\n'.join(L))
