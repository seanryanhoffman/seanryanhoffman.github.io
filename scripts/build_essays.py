#!/usr/bin/env python3
"""Turn essays/source/*.md into essays/*.pdf, all in the same format.
Needs: pip install markdown, and Chrome or Chromium. Usage: python3 scripts/build_essays.py"""
import glob, os, re, shutil, subprocess, tempfile, html
import markdown
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = next(filter(None, map(shutil.which, ["google-chrome", "chromium", "chrome"])))
CSS = """
@font-face{font-family:Newsreader;font-weight:200 800;src:url(file://%(r)s/fonts/newsreader.woff2)}
@font-face{font-family:Newsreader;font-style:italic;font-weight:200 800;src:url(file://%(r)s/fonts/newsreader-italic.woff2)}
@page{size:Letter;margin:1in 1.1in;@bottom-center{content:counter(page);font:10pt Newsreader,Georgia,serif;color:#555}}
body{font:11.5pt/1.5 Newsreader,Georgia,serif;color:#111;margin:0;hyphens:manual}
h1{font-size:23pt;line-height:1.15;font-weight:500;margin:0 0 8pt;text-wrap:balance}
.by{margin:0 0 24pt;color:#444}
h2{font-size:15pt;line-height:1.25;font-weight:600;margin:20pt 0 6pt;break-after:avoid}
h3{font-size:12pt;line-height:1.3;font-weight:600;font-style:italic;margin:14pt 0 4pt;break-after:avoid}
p{margin:0 0 9pt;orphans:2;widows:2}
ul{margin:0 0 9pt;padding-left:16pt}li{margin:0 0 5pt}
a{color:#1d4f8c;text-decoration:underline;text-underline-offset:2px;overflow-wrap:anywhere}
.refs p{padding-left:26pt;text-indent:-26pt;margin-bottom:7pt;break-inside:avoid}
.note{margin-top:18pt;color:#444}
""" % {"r": ROOT}
REF_SEP = "\n\n"
for src in sorted(glob.glob(os.path.join(ROOT, "essays/source/*.md"))):
    _, meta, body = open(src, encoding="utf8").read().split("---\n", 2)
    m = {k: v.strip().strip('"') for k, v in (l.split(":", 1) for l in meta.strip().split("\n"))}
    text, refs = body.split("## References\n")
    *refs, note = [p for p in refs.strip().split("\n\n") if p]
    md = lambda t: markdown.markdown(t)
    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>{html.escape(m['title'])}</title>
<meta name="author" content="{m['author']}"><style>{CSS}</style><h1>{html.escape(m['title'])}</h1>
<p class="by">{m['author']}, {m['date']}</p>{md(text)}<h2>References</h2><div class="refs">{md(REF_SEP.join(refs))}</div>
<div class="note">{md(note)}</div></html>"""
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "e.html"); open(page, "w", encoding="utf8").write(doc)
        out = os.path.join(ROOT, "essays", os.path.basename(src)[:-3] + ".pdf")
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--allow-file-access-from-files", "--no-pdf-header-footer",
                        "--virtual-time-budget=4000", f"--print-to-pdf={out}", "file://" + page], check=True, capture_output=True)
    print(os.path.relpath(out, ROOT))
