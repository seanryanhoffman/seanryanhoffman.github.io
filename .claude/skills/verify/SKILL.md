---
name: verify
description: Look at the website the way a visitor would, to prove a change works beyond scripts/check.sh. Use before calling a change to the site done.
---
1. `bash scripts/check.sh`.
2. Serve the folder: `python3 -m http.server 8000`, then open http://localhost:8000/ in the browser.
3. Look at the whole page at 1280 and 390 pixels wide: nothing scrolls sideways, every picture loads. Drag the Lojprob slider and read the sentence it makes.
4. If an essay changed, rebuild it and open the PDF: check the title, page breaks and that a few links work.
5. After pushing, open https://seanryanhoffman.github.io/ and click each link once.
