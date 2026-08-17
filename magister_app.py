#!/usr/bin/env python3
"""
Magister Verzuimoverzicht — Streamlit webapp
Login in apart venster (MFA/SSO OK).
- Mentorgroep: kies mtu-groep → ~25 verzuim-calls
- Teamleider:  parallel batch-fetch alle leerlingen → geaggregeerd dashboard

pip install streamlit playwright
python -m playwright install chromium
streamlit run magister_app.py
"""

import re
import json
import streamlit as st
import streamlit.components.v1 as components
import threading
import time
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
from datetime import date, timedelta
from collections import defaultdict

# ── Instellingen ──────────────────────────────────────────────────────────────
SCHOOL      = 'corderius'
BASE        = f'https://{SCHOOL}.magister.net'
today       = date.today()
# Standaardperiode: laatste 2 weken (14 dagen incl. vandaag)
begin       = (today - timedelta(days=13)).isoformat()
einde       = today.isoformat()
BATCH_SIZE  = 20   # parallel fetches voor teamleider-view



NL_DAY   = ['ma','di','wo','do','vr','za','zo']
NL_MONTH = ['','jan','feb','mrt','apr','mei','jun',
            'jul','aug','sep','okt','nov','dec']
COLORS   = {
    'ZI':('#bfdbfe','#1d4ed8'), 'A': ('#fecaca','#991b1b'),
    'SP':('#fde68a','#92400e'), 'TA':('#e9d5ff','#6b21a8'),
    'AO':('#a7f3d0','#065f46'), 'SI':('#bae6fd','#075985'),
    'L': ('#fbcfe8','#9d174d'), 'SC':('#fed7aa','#9a3412'),
    'BV':('#bbf7d0','#14532d'), 'BO':('#f3e8ff','#581c87'),
    'BR':('#e2e8f0','#334155'), 'SA':('#fecdd3','#881337'),
}

def mtu_label(code):
    m = re.match(r'([a-z])(\d+)mtu(\d+)', code, re.I)
    if m:
        return f'{m.group(1).upper()}{m.group(2)} MTU {m.group(3)}'
    return code.upper()

def afdeling(student):
    """Bepaal afdeling op basis van studies of klas."""
    for src in [student.get('studies', []), student.get('klassen', [])]:
        for val in src:
            c = val[0].upper() if val else ''
            if c in ('H', 'M', 'V', 'A'):
                return c
    return '?'

AFDELING_NAAM = {'H': 'Havo', 'M': 'Mavo', 'V': 'Vwo', 'A': 'Atheneum', '?': 'Overig'}

# ── Worker-thread ─────────────────────────────────────────────────────────────
def worker(shared):
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=False,
                args=['--window-size=1200,820', '--window-position=60,60']
            )
            context = browser.new_context()
            page    = context.new_page()

            # ── Login ─────────────────────────────────────────────────────────
            shared['state'] = 'login'
            shared['msg']   = 'Log in op Magister in het geopende venster...'
            page.goto(BASE, wait_until='domcontentloaded')
            try:
                page.wait_for_url(f'**{SCHOOL}.magister.net/op/**', timeout=600_000)
            except PWTimeout:
                shared['state'] = 'error'
                shared['error'] = 'Time-out na 10 minuten.'
                browser.close()
                return

            shared['msg'] = 'Ingelogd! Leerlingen ophalen...'
            try:
                page.wait_for_load_state('networkidle', timeout=5000)
            except Exception:
                pass

            # ── API helpers ───────────────────────────────────────────────────
            def api(url):
                escaped = url.replace("'", "\\'")
                result = page.evaluate(f"""async () => {{
                    try {{
                        const sig = AbortSignal.timeout(8000);
                        const r = await fetch('{escaped}', {{signal: sig}});
                        if (r.status === 204) return {{}};
                        const t = await r.text();
                        if (!t || !t.trim()) return {{}};
                        try {{ return JSON.parse(t); }}
                        catch(e) {{ return {{ _error: t.slice(0,200), _status: r.status }}; }}
                    }} catch(e) {{ return {{ _error: String(e), _status: 0 }}; }}
                }}""")
                if isinstance(result, dict) and '_error' in result:
                    print(f'[api] {url}: status={result.get("_status")} {result.get("_error","")[:80]}')
                return result if isinstance(result, dict) else {}

            def api_batch(student_ids):
                """Fetch verzuim voor meerdere leerlingen tegelijk via Promise.all."""
                ids_js = json.dumps(student_ids)
                b = shared.get('begin', begin)
                e = shared.get('einde', einde)
                return page.evaluate(f"""async () => {{
                    const ids = {ids_js};
                    const b = '{b}', e = '{e}';
                    return await Promise.all(ids.map(id =>
                        fetch('/api/m6/leerlingen/'+id+'/verantwoordingen?begin='+b+'&einde='+e,
                              {{signal: AbortSignal.timeout(10000)}})
                        .then(r => r.json())
                        .then(d => ({{id, items: d.items || []}}) )
                        .catch(() => ({{id, items: []}}))
                    ));
                }}""")

            def parse_entries(items):
                entries = []
                for item in items:
                    afspraak = item.get('afspraak') or {}
                    lesuur   = afspraak.get('lesuur') or {}
                    dt       = afspraak.get('begin') or ''
                    for v in item.get('verantwoordingen', []):
                        entries.append({
                            'date':    dt[:10]   if dt else v['moment'][:10],
                            'time':    dt[11:16] if dt else v['moment'][11:16],
                            'code':    v['reden']['code'],
                            'period':  lesuur.get('begin'),
                            'subject': afspraak.get('omschrijving', ''),
                        })
                return entries

            # ── Leerlingen cachen ──────────────────────────────────────────────
            all_students, skip = [], 0
            while True:
                batch = api(
                    f'{BASE}/api/leerlingen/zoeken?q=**&orderby=achternaam%20asc'
                    f'&top=100&skip={skip}'
                ).get('items', [])
                if not batch:
                    break
                all_students.extend(batch)
                shared['msg'] = f'Leerlingen ophalen... {len(all_students)}'
                if len(batch) < 100:
                    break
                skip += 100

            own_students = api(
                f'{BASE}/api/leerlingen/zoeken?q=**&rol=Mentor&orderby=achternaam%20asc'
            ).get('items', [])

            mtu_codes = sorted({
                lg for s in all_students
                for lg in s.get('lesgroepen', [])
                if 'mtu' in lg.lower()
            })

            # Index op id voor snelle lookup
            student_by_id = {s['id']: s for s in all_students}

            shared['all_students']  = all_students
            shared['own_students']  = own_students
            shared['mtu_codes']     = mtu_codes
            shared['student_by_id'] = student_by_id
            shared['state']         = 'ready'
            shared['msg']           = 'Kies een mentorgroep of open het teamleiderdashboard...'

            # ── Trigger-loop ───────────────────────────────────────────────────
            while True:
                while not shared.get('trigger') and not shared.get('quit'):
                    time.sleep(0.3)
                if shared.get('quit'):
                    context.close()
                    return

                trigger = shared.pop('trigger')
                ttype   = trigger.get('type', 'mtu')
                print(f'[worker] trigger ontvangen: type={ttype} label={trigger.get("label","?")} mtu={trigger.get("mtu","")}')

                # ── Mentorgroep ────────────────────────────────────────────────
                if ttype == 'mtu':
                    shared['state'] = 'fetching'
                    docent_naam = ''

                    if trigger.get('own'):
                        students  = shared['own_students']
                        groep_tag = trigger.get('label', 'Eigen mentorgroep')
                    else:
                        mtu_code = trigger['mtu']
                        students = [s for s in all_students
                                    if mtu_code in s.get('lesgroepen', [])]
                        groep_tag = trigger.get('label', mtu_code)

                        # Docent opzoeken — één poging, niet fataal als het mislukt
                        try:
                            lg_resp = api(f'{BASE}/api/lesgroepen/zoeken?q={mtu_code}')
                            print(f'[lesgroep] keys={list(lg_resp.keys())[:8]} '
                                  f'items={len(lg_resp.get("items",[]))}')
                            candidates = lg_resp.get('items', [])
                            if not candidates and 'id' in lg_resp:
                                candidates = [lg_resp]
                            for lg in candidates:
                                docenten = (lg.get('docenten') or lg.get('medewerkers')
                                            or lg.get('vakdocenten') or [])
                                namen = [' '.join(filter(None, [
                                    d.get('roepnaam'), d.get('tussenvoegsel'), d.get('achternaam')
                                ])) for d in docenten]
                                namen = [n for n in namen if n]
                                if namen:
                                    docent_naam = ', '.join(namen)
                                    break
                        except Exception as ex:
                            print(f'[lesgroep] fout: {ex}')

                    if not students:
                        shared['fetch_error'] = f'Geen leerlingen gevonden voor {groep_tag}.'
                        shared['state']       = 'ready'
                        continue

                    # Parallel batch-fetch — snel
                    shared['msg'] = f'{len(students)} leerlingen, verzuim ophalen...'
                    naam_by_id = {
                        s['id']: ' '.join(filter(None, [
                            s.get('roepnaam'), s.get('tussenvoegsel'), s.get('achternaam')
                        ])) for s in students
                    }
                    all_data = {}
                    for i in range(0, len(students), BATCH_SIZE):
                        batch   = students[i:i + BATCH_SIZE]
                        results = api_batch([s['id'] for s in batch])
                        if isinstance(results, list):
                            for r in results:
                                sid  = r.get('id')
                                naam = naam_by_id.get(sid, str(sid))
                                all_data[naam] = parse_entries(r.get('items', []))
                        shared['msg'] = (f'Verzuim: {min(i+BATCH_SIZE, len(students))}'
                                         f'/{len(students)}...')

                    shared['data']        = all_data
                    shared['groep_tag']   = groep_tag
                    shared['docent_naam'] = docent_naam
                    shared['n_students']  = len(students)
                    shared['state']       = 'done'

                # ── Teamleider-dashboard ───────────────────────────────────────
                elif ttype == 'teamleider':
                    shared['state']    = 'fetching_tl'
                    shared['tl_total'] = len(all_students)
                    shared['tl_done_count'] = 0

                    # Leerlingen groeperen op afdeling
                    tl_data   = {}   # id → {naam, afdeling, entries}
                    all_ids   = [s['id'] for s in all_students]
                    id_to_info = {
                        s['id']: {
                            'naam': ' '.join(filter(None, [
                                s.get('roepnaam'), s.get('tussenvoegsel'), s.get('achternaam')
                            ])),
                            'afdeling': afdeling(s),
                        }
                        for s in all_students
                    }

                    for i in range(0, len(all_ids), BATCH_SIZE):
                        if shared.get('quit') or shared.get('trigger'):
                            break
                        batch_ids = all_ids[i:i + BATCH_SIZE]
                        results   = api_batch(batch_ids)
                        if isinstance(results, list):
                            for r in results:
                                sid     = r.get('id')
                                entries = parse_entries(r.get('items', []))
                                info    = id_to_info.get(sid, {})
                                tl_data[sid] = {
                                    'naam':      info.get('naam', str(sid)),
                                    'afdeling':  info.get('afdeling', '?'),
                                    'entries':   entries,
                                }
                        shared['tl_done_count'] = min(i + BATCH_SIZE, len(all_ids))
                        shared['msg'] = (
                            f'Teamleider: {shared["tl_done_count"]}/{len(all_ids)} '
                            f'leerlingen verwerkt...'
                        )

                    if shared.get('trigger'):
                        # Nieuwe trigger binnengekomen, sla tl-data tijdelijk op
                        # en verwerk de trigger in de volgende iteratie
                        shared['tl_data'] = tl_data
                        shared['state']   = 'tl_done'
                        # Zet trigger terug zodat de loop hem oppakt
                        # (die staat al in shared['trigger'])
                        continue

                    shared['tl_data'] = tl_data
                    shared['state']   = 'tl_done'

    except Exception as e:
        import traceback
        shared['state'] = 'error'
        shared['error'] = f'{e}\n{traceback.format_exc()[-300:]}'


# ── HTML mentorgroep ──────────────────────────────────────────────────────────
def fmt_date(ds):
    dt = date.fromisoformat(ds)
    return f'{NL_DAY[dt.weekday()]} {dt.day} {NL_MONTH[dt.month]}'

def week_monday(ds):
    dt = date.fromisoformat(ds)
    return (dt - timedelta(days=dt.weekday())).isoformat()

def fmt_week(wk):
    mon = date.fromisoformat(wk)
    fri = mon + timedelta(days=4)
    return f'{mon.day}–{fri.day} {NL_MONTH[fri.month]}'

def fmt_period(begin_iso, einde_iso):
    b = date.fromisoformat(begin_iso)
    e = date.fromisoformat(einde_iso)
    if b.month == e.month and b.year == e.year:
        return f'{b.day}–{e.day} {NL_MONTH[e.month]} {e.year}'
    return f'{b.day} {NL_MONTH[b.month]} – {e.day} {NL_MONTH[e.month]} {e.year}'

def chip(e):
    bg, fg = COLORS.get(e['code'], ('#e2e8f0', '#334155'))
    period  = f"{e['period']}e uur" if e['period'] else e['time']
    tip     = f"{e['subject']} · {period}" if e['subject'] else period
    return (f'<span class="chip" style="background:{bg};color:{fg}" title="{tip}">'
            f'<strong>{e["code"]}</strong>'
            f'<span class="cl"> {period}</span></span>')

def generate_mentor_html(all_data, groep_tag, docent_naam='', periode=''):
    week_map = {}
    for name, entries in all_data.items():
        for e in entries:
            wk = week_monday(e['date'])
            week_map.setdefault(wk, {}).setdefault(name, {}).setdefault(e['date'], []).append(e)

    weeks = sorted(week_map)
    if not weeks:
        return '<p style="font-family:sans-serif;padding:20px">Geen verzuim gevonden.</p>'

    def student_card(name, date_map):
        total  = sum(len(v) for v in date_map.values())
        counts = {}
        for es in date_map.values():
            for e in es:
                counts[e['code']] = counts.get(e['code'], 0) + 1
        count_html = ' '.join(
            f'<span style="background:{COLORS.get(c,("#e2e8f0","#475569"))[0]};'
            f'color:{COLORS.get(c,("#e2e8f0","#475569"))[1]};'
            f'padding:1px 5px;border-radius:8px;font-size:.68rem;font-weight:700">'
            f'{c}×{n}</span>' for c, n in sorted(counts.items())
        )
        rows = ''.join(
            f'<div class="day-row"><span class="dl">{fmt_date(dt)}</span>'
            f'<span class="chips">{"".join(chip(e) for e in sorted(dm, key=lambda x:x["time"]))}'
            f'</span></div>'
            for dt, dm in sorted(date_map.items(), reverse=True)
        )
        return (f'<div class="card"><div class="card-hd"><span class="sn">{name}</span>'
                f'<span class="st">{total}×</span></div>'
                f'<div class="cc">{count_html}</div>{rows}</div>')

    tab_btns = tab_divs = ''
    for i, wk in enumerate(weeks):
        active   = ' active' if i == len(weeks) - 1 else ''
        ws       = week_map[wk]
        sorted_s = sorted(ws.items(), key=lambda x: -sum(len(v) for v in x[1].values()))
        cards    = ''.join(student_card(n, dm) for n, dm in sorted_s)
        total_r  = sum(len(e) for dm in ws.values() for e in dm.values())
        tab_btns += (f'<button class="tab{active}" onclick="sw(\'{wk}\')" id="b{wk}">'
                     f'{fmt_week(wk)}</button>')
        tab_divs += (f'<div class="tc{active}" id="t{wk}">'
                     f'<div class="ws">{len(ws)} leerling(en) · {total_r} registraties</div>'
                     f'<div class="grid">{cards}</div></div>')

    legend = ' '.join(
        f'<span class="li" style="background:{bg};color:{fg}">{code}</span>'
        for code, (bg, fg) in COLORS.items()
    )
    periode_txt = periode or fmt_period(begin, einde)
    sub  = f'mentor: {docent_naam}  ·  ' if docent_naam else ''

    return f"""<!DOCTYPE html><html lang="nl"><head><meta charset="UTF-8">
<title>Verzuimoverzicht {groep_tag}</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
      background:#f1f5f9;color:#1e293b;font-size:13px}}
header{{background:linear-gradient(135deg,#1e40af,#2563eb);color:white;
        padding:14px 20px}}
header h1{{font-size:1.1rem;font-weight:700}}
header p{{opacity:.75;font-size:.75rem;margin-top:2px}}
.main{{max-width:1300px;margin:0 auto;padding:16px}}
.tabs{{display:flex;gap:2px;flex-wrap:wrap;border-bottom:2px solid #cbd5e1;margin-bottom:14px}}
.tab{{padding:7px 16px;border:none;background:transparent;cursor:pointer;font-size:.8rem;
      color:#64748b;border-radius:5px 5px 0 0;border-bottom:2px solid transparent;
      margin-bottom:-2px;font-family:inherit;transition:all .12s}}
.tab:hover{{background:#e2e8f0}}.tab.active{{color:#1d4ed8;border-bottom-color:#1d4ed8;
      font-weight:700;background:#dbeafe}}
.tc{{display:none}}.tc.active{{display:block}}
.ws{{font-size:.75rem;color:#64748b;margin-bottom:10px;padding:5px 10px;
     background:#e2e8f0;border-radius:5px;display:inline-block}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:10px}}
.card{{background:white;border-radius:8px;box-shadow:0 1px 3px rgba(0,0,0,.08);
       overflow:hidden;border:1px solid #e2e8f0}}
.card-hd{{display:flex;justify-content:space-between;align-items:center;
          padding:8px 12px;background:#f8fafc;border-bottom:1px solid #e2e8f0}}
.sn{{font-weight:700;font-size:.88rem}}.st{{font-weight:800;font-size:.88rem;
     color:#64748b;background:#e2e8f0;padding:1px 7px;border-radius:10px}}
.cc{{padding:5px 12px 4px;display:flex;gap:4px;flex-wrap:wrap;
     border-bottom:1px solid #f1f5f9;min-height:26px}}
.day-row{{display:flex;align-items:flex-start;gap:6px;padding:5px 12px;
          border-bottom:1px solid #f8fafc}}.day-row:last-child{{border-bottom:none}}
.dl{{min-width:72px;font-size:.75rem;color:#64748b;font-weight:600;
     padding-top:3px;white-space:nowrap}}
.chips{{display:flex;flex-wrap:wrap;gap:4px}}
.chip{{display:inline-flex;align-items:center;gap:3px;padding:2px 7px;
       border-radius:12px;font-size:.72rem;cursor:default;white-space:nowrap}}
.chip strong{{font-weight:800;font-size:.7rem}}.cl{{opacity:.85;font-size:.68rem}}
.leg{{margin-top:14px;display:flex;flex-wrap:wrap;gap:5px;align-items:center}}
.leg-label{{font-size:.72rem;color:#64748b;font-weight:600}}
.li{{display:inline-block;padding:2px 8px;border-radius:9px;font-size:.7rem;font-weight:800}}
</style></head><body>
<header><h1>Verzuimoverzicht — {groep_tag}</h1>
<p>{sub}Periode: {periode_txt}</p></header>
<div class="main"><div class="tabs">{tab_btns}</div>{tab_divs}
<div class="leg"><span class="leg-label">Codes:</span>{legend}</div></div>
<script>function sw(wk){{
  document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.tc').forEach(c=>c.classList.remove('active'));
  document.getElementById('b'+wk).classList.add('active');
  document.getElementById('t'+wk).classList.add('active');
}}</script></body></html>"""


# ── HTML teamleider-dashboard ─────────────────────────────────────────────────
def generate_tl_html(tl_data, periode=''):
    """Geaggregeerd overzicht per afdeling."""
    periode_txt = periode or fmt_period(begin, einde)

    # Alles aggregeren
    by_afd = defaultdict(list)   # afd → [{naam, entries}]
    for sid, info in tl_data.items():
        by_afd[info['afdeling']].append(info)

    def week_bar(week_counts, max_count):
        """Eenvoudige CSS-balk per week."""
        if not week_counts or max_count == 0:
            return ''
        bars = ''
        for wk in sorted(week_counts):
            pct = int(week_counts[wk] / max_count * 100)
            bars += (f'<div class="bar-row"><span class="bar-label">{fmt_week(wk)}</span>'
                     f'<div class="bar-wrap"><div class="bar" style="width:{pct}%"></div>'
                     f'<span class="bar-val">{week_counts[wk]}</span></div></div>')
        return bars

    def top10_cards(students_info):
        ranked = sorted(students_info, key=lambda x: -len(x['entries']))[:10]
        cards  = ''
        for r in ranked:
            if not r['entries']:
                continue
            counts = defaultdict(int)
            for e in r['entries']:
                counts[e['code']] += 1
            chips = ''.join(
                f'<span style="background:{COLORS.get(c,("#e2e8f0","#475569"))[0]};'
                f'color:{COLORS.get(c,("#e2e8f0","#475569"))[1]};padding:1px 6px;'
                f'border-radius:8px;font-size:.68rem;font-weight:700">{c}×{n}</span>'
                for c, n in sorted(counts.items(), key=lambda x: -x[1])
            )
            cards += (f'<div class="tc10"><span class="tc10-naam">{r["naam"]}</span>'
                      f'<span class="tc10-n">{len(r["entries"])}×</span>'
                      f'<div class="tc10-chips">{chips}</div></div>')
        return cards

    def top_vakken(students_info):
        vak_cnt = defaultdict(int)
        for s in students_info:
            for e in s['entries']:
                v = e.get('subject', '')
                if v:
                    vak_cnt[v] += 1
        top = sorted(vak_cnt.items(), key=lambda x: -x[1])[:8]
        if not top:
            return '<p style="color:#64748b;font-size:.8rem">Geen vakdata</p>'
        max_v = top[0][1]
        rows  = ''
        for vak, cnt in top:
            pct = int(cnt / max_v * 100)
            rows += (f'<div class="bar-row"><span class="bar-label">{vak}</span>'
                     f'<div class="bar-wrap"><div class="bar" style="width:{pct}%;'
                     f'background:#8b5cf6"></div>'
                     f'<span class="bar-val">{cnt}</span></div></div>')
        return rows

    afd_html = ''
    tab_btns = ''
    afds     = sorted(by_afd.keys(), key=lambda x: ['M','H','V','A','?'].index(x)
                      if x in ['M','H','V','A','?'] else 9)

    for i, afd in enumerate(afds):
        students_info = by_afd[afd]
        naam_afd  = AFDELING_NAAM.get(afd, afd)
        n_studs   = len(students_info)
        entries_all = [e for s in students_info for e in s['entries']]
        n_reg     = len(entries_all)
        n_met     = sum(1 for s in students_info if s['entries'])

        # Week-trendlijn
        wk_counts = defaultdict(int)
        for e in entries_all:
            wk_counts[week_monday(e['date'])] += 1
        max_wk = max(wk_counts.values(), default=1)

        # Aandacht: >5 registraties of code A >2x
        aandacht = [
            s for s in students_info
            if len(s['entries']) > 5
            or sum(1 for e in s['entries'] if e['code'] == 'A') > 2
        ]

        active = ' active' if i == 0 else ''
        tab_btns += (f'<button class="tab{active}" onclick="swafd(\'{afd}\')" id="tb{afd}">'
                     f'{naam_afd} ({n_studs})</button>')

        afd_html += f"""<div class="afd-panel{active}" id="afd{afd}">
  <div class="stat-row">
    <div class="stat"><div class="stat-n">{n_studs}</div><div class="stat-l">leerlingen</div></div>
    <div class="stat"><div class="stat-n">{n_reg}</div><div class="stat-l">registraties</div></div>
    <div class="stat"><div class="stat-n">{n_met}</div><div class="stat-l">met verzuim</div></div>
    <div class="stat"><div class="stat-n">{len(aandacht)}</div><div class="stat-l">aandacht</div></div>
  </div>
  <div class="two-col">
    <div>
      <h3>Trendlijn per week</h3>
      <div class="bars">{week_bar(wk_counts, max_wk)}</div>
    </div>
    <div>
      <h3>Meest verzuimde vakken</h3>
      <div class="bars">{top_vakken(students_info)}</div>
    </div>
  </div>
  <h3 style="margin:16px 0 8px">Top 10 meest verzuimende leerlingen</h3>
  <div class="top10">{top10_cards(students_info)}</div>
  {'<h3 style="margin:16px 0 8px;color:#dc2626">Leerlingen die aandacht behoeven</h3>'
   '<div class="top10">' + top10_cards(aandacht) + '</div>' if aandacht else ''}
</div>"""

    return f"""<!DOCTYPE html><html lang="nl"><head><meta charset="UTF-8">
<title>Teamleider Dashboard – {periode_txt}</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
      background:#f1f5f9;color:#1e293b;font-size:13px}}
header{{background:linear-gradient(135deg,#0f172a,#1e3a5f);color:white;padding:16px 20px}}
header h1{{font-size:1.15rem;font-weight:800}}
header p{{opacity:.65;font-size:.75rem;margin-top:3px}}
.main{{max-width:1300px;margin:0 auto;padding:16px}}
.tabs{{display:flex;gap:2px;flex-wrap:wrap;border-bottom:2px solid #cbd5e1;margin-bottom:16px}}
.tab{{padding:8px 18px;border:none;background:transparent;cursor:pointer;font-size:.82rem;
      color:#64748b;border-radius:5px 5px 0 0;border-bottom:2px solid transparent;
      margin-bottom:-2px;font-family:inherit;font-weight:600;transition:all .12s}}
.tab:hover{{background:#e2e8f0}}.tab.active{{color:#0f172a;border-bottom-color:#0f172a;
      background:#e2e8f0}}
.afd-panel{{display:none}}.afd-panel.active{{display:block}}
.stat-row{{display:flex;gap:12px;margin-bottom:16px;flex-wrap:wrap}}
.stat{{background:white;border-radius:8px;padding:14px 20px;flex:1;min-width:120px;
       border:1px solid #e2e8f0;text-align:center}}
.stat-n{{font-size:2rem;font-weight:800;color:#1e40af}}
.stat-l{{font-size:.72rem;color:#64748b;margin-top:2px}}
.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}}
.two-col > div{{background:white;border-radius:8px;padding:14px;border:1px solid #e2e8f0}}
h3{{font-size:.82rem;font-weight:700;color:#334155;margin-bottom:10px}}
.bars{{display:flex;flex-direction:column;gap:5px}}
.bar-row{{display:flex;align-items:center;gap:8px;font-size:.72rem}}
.bar-label{{min-width:90px;color:#64748b;white-space:nowrap;overflow:hidden;
            text-overflow:ellipsis;max-width:120px}}
.bar-wrap{{flex:1;display:flex;align-items:center;gap:5px;height:16px}}
.bar{{height:12px;background:#3b82f6;border-radius:3px;transition:width .3s;min-width:2px}}
.bar-val{{font-size:.68rem;color:#64748b;min-width:24px}}
.top10{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:8px}}
.tc10{{background:white;border-radius:7px;padding:10px 12px;border:1px solid #e2e8f0}}
.tc10-naam{{font-weight:700;font-size:.85rem;display:block}}
.tc10-n{{font-size:.75rem;color:#64748b;font-weight:600}}
.tc10-chips{{display:flex;flex-wrap:wrap;gap:3px;margin-top:5px}}
@media(max-width:700px){{.two-col{{grid-template-columns:1fr}}
  .stat-row{{flex-direction:column}}.top10{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>Teamleider Dashboard</h1>
<p>Periode: {periode_txt}
 · {sum(len(v) for v in by_afd.values())} leerlingen · {sum(len(e) for s in tl_data.values() for e in s['entries'])} registraties</p>
</header>
<div class="main">
  <div class="tabs">{tab_btns}</div>
  {afd_html}
</div>
<script>
function swafd(a){{
  document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.afd-panel').forEach(p=>p.classList.remove('active'));
  document.getElementById('tb'+a).classList.add('active');
  document.getElementById('afd'+a).classList.add('active');
}}
</script></body></html>"""


# ── Streamlit UI ──────────────────────────────────────────────────────────────
st.set_page_config(page_title='Magister Verzuimoverzicht', page_icon='📋', layout='wide')
st.title('📋 Magister Verzuimoverzicht')

if 'phase' not in st.session_state:
    st.session_state.phase  = 'idle'
    st.session_state.shared = {}

phase  = st.session_state.phase
shared = st.session_state.shared

# ── Idle ──────────────────────────────────────────────────────────────────────
if phase == 'idle':
    st.caption('Standaardperiode: laatste 2 weken (aanpasbaar na login). '
               'Login opent in een apart venster (MFA/SSO OK).')
    if st.button('Open Magister loginvenster', type='primary'):
        s = {}
        st.session_state.shared = s
        st.session_state.phase  = 'waiting_login'
        threading.Thread(target=worker, args=(s,), daemon=True).start()
        st.rerun()

# ── Wachten op login ──────────────────────────────────────────────────────────
elif phase == 'waiting_login':
    state = shared.get('state', 'login')
    if state == 'error':
        st.error(shared.get('error', ''))
        if st.button('Opnieuw'):
            st.session_state.phase = 'idle'
            st.rerun()
    elif state == 'ready':
        st.session_state.phase = 'select'
        st.rerun()
    else:
        st.info(f'⏳ {shared.get("msg", "...")}')
        if st.button('Annuleren'):
            shared['quit'] = True
            st.session_state.phase = 'idle'
            st.rerun()
        time.sleep(1); st.rerun()

# ── Selectie ──────────────────────────────────────────────────────────────────
elif phase == 'select':
    mtu_codes = shared.get('mtu_codes', [])

    opties = {'★ Eigen mentorgroep': {'own': True}}
    for code in mtu_codes:
        opties[mtu_label(code)] = {'own': False, 'mtu': code}

    # ── Periodekeuze ──────────────────────────────────────────────────────────
    default_begin = today - timedelta(days=13)   # laatste 2 weken
    pcol1, pcol2, pcol3 = st.columns([1, 1, 2])
    with pcol1:
        sel_begin = st.date_input('Van', value=default_begin, key='per_begin')
    with pcol2:
        sel_einde = st.date_input('Tot en met', value=today, key='per_einde')
    with pcol3:
        st.write(''); st.write('')
        snel = st.radio('Snelkeuze', ['Laatste 2 weken', 'Deze maand', 'Aangepast'],
                        horizontal=True, key='per_snel', label_visibility='collapsed')

    if snel == 'Laatste 2 weken':
        sel_begin, sel_einde = today - timedelta(days=13), today
    elif snel == 'Deze maand':
        sel_begin, sel_einde = date(today.year, today.month, 1), today

    if sel_begin > sel_einde:
        st.error('De begindatum ligt na de einddatum.')

    st.caption(f'Gekozen periode: {fmt_period(sel_begin.isoformat(), sel_einde.isoformat())}')

    def _set_period():
        shared['begin'] = sel_begin.isoformat()
        shared['einde'] = sel_einde.isoformat()

    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        keuze_label = st.selectbox(
            f'Mentorgroep ({len(mtu_codes)} mtu-groepen)',
            list(opties.keys()), key='mtu_sel'
        )
    with col2:
        st.write(''); st.write('')
        if st.button('Rapport ophalen', type='primary', use_container_width=True,
                     disabled=sel_begin > sel_einde):
            _set_period()
            keuze = opties[keuze_label]
            shared['trigger'] = {**keuze, 'type': 'mtu', 'label': keuze_label}
            st.session_state.phase = 'waiting_data'
            st.rerun()
    with col3:
        st.write(''); st.write('')
        if st.button('Teamleider Dashboard', use_container_width=True,
                     disabled=sel_begin > sel_einde):
            _set_period()
            shared['trigger'] = {'type': 'teamleider'}
            st.session_state.phase = 'waiting_tl'
            st.rerun()

# ── Wachten op mentorgroep-data ───────────────────────────────────────────────
elif phase == 'waiting_data':
    state = shared.get('state', '')
    if state == 'done':
        st.session_state.phase = 'done'
        st.session_state.pop('report_html', None)
        st.rerun()
    elif shared.get('fetch_error'):
        # Worker kon geen leerlingen vinden — terug naar selectie
        st.warning(shared.pop('fetch_error'))
        st.session_state.phase = 'select'
        st.rerun()
    else:
        # state kan hier 'ready', 'fetching', of '' zijn — gewoon wachten
        st.info(f'⏳ {shared.get("msg", "Data ophalen...")}')
        if st.button('Annuleren'):
            shared['quit'] = True
            st.session_state.phase = 'idle'
            st.rerun()
        time.sleep(1); st.rerun()

# ── Wachten op teamleider-data ────────────────────────────────────────────────
elif phase == 'waiting_tl':
    state = shared.get('state', '')
    total = shared.get('tl_total', 1)
    done  = shared.get('tl_done_count', 0)
    if state == 'tl_done':
        st.session_state.phase = 'tl_done'
        st.session_state.pop('tl_html', None)
        st.rerun()
    elif state == 'error':
        st.error(shared.get('error', ''))
        if st.button('Terug'):
            st.session_state.phase = 'select'; st.rerun()
    else:
        pct = int(done / total * 100) if total else 0
        st.info(f'⏳ {shared.get("msg", "Teamleider data ophalen...")}')
        st.progress(pct / 100)
        if st.button('Annuleren'):
            shared['quit'] = True
            st.session_state.phase = 'idle'
            st.rerun()
        time.sleep(1); st.rerun()

# ── Mentorgroep-rapport ───────────────────────────────────────────────────────
elif phase == 'done':
    all_data    = shared.get('data', {})
    groep_tag   = shared.get('groep_tag', '')
    docent_naam = shared.get('docent_naam', '')
    n           = shared.get('n_students', 0)

    periode = fmt_period(shared.get('begin', begin), shared.get('einde', einde))
    if 'report_html' not in st.session_state:
        st.session_state.report_html = generate_mentor_html(
            all_data, groep_tag, docent_naam, periode)
    html = st.session_state.report_html

    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        label = f'{groep_tag} — {n} leerlingen'
        if docent_naam:
            label += f' · mentor: {docent_naam}'
        st.success(label)
    with col2:
        if st.button('Andere groep', use_container_width=True):
            st.session_state.phase = 'select'; st.rerun()
    with col3:
        st.download_button('Download HTML', data=html,
            file_name=f'verzuim_{groep_tag.replace(" ","_")}_{today.isoformat()}.html',
            mime='text/html', use_container_width=True)

    components.html(html, height=780, scrolling=True)

# ── Teamleider-dashboard ──────────────────────────────────────────────────────
elif phase == 'tl_done':
    tl_data = shared.get('tl_data', {})

    periode = fmt_period(shared.get('begin', begin), shared.get('einde', einde))
    if 'tl_html' not in st.session_state:
        st.session_state.tl_html = generate_tl_html(tl_data, periode)
    html = st.session_state.tl_html

    n_met = sum(1 for v in tl_data.values() if v['entries'])
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        st.success(f'Teamleider Dashboard — {len(tl_data)} leerlingen, {n_met} met verzuim')
    with col2:
        if st.button('Terug naar groepen', use_container_width=True):
            st.session_state.phase = 'select'; st.rerun()
    with col3:
        st.download_button('Download HTML', data=html,
            file_name=f'teamleider_{today.isoformat()}.html',
            mime='text/html', use_container_width=True)

    components.html(html, height=820, scrolling=True)
