"""Assemble the paper's section files into one paper, in the order of paper/outline.md, and convert it
for submission.

Run from the repository root (needs pandoc; the PDF also uses the pre-installed Chromium through
Playwright, as models/resort/analysis/report/build_report.py does):
    python3 paper/build_paper.py
Writes:
  paper/final_paper.md    the whole paper as one Markdown file (the readable source; do not edit it,
                          edit the section files and rebuild)
  paper/final_paper.docx  for import into Google Docs (File > Open > Upload); equations become Word
                          equations, figures are embedded, and tables carry their own borders and
                          header shading, which Google Docs keeps
  paper/final_paper.pdf   for reading and checking the layout
In the .docx and .pdf, each of these starts on a new page: the table of contents, the AI Use
Statement, the Executive Summary, Section 1, the References and each appendix. Figures are scaled
to fit the page. The figure captions are the bold paragraphs under each figure, as in the sections.
"""
import re
import subprocess
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ORDER = [
    "0_cover.md", "0_table_of_contents.md", "0_ai_use_statement.md", "0_executive_summary.md",
    "1_key_terms.md", "2_assumptions.md", "3_data.md", "4_objective.md", "5_optimization.md",
    "6_results_and_ranking.md", "7_skier_mix.md", "8_strengths_weaknesses_conclusion.md",
    "references.md",
    "appendix_a_terrain.md", "appendix_b_weightings.md", "appendix_c_main_slopes.md",
    "appendix_d_ranking.md", "appendix_e_layout.md",
]
NEW_PAGE_BEFORE = {"0_table_of_contents.md", "0_ai_use_statement.md", "0_executive_summary.md",
                   "1_key_terms.md", "references.md"} | {f for f in ORDER if f.startswith("appendix")}
MARGIN = 1.0                 # page margins on all sides (inches)
FONT = "Times New Roman"     # body and heading font
FONT_PT = 11                 # body text size (points)
MAX_W, MAX_H = 8.5 - 2 * MARGIN, 6.0   # largest figure size on a Letter page (inches)
NARROW = {"area_vs_skiers_final_w1.png": 5.0}   # figures shown narrower than the page (inches)

parts = [(f, (HERE / f).read_text().strip()) for f in ORDER]
(HERE / "final_paper.md").write_text(
    "<!-- Assembled by paper/build_paper.py from the section files; edit those, then rebuild. -->\n\n"
    + "\n\n".join(text for _, text in parts) + "\n")


def sized(text):
    """Empty alt text (the caption is the paragraph under the figure) and a width that fits the page."""
    def fix(m):
        path = m.group(2)
        w, h = Image.open(HERE / path).size
        width = min(MAX_W, MAX_H * w / h, NARROW.get(Path(path).name, MAX_W))
        return f"![]({path}){{width={width:.2f}in}}"
    return re.sub(r"!\[([^\]]*)\]\(([^)]+\.png)\)", fix, text)


BREAK = ('\n\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n\n'
         '```{=html}\n<div style="page-break-after: always"></div>\n```\n\n')


def reference_docx(path):
    """Pandoc's default Word template with every font set to FONT, body text FONT_PT points, and the page set to Letter with
    MARGIN-inch margins (1 inch = 1440 twentieths of a point)."""
    default = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                             check=True, capture_output=True).stdout
    src = path.with_suffix(".src.docx")
    src.write_bytes(default)
    tw = round(MARGIN * 1440)
    sect = (f'<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="{tw}" w:right="{tw}" '
            f'w:bottom="{tw}" w:left="{tw}" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>')
    fonts = f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:eastAsia="{FONT}" w:cs="{FONT}" />'
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/styles.xml":
                data = re.sub(rb"<w:rFonts [^>]*Theme[^>]*/>", fonts.encode(), data)
                # paragraph spacing as in the PDF: 6 pt after a paragraph, none before (the
                # template's 9 pt before and after made the .docx about 3 pages longer)
                data = data.replace(b'<w:spacing w:before="180" w:after="180" />',
                                    b'<w:spacing w:before="0" w:after="120" />')
                # black headings and title (the template colors them blue)
                data = re.sub(rb'(<w:style [^>]*w:styleId="(?:Heading\d|Title|Subtitle)".*?</w:style>)',
                              lambda m: re.sub(rb"<w:color [^>]*/>", b'<w:color w:val="000000" />',
                                               m.group(1)), data, flags=re.S)
                # body size: Word counts it in half-points; the template's default is 24 (12 pt)
                half = str(2 * FONT_PT).encode()
                data = data.replace(b'<w:sz w:val="24" />\n        <w:szCs w:val="24" />',
                                    b'<w:sz w:val="' + half + b'" />\n        <w:szCs w:val="' + half + b'" />', 1)
            elif item.filename == "word/document.xml":
                data = re.sub(rb"<w:sectPr\s*/>|<w:sectPr.*?</w:sectPr>", b"", data, flags=re.S)
                data = data.replace(b"</w:body>", sect.encode() + b"</w:body>")
            zout.writestr(item, data)
    src.unlink()


BORDERS = ("<w:tblBorders>" + "".join(
    f'<w:{side} w:val="single" w:sz="4" w:space="0" w:color="808080" />'
    for side in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>")


TBLPR_ORDER = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
               "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd",
               "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"]


def table_props(m):
    """A table's properties with borders added, in the order Word's schema requires."""
    items = re.findall(r"(<w:(\w+)\b[^>]*?(?:/>|>.*?</w:\2>))", m.group(1), flags=re.S)
    items = [(name, xml) for xml, name in items if name != "tblBorders"] + [("tblBorders", BORDERS)]
    items.sort(key=lambda it: TBLPR_ORDER.index(it[0]) if it[0] in TBLPR_ORDER else len(TBLPR_ORDER))
    return "<w:tblPr>" + "".join(xml for _, xml in items) + "</w:tblPr>"


def small_text(m):
    """10 pt text in a table, as in the PDF, written on each run so Google Docs keeps it. In a
    run's properties the size goes before any subscript or superscript setting (Word's schema
    order); runs inside equations are left as they are."""
    size = '<w:sz w:val="20" /><w:szCs w:val="20" />'

    def run(r):
        props = r.group(1) or ""
        if "<w:vertAlign" in props:
            props = props.replace("<w:vertAlign", size + "<w:vertAlign", 1)
        else:
            props += size
        return "<w:r><w:rPr>" + props + "</w:rPr>"
    return re.sub(r"<w:r>(?:<w:rPr>(.*?)</w:rPr>)?", run, m.group(0), flags=re.S)


def for_google_docs(path):
    """Write table formatting into each table itself, because Google Docs (File > Open > Upload)
    keeps direct formatting but not all of Word's table-style formatting: borders on every cell,
    a shaded bold header row, and left alignment written as "left" (pandoc writes "start", a
    newer value that older importers do not read)."""
    tmp = path.with_suffix(".tmp.docx")
    path.rename(tmp)
    with zipfile.ZipFile(tmp) as zin, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                doc = data.decode("utf-8")
                doc = doc.replace('<w:jc w:val="start" />', '<w:jc w:val="left" />')
                # cover paragraphs: centering and spacing written on each paragraph
                doc = doc.replace('<w:pStyle w:val="CoverTitle" />',
                                  '<w:pStyle w:val="CoverTitle" /><w:spacing w:before="2160" w:after="480" '
                                  'w:line="480" w:lineRule="auto" /><w:jc w:val="center" />')
                doc = doc.replace('<w:pStyle w:val="Cover" />',
                                  '<w:pStyle w:val="Cover" /><w:spacing w:before="0" w:after="0" '
                                  'w:line="480" w:lineRule="auto" /><w:jc w:val="center" />')
                doc = re.sub(r"<w:tblPr>(.*?)</w:tblPr>", table_props, doc, flags=re.S)

                def header(m):
                    row = m.group(0).replace(
                        "<w:tcPr />", '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="E7E6E6" /></w:tcPr>')
                    row = re.sub(r"<w:r>(?!<w:rPr>)", "<w:r><w:rPr></w:rPr>", row)
                    # bold goes after any run style or font, as Word's schema orders them
                    return re.sub(r"<w:rPr>((?:<w:rStyle [^>]*/>)?(?:<w:rFonts [^>]*/>)?)(?!<w:b />)",
                                  r"<w:rPr>\1<w:b />", row)
                doc = re.sub(r'<w:tr><w:trPr><w:tblHeader w:val="true" /></w:trPr>.*?</w:tr>', header,
                             doc, flags=re.S)
                doc = re.sub(r"<w:tbl>.*?</w:tbl>", small_text, doc, flags=re.S)
                data = doc.encode("utf-8")
            zout.writestr(item, data)
    tmp.unlink()


build = HERE / "_build_paper.md"
ref = HERE / "_reference.docx"
def cover(text):
    """The cover page laid out as its comment asks (APA student title page): centered and
    double-spaced, the bold title about 1.5 in down with one blank line under it."""
    paras = [b for b in re.split(r"\n\s*\n", re.sub(r"<!--.*?-->", "", text, flags=re.S)) if b.strip()]
    return ('::: {custom-style="Cover Title"}\n' + paras[0] + "\n:::\n\n"
            + "".join('::: {custom-style="Cover"}\n' + b + "\n:::\n\n" for b in paras[1:]))


build.write_text("".join((BREAK if f in NEW_PAGE_BEFORE else "\n\n")
                         + (cover(t) if f == "0_cover.md" else sized(t)) for f, t in parts))
try:
    reference_docx(ref)
    subprocess.run(["pandoc", str(build), "-o", str(HERE / "final_paper.docx"),
                    f"--reference-doc={ref}", f"--resource-path={HERE}"], check=True)
    for_google_docs(HERE / "final_paper.docx")
    html = HERE / "_final_paper.html"
    css = HERE / "_paper.css"
    css.write_text(f"body{{font-family:'{FONT}','Liberation Serif',serif;font-size:{FONT_PT}pt;line-height:1.15;"
                   f"max-width:{MAX_W}in;"
                   "margin:auto} table{border-collapse:collapse;font-size:10pt;margin:8px 0;width:100%}"
                   "td,th{border:1px solid #999;padding:3px 6px} img{display:block;margin:auto}"
                   "h2{margin-top:18px} code{font-size:10pt}"
                   "[data-custom-style='Cover Title']{text-align:center;margin-top:1.5in;margin-bottom:2.3em}"
                   "[data-custom-style='Cover Title'] p,[data-custom-style='Cover'] p{margin:0;line-height:2}"
                   "[data-custom-style='Cover']{text-align:center}")
    subprocess.run(["pandoc", str(build), "-s", "--mathml", "--embed-resources",
                    f"--resource-path={HERE}", "-c", str(css), "--metadata",
                    "pagetitle=Designing a Ski Resort for the Wasatch Peaks Ranch", "-o", str(html)],
                   check=True)
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{html}'); await p.waitForTimeout(800);
  await p.pdf({{ path: '{HERE / "final_paper.pdf"}', format: 'Letter', printBackground: true,
                margin: {{ top: '{MARGIN}in', bottom: '{MARGIN}in', left: '{MARGIN}in', right: '{MARGIN}in' }} }});
  await b.close();
}})();
"""
    subprocess.run(["node", "-e", js], check=True, cwd="/tmp")
finally:
    for f in (build, ref, HERE / "_final_paper.html", HERE / "_paper.css"):
        f.unlink(missing_ok=True)
print("wrote paper/final_paper.md, .docx and .pdf")
