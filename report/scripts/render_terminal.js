// Renders a captured terminal transcript (text file) as a terminal-window PNG.
// The text is reproduced verbatim; only optional line ranges are selected.
// Usage: node render_terminal.js <transcript.txt> <out.png> "<window title>" [ranges e.g. "1-6,70-97"]
// Omitted ranges are shown as an explicit "[... N lines omitted ...]" marker.
const fs = require('fs');
const { chromium } = require('playwright');

const [src, out, title, ranges] = process.argv.slice(2);
let all = fs.readFileSync(src, 'utf8').replace(/\s+$/, '').split('\n');
let lines = all;
if (ranges) {
  lines = [];
  let prevEnd = 0;
  for (const r of ranges.split(',')) {
    let [a, b] = r.split('-').map(Number); b = b || all.length;
    if (a - 1 > prevEnd) lines.push(`\u0000[... ${a - 1 - prevEnd} lines omitted ...]`);
    lines.push(...all.slice(a - 1, b)); prevEnd = b;
  }
  if (prevEnd < all.length) lines.push(`\u0000[... ${all.length - prevEnd} lines omitted ...]`);
}

const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const body = lines.map(l => {
  if (l.startsWith('\u0000')) return `<span class="om">${esc(l.slice(1))}</span>`;
  const m = l.match(/^((?:root@[\w-]+:\/# )|(?:host\$ ))(.*)$/);
  if (m) return `<span class="p">${esc(m[1])}</span><span class="c">${esc(m[2])}</span>`;
  if (/Rule: \d+ \(level (1\d)\)/.test(l) || /level\":1\d/.test(l)) return `<span class="hi">${esc(l)}</span>`;
  return esc(l);
}).join('\n');

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;padding:16px;background:#fff;font-family:"DejaVu Sans Mono",monospace}
.win{width:720px;border-radius:8px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.25);background:#1d2128}
.bar{background:#3a3f4a;color:#d7dae0;font:13px "DejaVu Sans",sans-serif;padding:7px 12px;display:flex;align-items:center}
.dot{width:11px;height:11px;border-radius:50%;margin-right:6px;display:inline-block}
.t{margin-left:10px}
pre{margin:0;padding:12px 14px;color:#d7dae0;font-size:12.5px;line-height:1.38;white-space:pre-wrap;word-break:break-all}
.p{color:#7fc4a8;font-weight:bold}.c{color:#ffffff;font-weight:bold}.hi{color:#f0a36b}.om{color:#8a93a3;font-style:italic}
</style></head><body><div class="win" id="w"><div class="bar">
<span class="dot" style="background:#e0605a"></span><span class="dot" style="background:#e0b84f"></span><span class="dot" style="background:#6cbf5f"></span>
<span class="t">${esc(title)}</span></div><pre>${body}</pre></div></body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 760, height: 600 }, deviceScaleFactor: 2 });
  await p.setContent(html);
  await (await p.$('#w')).screenshot({ path: out });
  await b.close();
})();
