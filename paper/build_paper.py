"""Assemble the paper's section files into one paper, in the order of paper/outline.md, and convert it
for submission.

Run from the repository root (needs pandoc; the PDF also uses the pre-installed Chromium through
Playwright, as models/resort/analysis/report/build_report.py does):
    python3 paper/build_paper.py
Writes:
  paper/final_paper.md    the whole paper as one Markdown file (the readable source; do not edit it,
                          edit the section files and rebuild)
  paper/final_paper.docx  for import into Google Docs (File > Open > Upload); equations become Word
                          equations, figures are embedded
  paper/final_paper.pdf   for reading and checking the layout
In the .docx and .pdf, each of these starts on a new page: the table of contents, the AI Use
Statement, the Executive Summary, Section 1, the References and each appendix. Figures are scaled
to fit the page. The figure captions are the bold paragraphs under each figure, as in the sections.
"""
import re
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ORDER = [
    "0_cover.md", "0_table_of_contents.md", "0_ai_use_statement.md", "0_executive_summary.md",
    "1_key_terms.md", "2_assumptions.md", "3_data.md", "4_objective.md", "5_optimization.md",
    "6_results_and_ranking.md", "7_skier_mix.md", "8_strengths_weaknesses_conclusion.md",
    "references.md",
    "appendix_a_trail_width.md", "appendix_b_terrain.md", "appendix_c_weightings.md",
    "appendix_d_main_slopes.md", "appendix_e_ranking.md", "appendix_f_optimization_progress.md",
    "appendix_g_layout.md",
]
NEW_PAGE_BEFORE = {"0_table_of_contents.md", "0_ai_use_statement.md", "0_executive_summary.md",
                   "1_key_terms.md", "references.md"} | {f for f in ORDER if f.startswith("appendix")}
MAX_W, MAX_H = 6.5, 7.5      # largest figure size on a Letter page with 1 in margins (inches)

parts = [(f, (HERE / f).read_text().strip()) for f in ORDER]
(HERE / "final_paper.md").write_text(
    "<!-- Assembled by paper/build_paper.py from the section files; edit those, then rebuild. -->\n\n"
    + "\n\n".join(text for _, text in parts) + "\n")


def sized(text):
    """Empty alt text (the caption is the paragraph under the figure) and a width that fits the page."""
    def fix(m):
        path = m.group(2)
        w, h = Image.open(HERE / path).size
        width = min(MAX_W, MAX_H * w / h)
        return f"![]({path}){{width={width:.2f}in}}"
    return re.sub(r"!\[([^\]]*)\]\(([^)]+\.png)\)", fix, text)


BREAK = ('\n\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n\n'
         '```{=html}\n<div style="page-break-after: always"></div>\n```\n\n')
build = HERE / "_build_paper.md"
build.write_text("".join((BREAK if f in NEW_PAGE_BEFORE else "\n\n") + sized(t) for f, t in parts))
try:
    subprocess.run(["pandoc", str(build), "-o", str(HERE / "final_paper.docx"),
                    f"--resource-path={HERE}"], check=True)
    html = HERE / "_final_paper.html"
    css = HERE / "_paper.css"
    css.write_text("body{font-family:Arial,sans-serif;font-size:11pt;line-height:1.15;max-width:6.5in;"
                   "margin:auto} table{border-collapse:collapse;font-size:10pt;margin:8px 0}"
                   "td,th{border:1px solid #999;padding:3px 6px} img{display:block;margin:auto}"
                   "h2{margin-top:18px} code{font-size:10pt}")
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
                margin: {{ top: '1in', bottom: '1in', left: '1in', right: '1in' }} }});
  await b.close();
}})();
"""
    subprocess.run(["node", "-e", js], check=True, cwd="/tmp")
finally:
    for f in (build, HERE / "_final_paper.html", HERE / "_paper.css"):
        f.unlink(missing_ok=True)
print("wrote paper/final_paper.md, .docx and .pdf")
