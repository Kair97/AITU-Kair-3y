"""Small python-docx helper that reproduces the look of the HPC Lab 5 report
(A4, Times New Roman 12, 1.5 spacing, justified text, boxed code listings)."""
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Twips, RGBColor

FONT = "Times New Roman"
MONO = "Courier New"


def _set_font(run, name=FONT, size=12, bold=False, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), name)


def _border(element, tag, sides, sz=6, color="808080", val="single", space=4):
    box = OxmlElement(tag)
    for side in sides:
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), val)
        b.set(qn("w:sz"), str(sz))
        b.set(qn("w:space"), str(space))
        b.set(qn("w:color"), color)
        box.append(b)
    element.append(box)


def _shade(element, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    element.append(shd)


class Report:
    def __init__(self):
        self.doc = Document()
        self.listing_no = 0
        self.figure_no = 0
        self.table_no = 0
        st = self.doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = st.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Twips(11906), Twips(16838)
        sec.top_margin = sec.bottom_margin = Twips(1134)
        sec.left_margin, sec.right_margin = Twips(1701), Twips(850)
        sec.different_first_page_header_footer = True
        self._page_numbers(sec)

    # ---------- page furniture ----------
    def _page_numbers(self, sec):
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        _set_font(run, size=11)
        for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
            if kind:
                fld = OxmlElement("w:fldChar")
                fld.set(qn("w:fldCharType"), kind)
                run._element.append(fld)
            else:
                instr = OxmlElement("w:instrText")
                instr.set(qn("xml:space"), "preserve")
                instr.text = text
                run._element.append(instr)

    def _para(self, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, line=1.5,
              before=0, after=0, keep_next=False):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = align
        pf.line_spacing = line
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        if indent:
            pf.first_line_indent = Twips(709)
        if keep_next:
            pf.keep_with_next = True
        return p

    def _runs(self, p, text, size=12, bold=False, italic=False):
        """Text with inline markup: **bold**, `mono`."""
        import re
        for part in re.split(r"(\*\*.+?\*\*|`.+?`)", text):
            if not part:
                continue
            if part.startswith("**"):
                _set_font(p.add_run(part[2:-2]), size=size, bold=True, italic=italic)
            elif part.startswith("`"):
                _set_font(p.add_run(part[1:-1]), name=MONO, size=size - 1, bold=bold)
            else:
                _set_font(p.add_run(part), size=size, bold=bold, italic=italic)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---------- content ----------
    def title_page(self, lab_title, subtitle, date, name="Kairzhan Orynbek",
                   group="IT-2404", instructor="Dauken Sabina"):
        c = WD_ALIGN_PARAGRAPH.CENTER
        r = WD_ALIGN_PARAGRAPH.RIGHT
        self._runs(self._para(c, False), "Astana IT University", bold=True)
        self._runs(self._para(c, False), "Course: High Performance Computing")
        for _ in range(9):
            self._para(c, False)
        self._runs(self._para(c, False), lab_title, size=14, bold=True)
        self._runs(self._para(c, False), subtitle)
        for _ in range(6):
            self._para(c, False)
        for line in (f"Prepared by: {name}", f"Group: {group}",
                     f"Instructor: {instructor}", f"Submission date: {date}"):
            self._runs(self._para(r, False), line)
        for _ in range(8):
            self._para(c, False)
        self._runs(self._para(c, False), "Astana, 2026")
        self.page_break()

    def h1(self, text):
        p = self._para(WD_ALIGN_PARAGRAPH.LEFT, False, before=12, after=6, keep_next=True)
        p.style = self.doc.styles["Heading 1"]
        p.paragraph_format.line_spacing = 1.5
        self._runs(p, text, bold=True)
        for run in p.runs:
            run.font.color.rgb = RGBColor(0, 0, 0)

    def h2(self, text):
        p = self._para(WD_ALIGN_PARAGRAPH.LEFT, False, before=6, after=0, keep_next=True)
        self._runs(p, text, bold=True, italic=True)

    def p(self, text):
        self._runs(self._para(), text)

    def bullets(self, items):
        for it in items:
            p = self._para(WD_ALIGN_PARAGRAPH.JUSTIFY, False)
            p.paragraph_format.left_indent = Twips(709)
            p.paragraph_format.first_line_indent = Twips(-283)
            self._runs(p, "–  " + it)

    def _box(self, text, size=9.5, fill="F5F5F5"):
        lines = text.rstrip("\n").split("\n")
        for i, line in enumerate(lines):
            p = self._para(WD_ALIGN_PARAGRAPH.LEFT, False, line=1.0)
            p.paragraph_format.left_indent = Twips(113)
            p.paragraph_format.right_indent = Twips(113)
            if i < len(lines) - 1:
                p.paragraph_format.keep_with_next = len(lines) <= 14
            ppr = p._p.get_or_add_pPr()
            _border(ppr, "w:pBdr", ("top", "left", "bottom", "right", "between"),
                    color="A0A0A0")
            # "between" border must not draw lines between code lines
            ppr.find(qn("w:pBdr")).find(qn("w:between")).set(qn("w:val"), "nil")
            _shade(ppr, fill)
            _set_font(p.add_run(line.expandtabs(12) if line else " "), name=MONO, size=size)

    def caption(self, text, before=6, after=6, keep_next=False):
        p = self._para(WD_ALIGN_PARAGRAPH.LEFT, False, line=1.15, before=before,
                       after=after, keep_next=keep_next)
        self._runs(p, text, size=12)

    def code(self, filename, text):
        self.listing_no += 1
        self.caption(f"Listing {self.listing_no}. Source code of {filename}", keep_next=True)
        self._box(text)
        self._para(line=1.0)

    def output(self, title, text):
        """Real terminal output; caption below like the figures in Lab 5."""
        self.figure_no += 1
        self._box(text, fill="FFFFFF")
        self.caption(f"Figure {self.figure_no}. {title}", before=4, after=10)

    def table(self, title, headers, rows, widths=None):
        self.table_no += 1
        self.caption(f"Table {self.table_no}. {title}", keep_next=True)
        ncol = len(headers)
        total = 11906 - 1701 - 850
        if widths is None:
            widths = [total // ncol] * ncol
        t = self.doc.add_table(rows=1 + len(rows), cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.style = self.doc.styles["Table Grid"]
        for ri, row in enumerate([headers] + rows):
            for ci, val in enumerate(row):
                cell = t.cell(ri, ci)
                cell.width = Twips(widths[ci])
                par = cell.paragraphs[0]
                par.paragraph_format.line_spacing = 1.0
                par.paragraph_format.space_before = Pt(2)
                par.paragraph_format.space_after = Pt(2)
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT
                self._runs(par, str(val), size=11, bold=(ri == 0))
                if ri == 0:
                    _shade(cell._tc.get_or_add_tcPr(), "E7E6E6")
        # repeat header row, keep rows together
        trpr = t.rows[0]._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:tblHeader"))
        self._para(line=1.0)

    def qa(self, pairs, start=1):
        for n, (q, a) in enumerate(pairs, start):
            p = self._para(WD_ALIGN_PARAGRAPH.JUSTIFY, False, keep_next=True, before=3)
            self._runs(p, f"{n}. {q}", bold=True)
            p2 = self._para(WD_ALIGN_PARAGRAPH.JUSTIFY, False)
            p2.paragraph_format.left_indent = Twips(340)
            self._runs(p2, a)

    def save(self, path):
        self.doc.save(path)
