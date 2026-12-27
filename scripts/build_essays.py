#!/usr/bin/env python3
"""Turn essays/source/*.md into essays/*.pdf, all in the same format.
Needs: pip install markdown, and Chrome or Chromium. Usage: python3 scripts/build_essays.py"""
import glob, os, re, shutil, subprocess, tempfile, html
import markdown
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = next(filter(None, map(shutil.which, ["google-chrome", "chromium", "chrome"])))
# Laid out like an APA paper: Arial 11, 1-inch margins, page number top right, indented paragraphs,
# centered bold headings, references on their own page. Linux has no Arial, so Chrome there uses
# Liberation Sans, which has the same letter widths.
CSS = """
@page{size:Letter;margin:1in;@top-right{content:counter(page);font:11pt Arial,"Liberation Sans",sans-serif;color:#000}}
body{font:11pt/1.5 Arial,"Liberation Sans",sans-serif;color:#000;margin:0}
h1,h2,h3{font-size:11pt;line-height:1.5;font-weight:700;break-after:avoid}
h1{text-align:center;margin:0 0 11pt}
.by{text-align:center;text-indent:0;margin:0}
.by+.by{margin-bottom:22pt}
h2{text-align:center;margin:14pt 0 5pt}
h3{margin:11pt 0 4pt}
p{margin:0 0 5pt;text-indent:.5in;orphans:2;widows:2}
ul{margin:0 0 5pt;padding-left:.5in}li{margin:0 0 4pt}li p{text-indent:0}
a{color:#000;text-decoration:underline;text-decoration-thickness:.5pt;text-underline-offset:1.5pt;overflow-wrap:anywhere}
.refs h2{break-before:page;margin-top:0}
.refs p{padding-left:.5in;text-indent:-.5in;break-inside:avoid}
.note{margin-top:22pt}.note p{text-indent:0}
"""
REF_SEP = "\n\n"
for src in sorted(glob.glob(os.path.join(ROOT, "essays/source/*.md"))):
    _, meta, body = open(src, encoding="utf8").read().split("---\n", 2)
    m = {k: v.strip().strip('"') for k, v in (l.split(":", 1) for l in meta.strip().split("\n"))}
    text, refs = body.split("## References\n")
    *refs, note = [p for p in refs.strip().split("\n\n") if p]
    md = lambda t: markdown.markdown(t)
    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>{html.escape(m['title'])}</title>
<meta name="author" content="{m['author']}"><style>{CSS}</style><h1>{html.escape(m['title'])}</h1>
<p class="by">{m['author']}</p><p class="by">{m['date']}</p>{md(text)}<div class="refs"><h2>References</h2>{md(REF_SEP.join(refs))}</div>
<div class="note">{md(note)}</div></html>"""
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "e.html"); open(page, "w", encoding="utf8").write(doc)
        out = os.path.join(ROOT, "essays", os.path.basename(src)[:-3] + ".pdf")
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--allow-file-access-from-files", "--no-pdf-header-footer",
                        "--virtual-time-budget=4000", f"--print-to-pdf={out}", "file://" + page], check=True, capture_output=True)
    print(os.path.relpath(out, ROOT))
