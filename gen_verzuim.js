// Run this in the browser console to get the full JSON data blob
// Then call generateHTML(data) with it

function generateHTML(data) {
  // data = { studentName: [ { date, code, time, period, subject }, ... ] }

  const codeColors = {
    'ZI': { bg: '#dbeafe', border: '#3b82f6', label: 'Ziek' },
    'A':  { bg: '#fee2e2', border: '#ef4444', label: 'Absent' },
    'SP': { bg: '#fef3c7', border: '#f59e0b', label: 'Spijbelen' },
    'TA': { bg: '#f3e8ff', border: '#a855f7', label: 'Te laat' },
    'AO': { bg: '#d1fae5', border: '#10b981', label: 'Arts/Ortho' },
    'SI': { bg: '#e0f2fe', border: '#0284c7', label: 'Ziek (SI)' },
    'L':  { bg: '#fce7f3', border: '#ec4899', label: 'Laat' },
    'VR': { bg: '#f0fdf4', border: '#22c55e', label: 'Vrijstelling' },
  };

  // Collect all dates and group by week
  const allEntries = [];
  for (const [name, entries] of Object.entries(data)) {
    for (const e of entries) {
      allEntries.push({ ...e, student: name });
    }
  }

  // Determine weeks
  const dates = [...new Set(allEntries.map(e => e.date))].sort();

  function getWeekKey(dateStr) {
    const d = new Date(dateStr);
    // Get Monday of the week
    const day = d.getDay();
    const diff = d.getDate() - day + (day === 0 ? -6 : 1);
    const mon = new Date(d.setDate(diff));
    return mon.toISOString().split('T')[0];
  }

  const weekMap = {};
  for (const entry of allEntries) {
    const wk = getWeekKey(entry.date);
    if (!weekMap[wk]) weekMap[wk] = [];
    weekMap[wk].push(entry);
  }

  const weeks = Object.keys(weekMap).sort();

  const nlDay = { 0:'zo', 1:'ma', 2:'di', 3:'wo', 4:'do', 5:'vr', 6:'za' };
  const nlMonth = ['','jan','feb','mrt','apr','mei','jun','jul','aug','sep','okt','nov','dec'];

  function fmtDate(dateStr) {
    const d = new Date(dateStr + 'T00:00:00');
    return `${nlDay[d.getDay()]} ${d.getDate()} ${nlMonth[d.getMonth()+1]}`;
  }

  function fmtWeekLabel(wkStr) {
    const mon = new Date(wkStr + 'T00:00:00');
    const fri = new Date(mon); fri.setDate(mon.getDate() + 4);
    return `${mon.getDate()} – ${fri.getDate()} ${nlMonth[fri.getMonth()+1]}`;
  }

  // Build tab content
  let tabHeaders = '';
  let tabContents = '';

  weeks.forEach((wk, idx) => {
    const entries = weekMap[wk];
    const label = fmtWeekLabel(wk);
    const active = idx === weeks.length - 1; // last (current) week active by default

    tabHeaders += `<button class="tab-btn${active ? ' active' : ''}" onclick="switchTab('${wk}')" id="btn-${wk}">${label}</button>`;

    // Group by date then sort by time
    const byDate = {};
    for (const e of entries) {
      if (!byDate[e.date]) byDate[e.date] = [];
      byDate[e.date].push(e);
    }
    const sortedDates = Object.keys(byDate).sort();

    let tableRows = '';
    let rowCount = 0;
    for (const date of sortedDates) {
      const dayEntries = byDate[date].sort((a, b) => a.time.localeCompare(b.time));
      dayEntries.forEach((e, i) => {
        const c = codeColors[e.code] || { bg: '#f3f4f6', border: '#9ca3af', label: e.code };
        const badge = `<span class="badge" style="background:${c.bg};border:1.5px solid ${c.border};color:${c.border}">${e.code}</span>`;
        const dateCell = i === 0
          ? `<td rowspan="${dayEntries.length}" class="date-cell">${fmtDate(date)}</td>`
          : '';
        tableRows += `<tr class="${rowCount % 2 === 0 ? 'even' : 'odd'}">
          ${dateCell}
          <td>${e.student}</td>
          <td>${badge} ${c.label}</td>
          <td>${e.time}${e.period ? ' · ' + e.period : ''}</td>
          <td class="subject">${e.subject || '<span class="dimmed">—</span>'}</td>
        </tr>`;
        if (i === dayEntries.length - 1) rowCount++;
      });
    }

    const totalStudents = [...new Set(entries.map(e => e.student))].length;
    const totalEntries = entries.length;

    tabContents += `<div class="tab-content${active ? ' active' : ''}" id="tab-${wk}">
      <div class="week-summary">
        <strong>${totalEntries} registraties</strong> · ${totalStudents} leerling(en)
      </div>
      <table>
        <thead><tr><th>Datum</th><th>Leerling</th><th>Code</th><th>Tijdstip</th><th>Vak</th></tr></thead>
        <tbody>${tableRows}</tbody>
      </table>
    </div>`;
  });

  // Legend
  const legendHTML = Object.entries(codeColors).map(([code, c]) =>
    `<span class="legend-item" style="background:${c.bg};border:1.5px solid ${c.border};color:${c.border}">${code} = ${c.label}</span>`
  ).join('');

  return `<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8">
<title>Verzuimoverzicht H4C – Juni 2026</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f8fafc; color: #1e293b; }
  header { background: #1d4ed8; color: white; padding: 18px 24px; display: flex; align-items: center; gap: 16px; }
  header h1 { font-size: 1.3rem; font-weight: 600; }
  header .subtitle { opacity: 0.75; font-size: 0.85rem; margin-top: 2px; }
  .main { max-width: 1100px; margin: 0 auto; padding: 20px; }
  .tabs { display: flex; gap: 4px; flex-wrap: wrap; margin-bottom: 16px; border-bottom: 2px solid #e2e8f0; padding-bottom: 0; }
  .tab-btn { padding: 8px 18px; border: none; background: transparent; cursor: pointer; font-size: 0.88rem; color: #64748b; border-radius: 6px 6px 0 0; border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all .15s; }
  .tab-btn:hover { background: #e2e8f0; color: #1e293b; }
  .tab-btn.active { color: #1d4ed8; border-bottom-color: #1d4ed8; font-weight: 600; background: #eff6ff; }
  .tab-content { display: none; }
  .tab-content.active { display: block; }
  .week-summary { font-size: 0.82rem; color: #64748b; margin-bottom: 12px; padding: 8px 12px; background: #f1f5f9; border-radius: 6px; }
  table { width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.1); }
  th { background: #f8fafc; padding: 10px 14px; text-align: left; font-size: 0.78rem; color: #64748b; text-transform: uppercase; letter-spacing: .05em; border-bottom: 1px solid #e2e8f0; }
  td { padding: 9px 14px; font-size: 0.88rem; border-bottom: 1px solid #f1f5f9; vertical-align: middle; }
  tr:last-child td { border-bottom: none; }
  tr.even td { background: white; }
  tr.odd td { background: #fafafa; }
  .date-cell { font-weight: 600; color: #374151; white-space: nowrap; vertical-align: top; padding-top: 11px; }
  .badge { display: inline-block; padding: 1px 7px; border-radius: 12px; font-size: 0.75rem; font-weight: 700; white-space: nowrap; }
  .subject { color: #374151; }
  .dimmed { color: #cbd5e1; }
  .legend { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 20px; }
  .legend-item { display: inline-block; padding: 3px 10px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }
  @media print { .tabs { display: none; } .tab-content { display: block !important; } }
</style>
</head>
<body>
<header>
  <div>
    <h1>📋 Verzuimoverzicht H4C</h1>
    <div class="subtitle">Juni 2026 · Mentor overzicht · Gegenereerd op di 23 jun 2026</div>
  </div>
</header>
<div class="main">
  <div class="tabs">${tabHeaders}</div>
  ${tabContents}
  <div class="legend">${legendHTML}</div>
</div>
<script>
function switchTab(wk) {
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
  document.getElementById('btn-' + wk).classList.add('active');
  document.getElementById('tab-' + wk).classList.add('active');
}
</script>
</body>
</html>`;
}

module.exports = { generateHTML };
