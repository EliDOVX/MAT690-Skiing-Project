#!/usr/bin/env bash
# Builds docs/plan/preliminary_plan.pdf from docs/plan/preliminary_plan.md.
# Run from the repository root:  bash docs/plan/build_preliminary_plan.sh
# Needs pandoc and Node with Playwright (Chromium). Steps:
#   1. pandoc turns the Markdown into one HTML page, with equations typeset by KaTeX (fetched from its CDN, so it needs network access);
#   2. headless Chromium prints that page to a letter-size PDF with page numbers.
set -euo pipefail
here="docs/plan"
tmp="$(mktemp -d)"
cat > "$tmp/style.css" <<'CSS'
body { font-family: "DejaVu Serif", Georgia, serif; font-size: 10.5pt; line-height: 1.42; color: #1a1a1a; max-width: none; margin: 0; }
header { text-align: center; margin: 1.2in 0 0.4in; }
header .title { font-size: 22pt; margin-bottom: 0.15in; }
header .subtitle { font-size: 12pt; color: #555; }
h1 { font-size: 15pt; border-bottom: 1.5px solid #335; padding-bottom: 3px; margin-top: 22pt; page-break-after: avoid; }
h2 { font-size: 12pt; margin-top: 14pt; page-break-after: avoid; color: #223; }
h1 + p, h2 + p { margin-top: 4pt; }
col { width: auto !important; }
table { table-layout: auto; border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 9.3pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 3pt 5pt; vertical-align: top; text-align: left; }
th { background: #eef0f5; }
pre { background: #f5f5f5; border: 1px solid #ddd; padding: 6pt 8pt; font-size: 9pt; page-break-inside: avoid; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 9pt; }
.katex-display { margin: 6pt 0; } .katex { font-size: 1.05em; }
li { margin: 2pt 0; }
CSS
pandoc "$here/preliminary_plan.md" -s --katex=https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/ --css "$tmp/style.css" --embed-resources \
  -M document-css=false -o "$tmp/plan.html"
cat > "$tmp/print.js" <<'JS'
const { chromium } = require('playwright');
(async () => {
  const [html, out] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + html); await p.waitForLoadState('networkidle'); await p.waitForTimeout(1500);
  await p.pdf({ path: out, format: 'Letter', printBackground: true,
    margin: { top: '0.8in', bottom: '0.8in', left: '0.85in', right: '0.85in' },
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8pt;width:100%;text-align:center;color:#777"><span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  await b.close();
})();
JS
NODE_PATH="$(npm root -g)" node "$tmp/print.js" "$tmp/plan.html" "$PWD/$here/preliminary_plan.pdf"
rm -rf "$tmp"
echo "wrote $here/preliminary_plan.pdf"
