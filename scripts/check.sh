#!/bin/bash
# The whole check: the Stop hook runs it at the end of cloud sessions and CI runs it on every
# push and PR. Needs only node; takes about a second.
set -uo pipefail
cd "$(dirname "$0")/.."
node - <<'JS'
const fs = require('fs'), path = require('path'), vm = require('vm');
let bad = 0; const fail = m => { console.log(m); bad = 1; };
const html = fs.readFileSync('index.html', 'utf8');

// Inline scripts parse.
for (const m of html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)) {
  try { new vm.Script(m[1]); } catch (e) { fail('index.html script: ' + e.message); }
}
// Every local link, picture and font exists; every #link has a target; every picture has alt text.
const refs = [...html.matchAll(/(?:href|src)="([^"]+)"|url\(([^)"']+)\)/g)].map(m => m[1] || m[2]);
for (const r of refs) {
  if (/^(https?:|data:)/.test(r)) continue;
  if (r[0] === '#') { if (!html.includes(`id="${r.slice(1)}"`)) fail('no target for ' + r); continue; }
  if (!fs.existsSync(r)) fail('index.html points to a missing file: ' + r);
}
for (const m of html.matchAll(/<img\b[^>]*>/g)) if (!/alt="[^"]+"/.test(m[0])) fail('picture without alt text: ' + m[0].slice(0, 80));

// Every essay has the same parts, a PDF, and a link on the page.
for (const f of fs.readdirSync('essays/source')) {
  const s = fs.readFileSync('essays/source/' + f, 'utf8'), pdf = 'essays/' + f.replace(/\.md$/, '.pdf');
  if (!/^---\ntitle: .+\nauthor: .+\ndate: .+\n---\n/.test(s)) fail(f + ': needs title, author and date at the top');
  if (!s.includes('\n## References\n')) fail(f + ': needs a "## References" section');
  if (/umasslowell\.idm/.test(s)) fail(f + ': a link only works when signed in to the library');
  if (!fs.existsSync(pdf)) fail(pdf + ' is missing: run scripts/build_essays.py');
  if (!html.includes(pdf)) fail(pdf + ' is not linked from the page');
}
// The page is public: no phone number, email or home town.
if (/\b\d{3}[-. ]\d{3}[-. ]\d{4}\b|mailto:|[\w.]+@[\w-]+\.\w+/.test(html)) fail('index.html has a phone number or email address');
console.log(bad ? 'Some checks failed.' : 'All checks passed.');
process.exit(bad);
JS
