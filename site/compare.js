(() => {
const R = __CMP__;
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const big = n => n == null ? '—' : n >= 1e9 ? '$' + (n / 1e9).toFixed(2) + 'B' : n >= 1e6 ? '$' + (n / 1e6).toFixed(1) + 'M' : n >= 1e3 ? '$' + Math.round(n / 1e3) + 'K' : '$' + Math.round(n);
const usd = n => n == null ? '—' : '$' + Math.round(n).toLocaleString('en-US');
const num = n => n == null ? '—' : Math.round(n).toLocaleString('en-US');
const COL = ['var(--s1)', 'var(--s2)', 'var(--s3)', 'var(--s4)', 'var(--s5)', '#4F7788', '#8C5B4A', '#3D7A6E', '#6B6E7D'];
const color = Object.fromEntries(R.map((r, i) => [r.k, COL[i % COL.length]]));
const KIND_LABEL = {county: 'County', schools: 'Schools', city: 'City'};
// [id, title, plain explanation, value fn(r, per), formatter, higherMeans]
const M = [
  ['pop', 'Residents', '2025 state estimate.', r => r.pop, num],
  ['budget', 'Budget', 'Total adopted budget, all funds.', (r, per) => per ? r.budget && r.pop && r.budget / r.pop : r.budget, (v, per) => per ? usd(v) : big(v), 'perable'],
  ['mills', 'Property tax rate', 'Mills: dollars of tax per $1,000 of taxable value.', r => r.kind === 'schools' ? null : r.mills, v => v == null ? '—' : v ? v + ' mills' : 'none'],
  ['levy', 'Property tax collected', 'What this government\'s property tax rate brings in.', (r, per) => per ? r.levy && r.pop && r.levy / r.pop : r.levy, (v, per) => per ? usd(v) : big(v), 'perable'],
  ['debt', 'Debt', 'Bonds, notes, loans and leases owed, latest audit.', (r, per) => per ? r.debt && r.pop && r.debt / r.pop : r.debt, (v, per) => per ? usd(v) : big(v), 'perable'],
  ['emp', 'Employees', 'Full-time equivalent staff.', (r, per) => per ? r.emp && r.pop && r.emp / r.pop * 1000 : r.emp, (v, per) => v == null ? '—' : per ? v.toFixed(1) : num(v), 'perable'],
  ['findings', 'Audit findings', 'Problems the outside auditor reported in the latest audit (repeats in brackets).', r => r.findings, (v, per, r) => v == null ? '—' : v + (r && r.repeats ? ` (${r.repeats} repeat)` : '')],
  ['split', 'Split votes', 'Share of recorded money votes that were not unanimous.', r => r.votes ? r.split / r.votes * 100 : null, (v, per, r) => v == null ? '—' : Math.round(v) + '% of ' + r.votes],
  ['bill', 'Typical utility bill', 'Monthly water and sewer (and garbage where the city bills it) at 5,000 gallons.', r => r.bill, v => v == null ? '—' : '$' + v.toFixed(2)],
  ['contracts', 'Major contracts', 'Contracts tracked on this site since October 2022. Coverage is fullest for Bay County and Panama City, thinner for small cities.', (r, per) => per ? r.contracts && r.pop && r.contracts / r.pop : r.contracts, (v, per) => per ? usd(v) : big(v), 'perable'],
  ['fema', 'Hurricane Michael money', 'FEMA rebuilding money obligated.', (r, per) => per ? r.fema && r.pop && r.fema / r.pop : r.fema, (v, per) => per ? usd(v) : big(v), 'perable'],
  ['cra', 'CRA spending documented', 'Redevelopment agency spending and awards documented on this site; records are more complete for some agencies than others.', (r, per) => per ? r.cra && r.pop && r.cra / r.pop : r.cra, (v, per) => per ? usd(v) : big(v), 'perable'],
];
const qs = new URLSearchParams(location.search);
let sel = new Set((qs.get('g') || '').split(',').filter(k => R.some(r => r.k === k)));
if (sel.size === 1) R.filter(r => r.kind === R.find(x => x.k === [...sel][0]).kind && r.kind === 'city').forEach(r => sel.add(r.k));
if (!sel.size) R.filter(r => r.kind === 'city').forEach(r => sel.add(r.k));
function chips() {
  $('cmpChips').innerHTML = R.map(r => `<button type="button" class="chip" data-k="${r.k}" aria-pressed="${sel.has(r.k)}" style="--dot:${color[r.k]}"><span class="dot"></span>${esc(r.n)}</button>`).join('');
}
function drawBench(rows) {
  const box = $('cmpBench'); if (!box) return;
  const list = rows.filter(r => r.pop && (r.budget || r.debt)).map(r => ({
    r, bp: r.budget && r.pop ? r.budget / r.pop : 0, dp: r.debt && r.pop ? r.debt / r.pop : 0
  })).sort((a, b) => b.bp - a.bp).slice(0, 4);
  if (!list.length) { box.innerHTML = ''; return; }
  const mx = Math.max(...list.flatMap(x => [x.bp, x.dp]), 1);
  box.innerHTML = `<div class="cmp-bench-hd"><div><span class="cmp-bkick">Budget Per Resident vs. Debt Per Resident</span><h3>Side-by-side fiscal snapshot</h3></div>
    <div class="cmp-bleg"><span><i class="is-b"></i>Budget / resident</span><span><i class="is-d"></i>Debt / resident</span></div></div>
    <div class="cmp-bcards">${list.map(({r, bp, dp}) => `<a class="cmp-bcard" href="/governments/${esc(r.slug)}">
      <div class="cmp-bname">${esc(r.n)}</div>
      <div class="cmp-brow"><span>Budget</span><b>${bp ? usd(bp) : 'n/a'}</b></div>
      <div class="cmp-btrack"><span class="is-b" style="width:${(bp / mx * 100).toFixed(1)}%"></span></div>
      <div class="cmp-brow"><span>Debt</span><b class="is-d">${dp ? usd(dp) : 'n/a'}</b></div>
      <div class="cmp-btrack"><span class="is-d" style="width:${(dp / mx * 100).toFixed(1)}%"></span></div>
    </a>`).join('')}</div>`;
}
function drawLedger() {
  const tb = $('cmpLedger')?.tBodies?.[0]; if (!tb) return;
  tb.innerHTML = R.map(r => {
    const pr = r.budget && r.pop ? usd(r.budget / r.pop) : 'n/a';
    const hi = (r.findings != null && r.findings >= 6) || (r.repeats != null && r.repeats >= 3);
    const fTxt = r.findings == null ? 'n/a' : r.findings === 0 ? '0' : (r.findings >= 5 ? `${r.findings} findings` : String(r.findings));
    const millsTxt = r.mills == null ? 'n/a' : Number(r.mills).toFixed(4);
    return `<tr class="${hi ? 'hi' : ''}${sel.has(r.k) ? ' is-sel' : ''}">
      <th scope="row"><a href="/governments/${esc(r.slug)}">${esc(r.n)}</a> <span class="cmp-kind">${esc(KIND_LABEL[r.kind] || r.kind)}</span></th>
      <td class="num">${num(r.pop)}</td>
      <td class="num"><b>${r.budget ? big(r.budget) : 'Pending'}</b></td>
      <td class="num">${pr}</td>
      <td class="num">${millsTxt}</td>
      <td class="num">${r.debt != null ? big(r.debt) : 'n/a'}</td>
      <td class="num ${hi ? 'is-alert' : 'is-ok'}">${esc(fTxt)}</td>
    </tr>`;
  }).join('');
}
function draw() {
  const per = $('cmpPer').checked, rows = R.filter(r => sel.has(r.k));
  $('printMeta').textContent = 'Comparing: ' + rows.map(r => r.n).join(', ') + (per ? ' · per resident where it applies' : '');
  drawBench(rows.length ? rows : R);
  drawLedger();
  $('cmpGrid').innerHTML = rows.length < 2 ? '<p class="muted">Pick at least two governments.</p>' : M.map(([id, title, help, fn, fmt, perable]) => {
    const vals = rows.map(r => [r, fn(r, per && perable)]).filter(([, v]) => v != null && !isNaN(v));
    const missing = rows.filter(r => !vals.some(([x]) => x === r)).map(r => r.n);
    if (!vals.length) return '';
    const mx = Math.max(...vals.map(([, v]) => v)) || 1;
    vals.sort((a, b) => b[1] - a[1]);
    return `<section class="card cmp-card" id="m-${id}"><h3>${esc(title)}${per && perable ? ` <span class="muted small">${id === 'emp' ? 'per 1,000 residents' : 'per resident'}</span>` : ''}</h3><p class="muted small">${esc(help)}</p>
      <div class="hbars">${vals.map(([r, v]) => `<div class="hb"><span class="hb-n"><a href="/governments/${r.slug}">${esc(r.n)}</a></span><span class="hb-track"><span class="hb-bar" style="width:${Math.max(0.5, v / mx * 100).toFixed(1)}%;background:${color[r.k]}"></span></span><span class="hb-v">${esc(fmt(v, per && perable, r))}</span></div>`).join('')}</div>
      ${missing.length ? `<p class="note small">Not available: ${esc(missing.join(', '))}</p>` : ''}</section>`;
  }).join('');
  const u = new URL(location.href); u.searchParams.set('g', [...sel].join(',')); history.replaceState(null, '', u);
}
$('cmpChips').addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (!b) return; sel.has(b.dataset.k) ? sel.delete(b.dataset.k) : sel.add(b.dataset.k); chips(); draw(); });
document.querySelectorAll('[data-set]').forEach(b => b.addEventListener('click', () => {
  sel = new Set(b.dataset.set === 'all' ? R.map(r => r.k) : b.dataset.set === 'cities' ? R.filter(r => r.kind === 'city').map(r => r.k) : []); chips(); draw(); }));
$('cmpPer').addEventListener('input', draw);
if ($('cmpCsv')) $('cmpCsv').addEventListener('click', () => {
  const head = ['government', 'kind', 'population', 'budget', 'budget_per_resident', 'mills', 'total_debt', 'audit_findings'];
  const body = R.map(r => [r.n, r.kind, r.pop ?? '', r.budget ?? '', r.budget && r.pop ? Math.round(r.budget / r.pop) : '', r.mills ?? '', r.debt ?? '', r.findings ?? '']);
  if (window.TT && TT.csv) { TT.csv('baycounty-compare-governments', head, body); return; }
  const csv = [head, ...body].map(row => row.map(v => '"' + String(v).replace(/"/g, '""') + '"').join(',')).join('\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], {type: 'text/csv'})); a.download = 'baycounty-compare-governments.csv'; a.click();
});
chips(); draw();
// links such as /compare#m-debt point at a card drawn above
{ const t = location.hash && document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
})();
