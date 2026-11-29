#!/usr/bin/env python3
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(HERE, "rows.json")))

labels = ["All headline", "Single-turn", "Multi-turn", "Time-sensitive", "Not time-sensitive", "Claude-written", "Codex-written"]
vals = {(f, l): (n, u, lo, hi) for f, l, n, u, lo, hi in rows}

W, H = 980, 520
left, top, right, bottom = 250, 46, 40, 60
plot_w = W - left - right
plot_h = H - top - bottom
maxu = 0.55
bar_h = 16
group_h = plot_h / len(labels)

def x(v): return left + (v / maxu) * plot_w

def esc(s): return html.escape(str(s))

parts = []
for i, lab in enumerate(labels):
    y0 = top + i * group_h + 8
    parts.append(f'<text x="{left-16}" y="{y0+bar_h+4}" text-anchor="end" class="lab">{esc(lab)}</text>')
    for j, (fam, color) in enumerate((("opus", "#c9451b"), ("codex", "#2f6b4f"))):
        n, u, lo, hi = vals[(fam, lab)]
        yy = y0 + j * (bar_h + 4)
        parts.append(f'<rect x="{left}" y="{yy}" width="{x(u)-left:.1f}" height="{bar_h}" rx="2" fill="{color}" opacity="{0.92 if j==0 else 0.82}"/>')
        parts.append(f'<line x1="{x(lo):.1f}" x2="{x(hi):.1f}" y1="{yy+bar_h/2}" y2="{yy+bar_h/2}" stroke="#16150f" stroke-width="1.4" opacity=".55"/>')
        parts.append(f'<line x1="{x(lo):.1f}" x2="{x(lo):.1f}" y1="{yy+3}" y2="{yy+bar_h-3}" stroke="#16150f" stroke-width="1.4" opacity=".55"/>')
        parts.append(f'<line x1="{x(hi):.1f}" x2="{x(hi):.1f}" y1="{yy+3}" y2="{yy+bar_h-3}" stroke="#16150f" stroke-width="1.4" opacity=".55"/>')
        parts.append(f'<text x="{x(u)+6:.1f}" y="{yy+bar_h-4}" class="val">{u:.3f}</text>')

# grid
grid = []
for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
    grid.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top}" y2="{H-bottom}" stroke="#d8d1bf" stroke-width="1"/>')
    grid.append(f'<text x="{x(v):.1f}" y="{H-bottom+18}" text-anchor="middle" class="tick">{v:.2f}</text>')
grid.append(f'<line x1="{x(0.50):.1f}" x2="{x(0.50):.1f}" y1="{top}" y2="{H-bottom}" stroke="#c9451b" stroke-width="1.6" stroke-dasharray="5 4"/>')
grid.append(f'<text x="{x(0.50)-6:.1f}" y="{top-12}" text-anchor="end" class="tick" fill="#c9451b">0.50 bar</text>')

svg = f'''<svg viewBox="0 0 {W} {H}" role="img" aria-label="U-total by stratum, Opus and Codex judges">
<rect width="{W}" height="{H}" fill="#fbf9f3"/>
{''.join(grid)}
{''.join(parts)}
<text x="{left}" y="{H-18}" class="tick">U-total (floor-adjusted, equal weights). Bars: point estimate; whiskers: 95% item bootstrap.</text>
</svg>'''

table = "".join(
    f"<tr><td>{esc(l)}</td><td>{vals[('opus',l)][0]}</td><td>{vals[('opus',l)][1]:.3f}</td><td>[{vals[('opus',l)][2]:.3f}, {vals[('opus',l)][3]:.3f}]</td>"
    f"<td>{vals[('codex',l)][0]}</td><td>{vals[('codex',l)][1]:.3f}</td><td>[{vals[('codex',l)][2]:.3f}, {vals[('codex',l)][3]:.3f}]</td></tr>"
    for l in labels)

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 16 16%22><rect width=%2216%22 height=%2216%22 fill=%22%23c9451b%22/></svg>">
<title>The missing strata in RatLab's headline — poidh #1520 audit</title>
<style>
:root{{--paper:#f4f1e8;--card:#fbf9f3;--ink:#16150f;--muted:#6f6a5d;--line:#d8d1bf;--accent:#c9451b;--green:#2f6b4f;--serif:"Iowan Old Style",Palatino,Georgia,serif;--mono:ui-monospace,Menlo,Consolas,monospace}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}}
.wrap{{max-width:1080px;margin:0 auto;padding:44px 28px 70px}}
.kicker{{font:11px var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--accent);margin:0 0 12px}}
h1{{font-family:var(--serif);font-size:clamp(36px,5vw,58px);line-height:1.02;letter-spacing:-.035em;margin:0 0 18px;max-width:20ch}}
h1 em{{color:var(--muted);font-style:italic}}
.lede{{font-size:18px;max-width:78ch;color:#34312a;margin:0 0 28px}}
.meta{{display:flex;gap:18px;flex-wrap:wrap;font:11px var(--mono);color:var(--muted);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:10px 0;margin-bottom:30px}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:18px 0;box-shadow:0 1px 0 rgba(22,21,15,.04)}}
.box h2{{font-family:var(--serif);font-size:23px;margin:0 0 8px;letter-spacing:-.02em}}
.box p{{margin:0 0 10px}}.box p:last-child{{margin-bottom:0}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.kpi{{border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--card)}}
.kpi .k{{font:10px var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}}
.kpi .v{{font-family:var(--serif);font-size:30px;line-height:1.1;margin-top:4px}}
.kpi .s{{font-size:12.5px;color:var(--muted)}}
.chart{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin:22px 0}}
svg{{width:100%;height:auto;display:block}}
.lab{{font:12px -apple-system,Arial,sans-serif;fill:#16150f}}
.val{{font:10px var(--mono);fill:#34312a}}
.tick{{font:10px var(--mono);fill:#6f6a5d}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px}}
th,td{{text-align:left;padding:8px 8px;border-bottom:1px solid var(--line)}}
th{{font:10px var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:500}}
td:nth-child(3),td:nth-child(4),td:nth-child(6),td:nth-child(7){{font-family:var(--mono);font-size:12px}}
.note{{font-size:13px;color:var(--muted)}}
code{{font:12px var(--mono);background:#ebe6d8;padding:2px 5px;border-radius:4px}}
a{{color:var(--accent)}}ul{{margin:8px 0 0;padding-left:20px}}li{{margin:5px 0}}
@media(max-width:760px){{.grid{{grid-template-columns:1fr}}h1{{max-width:none}}}}
</style></head><body><div class="wrap">
<p class="kicker">poidh #1520 · independent audit · 2026-11-29</p>
<h1>The missing strata in RatLab's <em>0.165 / 0.242</em></h1>
<p class="lede">The DEVICE-FINAL headline is a pooled number. The ruler's own data card says the eight multi-turn items and the time-sensitive items are reported separately as well as inside U (19 of 75; 18 in the 71-item headline). They are not. Recomputing them from the four public judgment files shows a <strong>nearly 2× gap</strong> that the pooled number hides — and the below-0.50 verdict survives every stratum.</p>
<div class="meta"><span>public data only</span><span>no judge calls</span><span>4 judgment files · 71 items · 2 seeds · 2 families</span><span>repro: <code>python3 repro.py</code></span></div>

<div class="grid">
  <div class="kpi"><div class="k">Multi-turn vs single-turn (Opus)</div><div class="v">0.103 vs 0.180</div><div class="s">8 items, 11.3% of the headline weight; 43% lower</div></div>
  <div class="kpi"><div class="k">Multi-turn vs single-turn (Codex)</div><div class="v">0.143 vs 0.257</div><div class="s">same 8 items; 44% lower</div></div>
  <div class="kpi"><div class="k">Time-sensitive vs not (Opus / Codex)</div><div class="v">0.124 / 0.181</div><div class="s">vs 0.187 / 0.262 on the other 53</div></div>
  <div class="kpi"><div class="k">Writer family (Opus / Codex)</div><div class="v">0.206/0.275 · 0.130/0.205</div><div class="s">Claude-written 39 vs Codex-written 32</div></div>
</div>

<div class="chart">{svg}</div>

<div class="box">
<h2>What the record says, and what it reports</h2>
<p><code>bench/v0.4/DATASET_CARD.md</code> (Known limits) says: “Time-sensitive items (19) … Report U with and without them (BENCH-RULER R-D4)” and “Multi-turn (8) reported separately as well as inside U.” <code>DEVICE-FINAL.md</code> reports the pooled U, the win/tie counts, and a FACT-AVAIL split — but no multi-turn row and no time-sensitive row. The closest is one sentence in <code>llms.txt</code> that mentions the 7 location items in prose.</p>
<p>The pooled number is therefore a weighted mix of very different strata. The eight multi-turn conversations are the weakest: the phone's follow-up turns lose the source grounding (the trace for <code>cw-034</code> turn 3 answers “the Alhambra is older” and cites a passage about US dollars), and the stratum scores roughly half the single-turn rate under both families. A reader of the headline cannot see that.</p>
</div>

<div class="box">
<h2>Every stratum, both families</h2>
<table><thead><tr><th>Stratum</th><th>n</th><th>Opus U</th><th>95% CI</th><th>n</th><th>Codex U</th><th>95% CI</th></tr></thead><tbody>{table}</tbody></table>
<p class="note">Equal-weight U, both presentation orders combined, seeds 42+43 averaged per item; 95% percentile bootstrap resampling items (3,000 draws, seed 11). The published <code>m1_agg.py</code> uses health weights and zeroes the five refusals, so the pooled points here are 0.172 / 0.244 vs the published 0.165 / 0.242; the stratum contrast is unchanged. Full method and code: <a href="repro.py">repro.py</a>.</p>
</div>

<div class="box">
<h2>Does this rescue the app?</h2>
<p>No. The highest stratum upper bound is 0.347 (Codex, Claude-written), still far below 0.50. The verdict “below the bar” is robust. What changes is the <em>description</em>: 0.165 is not a single property of the phone; it is a pool over an easier single-turn set and a much harder multi-turn set, and over two writer families. Report the strata, then target the weakest one: carry the previous turn's kept passages and entities into the follow-up query, and gate the fallback on relevance rather than an empty result list. That is the same fix the follow-up audit (claim 9576) specifies; this page supplies the missing stratum table that makes the priority legible.</p>
</div>

<div class="box">
<h2>Reproduce</h2>
<p><code>python3 repro.py</code> downloads the four public judgment files and the frozen <code>items.jsonl</code>, then prints the table above. No judge calls, no model, no private data. Files: <a href="rows.json">rows.json</a> · <a href="repro.py">repro.py</a>.</p>
<p class="note">Sources: <a href="https://huggingface.co/datasets/r4topunk/boar-traces">r4topunk/boar-traces</a> (judgments), <a href="https://github.com/r4topunk/boar-bench">r4topunk/boar-bench</a> (items, data card), <a href="https://github.com/r4topunk/boar-research">r4topunk/boar-research</a> (DEVICE-FINAL.md, m1.json). Independent audit; not affiliated with the author.</p>
</div>
</div></body></html>'''

open(os.path.join(HERE, "index.html"), "w").write(page)
print("wrote index.html", len(page))
