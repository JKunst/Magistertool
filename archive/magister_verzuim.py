#!/usr/bin/env python3
"""
Magister Verzuimoverzicht - Mentor H4C
======================================
Vereisten:  pip install playwright python-dotenv
            playwright install chromium

Configureer .env (zet dit bestand NAAST dit script):
    MAGISTER_SCHOOL=corderius
    MAGISTER_USERNAME=jouw.gebruikersnaam
    MAGISTER_PASSWORD=jouwwachtwoord
    OUTPUT_DIR=C:/Users/kunstj/Downloads   # optioneel

Gebruik:    python magister_verzuim.py
"""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import json, os, sys
from datetime import date, timedelta
from pathlib import Path

# ── Config ─────────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / '.env')
except ImportError:
    pass

SCHOOL   = os.getenv('MAGISTER_SCHOOL', 'corderius')
USERNAME = os.getenv('MAGISTER_USERNAME')
PASSWORD = os.getenv('MAGISTER_PASSWORD')
OUTPUT   = Path(os.getenv('OUTPUT_DIR', str(Path.home() / 'Downloads')))

if not USERNAME or not PASSWORD:
    sys.exit('❌  Zet MAGISTER_USERNAME en MAGISTER_PASSWORD in .env')

BASE  = f'https://{SCHOOL}.magister.net'
today = date.today()
begin = date(today.year, today.month, 1).isoformat()   # 1e van deze maand
einde = today.isoformat()

# ── Login ───────────────────────────────────────────────────────────────────
def do_login(page):
    """Open browser zichtbaar — log zelf in, script wacht."""
    print('Browser geopend — log in op Magister en wacht tot het dashboard laadt.')
    print('Het script gaat dan automatisch verder.')
    page.goto(BASE, wait_until='domcontentloaded')
    # Wacht tot je op het dashboard bent (max 2 minuten)
    page.wait_for_url(f'**{SCHOOL}.magister.net/op/**', timeout=120000)
    print('Ingelogd, data ophalen...')
# ── Data ophalen ─────────────────────────────────────────────────────────────
def fetch_all(page):
    def api_get(url):
        return page.evaluate(f"""async () => {{
            const r = await fetch('{url}');
            return r.json();
        }}""")

    print('Leerlingenlijst ophalen...')
    students = api_get(
        f'{BASE}/api/leerlingen/zoeken?q=**&rol=Mentor&orderby=achternaam%20asc'
    ).get('items', [])
    print(f'   {len(students)} leerlingen gevonden')

    all_data = {}
    for s in students:
        naam = ' '.join(filter(None, [
            s.get('roepnaam'), s.get('tussenvoegsel'), s.get('achternaam')
        ]))
        print(f'   {naam}')
        result = api_get(
            f"{BASE}/api/m6/leerlingen/{s['id']}/verantwoordingen"
            f"?begin={begin}&einde={einde}"
        ).get('items', [])

        entries = []
        for item in result:
            afspraak = item.get('afspraak') or {}
            lesuur   = afspraak.get('lesuur') or {}
            dt_begin = afspraak.get('begin') or ''
            for v in item.get('verantwoordingen', []):
                entries.append({
                    'date':    dt_begin[:10] if dt_begin else v['moment'][:10],
                    'time':    dt_begin[11:16] if dt_begin else v['moment'][11:16],
                    'code':    v['reden']['code'],
                    'period':  lesuur.get('begin'),
                    'subject': afspraak.get('omschrijving', ''),
                })
        all_data[naam] = entries

    return all_data
# ── HTML genereren ────────────────────────────────────────────────────────────
COLORS = {
    'ZI': ('#bfdbfe','#1d4ed8'), 'A':  ('#fecaca','#991b1b'),
    'SP': ('#fde68a','#92400e'), 'TA': ('#e9d5ff','#6b21a8'),
    'AO': ('#a7f3d0','#065f46'), 'SI': ('#bae6fd','#075985'),
    'L':  ('#fbcfe8','#9d174d'), 'SC': ('#fed7aa','#9a3412'),
    'BV': ('#bbf7d0','#14532d'), 'BO': ('#f3e8ff','#581c87'),
    'BR': ('#e2e8f0','#334155'), 'SA': ('#fecdd3','#881337'),
}
NL_DAY   = ['ma','di','wo','do','vr','za','zo']
NL_MONTH = ['','jan','feb','mrt','apr','mei','jun','jul','aug','sep','okt','nov','dec']

def fmt_date(ds):
    from datetime import date as d
    dt = d.fromisoformat(ds)
    return f'{NL_DAY[dt.weekday()]} {dt.day} {NL_MONTH[dt.month]}'

def week_monday(ds):
    from datetime import date as d
    dt = d.fromisoformat(ds)
    return (dt - timedelta(days=dt.weekday())).isoformat()

def fmt_week(wk):
    from datetime import date as d
    mon = d.fromisoformat(wk)
    fri = mon + timedelta(days=4)
    return f'{mon.day}–{fri.day} {NL_MONTH[fri.month]}'

def chip(e):
    bg, fg = COLORS.get(e['code'], ('#e2e8f0','#334155'))
    period = f"{e['period']}e uur" if e['period'] else e['time']
    subj = e['subject'] or ''
    tip = f"{subj} · {period}" if subj else period
    return (f'<span class="chip" style="background:{bg};color:{fg}" title="{tip}">'
            f'<strong>{e["code"]}</strong> <span class="cl">{period}</span></span>')

def generate_html(all_data, generated_on):
    # Groepeer per week
    week_map = {}
    for name, entries in all_data.items():
        for e in entries:
            wk = week_monday(e['date'])
            week_map.setdefault(wk, {}).setdefault(name, {}).setdefault(e['date'], []).append(e)

    weeks = sorted(week_map)

    def student_card(name, date_map):
        total = sum(len(v) for v in date_map.values())
        counts = {}
        for es in date_map.values():
            for e in es:
                counts[e['code']] = counts.get(e['code'], 0) + 1
        count_html = ' '.join(
            f'<span style="background:{COLORS.get(c,("#e2e8f0","#475569"))[0]};'
            f'color:{COLORS.get(c,("#e2e8f0","#475569"))[1]};'
            f'padding:1px 5px;border-radius:8px;font-size:.68rem;font-weight:700">'
            f'{c}×{n}</span>'
            for c, n in sorted(counts.items())
        )
        day_rows = ''
        for dt in sorted(date_map, reverse=True):
            chips = ''.join(chip(e) for e in sorted(date_map[dt], key=lambda x: x['time']))
            day_rows += (f'<div class="day-row">'
                        f'<span class="dl">{fmt_date(dt)}</span>'
                        f'<span class="chips">{chips}</span></div>')
        return (f'<div class="card">'
                f'<div class="card-hd"><span class="sn">{name}</span>'
                f'<span class="st">{total}×</span></div>'
                f'<div class="cc">{count_html}</div>'
                f'{day_rows}</div>')

    tab_btns = ''
    tab_divs = ''
    for i, wk in enumerate(weeks):
        active = ' active' if i == len(weeks)-1 else ''
        label  = fmt_week(wk)
        tab_btns += f'<button class="tab{active}" onclick="sw(\'{wk}\')" id="b{wk}">{label}</button>'

        week_students = week_map[wk]
        # Sorteer op meeste registraties
        sorted_students = sorted(
            week_students.items(),
            key=lambda x: -sum(len(v) for v in x[1].values())
        )
        cards = ''.join(student_card(n, dm) for n, dm in sorted_students)
        total_reg = sum(len(e) for dm in week_students.values() for e in dm.values())
        tab_divs += (f'<div class="tc{active}" id="t{wk}">'
                    f'<div class="ws">{len(week_students)} leerling(en) · {total_reg} registraties</div>'
                    f'<div class="grid">{cards}</div></div>')

    legend = ' '.join(
        f'<span class="li" style="background:{bg};color:{fg}">{code}</span>'
        for code, (bg, fg) in COLORS.items()
    )

    return f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="UTF-8">
<title>Verzuimoverzicht H4C – {NL_MONTH[today.month].capitalize()} {today.year}</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f1f5f9;color:#1e293b;font-size:13px}}
header{{background:linear-gradient(135deg,#1e40af,#2563eb);color:white;padding:14px 20px;display:flex;align-items:center;justify-content:space-between}}
header h1{{font-size:1.1rem;font-weight:700}}header p{{opacity:.75;font-size:.75rem;margin-top:2px}}
.main{{max-width:1300px;margin:0 auto;padding:16px}}
.tabs{{display:flex;gap:2px;flex-wrap:wrap;border-bottom:2px solid #cbd5e1;margin-bottom:14px}}
.tab{{padding:7px 16px;border:none;background:transparent;cursor:pointer;font-size:.8rem;color:#64748b;border-radius:5px 5px 0 0;border-bottom:2px solid transparent;margin-bottom:-2px;font-family:inherit;transition:all .12s}}
.tab:hover{{background:#e2e8f0;color:#1e293b}}
.tab.active{{color:#1d4ed8;border-bottom-color:#1d4ed8;font-weight:700;background:#dbeafe}}
.tc{{display:none}}.tc.active{{display:block}}
.ws{{font-size:.75rem;color:#64748b;margin-bottom:10px;padding:5px 10px;background:#e2e8f0;border-radius:5px;display:inline-block}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:10px}}
.card{{background:white;border-radius:8px;box-shadow:0 1px 3px rgba(0,0,0,.08);overflow:hidden;border:1px solid #e2e8f0}}
.card-hd{{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;background:#f8fafc;border-bottom:1px solid #e2e8f0}}
.sn{{font-weight:700;font-size:.88rem}}.st{{font-weight:800;font-size:.88rem;color:#64748b;background:#e2e8f0;padding:1px 7px;border-radius:10px}}
.cc{{padding:5px 12px 4px;display:flex;gap:4px;flex-wrap:wrap;border-bottom:1px solid #f1f5f9}}
.day-row{{display:flex;align-items:flex-start;gap:6px;padding:5px 12px;border-bottom:1px solid #f8fafc}}
.day-row:last-child{{border-bottom:none}}
.dl{{min-width:72px;font-size:.75rem;color:#64748b;font-weight:600;padding-top:3px;white-space:nowrap}}
.chips{{display:flex;flex-wrap:wrap;gap:4px}}
.chip{{display:inline-flex;align-items:center;gap:3px;padding:2px 7px;border-radius:12px;font-size:.72rem;cursor:default;white-space:nowrap}}
.chip strong{{font-weight:800;font-size:.7rem}}.cl{{opacity:.85;font-size:.68rem}}
.leg{{margin-top:14px;display:flex;flex-wrap:wrap;gap:5px;align-items:center}}
.leg-label{{font-size:.72rem;color:#64748b;font-weight:600}}
.li{{display:inline-block;padding:2px 8px;border-radius:9px;font-size:.7rem;font-weight:800}}
@media(max-width:600px){{.grid{{grid-template-columns:1fr}}}}
@media print{{.tabs{{display:none}}.tc{{display:block!important}}.grid{{grid-template-columns:repeat(2,1fr)}}}}
</style></head>
<body>
<header>
  <div><h1>📋 Verzuimoverzicht H4C</h1>
  <p>{NL_MONTH[today.month].capitalize()} {today.year} · Mentoroverzicht · Gegenereerd {fmt_date(generated_on)} {today.year}</p></div>
  <div style="font-size:.75rem;opacity:.75;text-align:right">Hover op blokje<br>voor vakinfo</div>
</header>
<div class="main">
  <div class="tabs">{tab_btns}</div>
  {tab_divs}
  <div class="leg"><span class="leg-label">Codes:</span>{legend}</div>
</div>
<script>
function sw(wk){{
  document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.tc').forEach(c=>c.classList.remove('active'));
  document.getElementById('b'+wk).classList.add('active');
  document.getElementById('t'+wk).classList.add('active');
}}
</script></body></html>"""

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        context = browser.new_context()
        page    = context.new_page()

        do_login(page)

        print(f'\n📅  Periode: {begin} t/m {einde}')
        all_data = fetch_all(page)
        browser.close()

    print('\n🔨  HTML genereren...')
    html = generate_html(all_data, today.isoformat())
    out  = OUTPUT / f'verzuim_H4C_{today.isoformat()}.html'
    out.write_text(html, encoding='utf-8')
    print(f'✅  Opgeslagen: {out}')

if __name__ == '__main__':
    main()
