// The shared email layout (api/_email_ui.js), its Python twin (site/email_ui.py) and every email built on it. Run: npm test
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const {execFileSync} = require('child_process');
process.env.ALERTS_SECRET = process.env.ALERTS_SECRET || 'test-secret';
const ui = require('../_email_ui');

const ICON_DIR = path.join(__dirname, '..', '..', 'site', 'email-icons');

test('the Python twin renders the same admin notice as the JS layout', () => {
  const js = ui.adminNotice({subject: 'S & T', preheader: 'Pre', kicker: 'Agenda watcher', tone: 'blue', icon: 'file', eyebrow: 'Agenda watcher', title: '2 new agendas',
    body: ui.list([['teal', 'New', '<b>A</b>'], ['amber', 'Updated', 'B']]) + ui.p('Hi', {muted: true, size: 14, lh: 21}) + ui.quote('x\ny') +
      ui.facts([['K', 'V']]) + ui.button('https://baycounty.me/admin', 'Open') + ui.small('fine print') + ui.note('n') + ui.a('https://x.y', 'L', 'font-size:13px'),
    footer: ui.adminFooter('Why.')}).html;
  const py = execFileSync('python3', ['-c', `
import sys; sys.path.insert(0, ${JSON.stringify(path.join(__dirname, '..', '..', 'site'))})
import email_ui as u
body = u.list_rows([('teal', 'New', '<b>A</b>'), ('amber', 'Updated', 'B')]) + u.p('Hi', muted=True, size=14, lh=21) + u.quote('x\\ny') + \\
    u.facts([('K', 'V')]) + u.button('https://baycounty.me/admin', 'Open') + u.small('fine print') + u.note('n') + u.a('https://x.y', 'L', 'font-size:13px')
sys.stdout.write(u.admin_notice('S & T', body, 'Pre', 'Agenda watcher', 'blue', 'file', 'Agenda watcher', '2 new agendas', u.admin_footer('Why.')))
`], {encoding: 'utf8'});
  assert.equal(py, js);
});

// The Briefing layout draws no icons, but emails sent before December 2026 still load these from /assets/email.
test('the icons older emails load are still published', () => {
  for (const name of ui.ICONS) for (const tone of ['blue', 'teal', 'amber', 'salmon']) for (const d of ['', '-d'])
    assert.ok(fs.existsSync(path.join(ICON_DIR, `${name}-${tone}${d}.png`)), `${name}-${tone}${d}.png`);
});

test('every email is a full document with preview text, dark mode and a text part', async () => {
  const {PREVIEWS, preview} = require('../_previews');
  const week = {week_of: '2026-10-26', rows: [{section: 'event', featured: true, title: 'Fall Festival', starts: '2026-10-31T16:00:00', town: 'Lynn Haven', url: 'https://example.gov/f'},
    {section: 'contract', featured: true, title: 'Example Co', amount: 120000, date: '2026-10-21', government: 'Callaway', summary: 'Paving'}]};
  global.fetch = async u => ({ok: true, status: 200, json: async () => String(u).includes('weekly.json') ? week : ({govs: [{key: 'lh', slug: 'lynn-haven', name: 'Lynn Haven',
    changes: [{date: new Date().toISOString().slice(0, 10), title: 'New page', text: 'A long update. '.repeat(30), url: 'https://baycounty.me/x'}],
    meetings: [{start: new Date(Date.now() + 2 * 864e5).toISOString(), title: 'City Commission', agenda_url: null, location: 'City Hall'}]}]})});
  for (const p of PREVIEWS) {
    const m = await preview(p.id, {gov: 'lh'});
    assert.match(m.html, /^<!DOCTYPE html><html lang="en">/, p.id);
    assert.match(m.html, /prefers-color-scheme:dark/, p.id);
    assert.match(m.html, /BayCounty<span class="bc-sal"/, p.id);
    assert.match(m.html, /display:none;max-height:0;overflow:hidden;mso-hide:all/, p.id);
    if (p.id !== 'contact') assert.ok(m.text.length > 20, p.id);
    assert.doesNotMatch(m.html + m.text, /\b(Claude|Anthropic|Haiku|Sonnet|Opus)\b/, p.id);
    assert.match(m.html, /class="bc-band-(blue|teal|amber|salmon|green) bc-px"/, p.id);
    assert.doesNotMatch(m.html, /assets\/email\//, p.id);
  }
});

test('the city email shows what happened in the city and what is coming up', () => {
  const {digestEmail, clip} = require('../_emails');
  const now = Date.parse('2026-11-02T13:00:00Z');
  const g = {key: 'lh', slug: 'lynn-haven', name: 'Lynn Haven',
    meetings: [{start: '2026-11-03T17:30:00-06:00', title: 'City Commission Meeting', agenda_url: 'https://example.gov/a', location: 'City Hall'}],
    events: [{start: '2026-11-07T10:00:00', title: 'Fall festival', venue: 'Sheffield Park', url: 'https://example.gov/e'}],
    alerts: [{date: '2026-10-30', title: 'Boil water notice for Ohio Ave', kind: 'boil-water', status: 'lifted', url: 'https://baycounty.me/emergency#n-1'}],
    votes: [{date: '2026-10-29', held: '2026-10-14', title: 'Millage set at 4.25', text: 'First sentence here. ' + 'word '.repeat(80), tally: '4-1', outcome: 'passed',
      voted_no: [{name: 'Pat Perno', url: 'https://baycounty.me/people/pat-perno'}], url: 'https://baycounty.me/v'}, {date: '2026-09-01', title: 'Old vote', url: 'https://baycounty.me/o'}],
    contracts: [{date: '2026-10-31', held: '2026-10-27', kind: 'contract', amount: 405500, vendor: 'Truckworx', text: 'Garbage truck', url: 'https://baycounty.me/c'}],
    notices: [{date: '2026-10-29', title: 'Request for Proposals', kind: 'Bid', url: 'https://baycounty.me/notices?gov=lh'}],
    jobs: [{date: '2026-10-30', title: 'Police Officer', department: 'Police', url: 'https://example.gov/j'}]};
  const m = digestEmail(g, {now});
  assert.equal(m.subject, 'Lynn Haven this week: 1 alert, 1 meeting, 1 event');
  assert.deepEqual(m.counts, {alerts: 1, meetings: 1, events: 1, votes: 1, contracts: 1, notices: 1, jobs: 1});
  for (const s of ['Meetings coming up', 'Happening in Lynn Haven', 'New votes', 'New contracts', 'Public notices', 'New job openings', 'Voted no:', 'Lifted', '$405,500'])
    assert.ok(m.html.includes(s), s);
  assert.doesNotMatch(m.html, /Old vote|New and updated/);
  assert.match(m.html, />NOV<\/div>/);
  // the numbers strip and the ledger's right-hand column
  assert.match(m.html, /class="bc-ink bc-stat"[^>]*>\$406K</);
  assert.match(m.html, /white-space:nowrap"><span class="bc-ink"[^>]*>\$405,500</);
  assert.match(m.html, /bc-tb-green bc-tf-green[^>]*>Passed 4-1</);
  assert.match(m.html, /bc-tb-green bc-tf-green[^>]*>Lifted</);
  assert.match(m.html, /\{\{\{RESEND_UNSUBSCRIBE_URL\}\}\}/);
  assert.match(m.html, /\{\{\{contact\.prefs_token\|none\}\}\}/);
  assert.equal(digestEmail({...g, meetings: [], events: [], alerts: [], votes: [], contracts: [], notices: [], jobs: []}, {now}), null);
  assert.ok(clip('a'.repeat(10)) === 'a'.repeat(10));
  assert.ok(clip('One. Two. ' + 'x '.repeat(200)).length <= 221);
});

test('text that goes into a layout is escaped', () => {
  const h = ui.layout({title: '<b>x</b>', preheader: '<i>', body: ui.quote('<script>'), footer: ''});
  assert.doesNotMatch(h, /<script>|<i>|<title><b>/);
});
