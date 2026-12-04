// Builders for the emails people get from BayCounty.me. Each returns {subject, html, text} and sends nothing,
// so the routes that send them and the /admin email previews use exactly the same content.
// The rule-alert email is built by compose() in alerts-run.js. Files starting with _ are not routes.
const {SITE, esc, PREFS_LINK_TEMPLATE, WEEKLY} = require('./_alerts');
const WEEKLY_NAME = WEEKLY[0];
const ui = require('./_email_ui');

const day = 864e5;
const TZ = 'America/Chicago';
const at = d => new Date(d + (d.length === 10 ? 'T12:00:00Z' : ''));
const nice = d => at(d).toLocaleDateString('en-US', {month: 'short', day: 'numeric', timeZone: TZ});
const when = d => d.length > 10 ? at(d).toLocaleString('en-US', {weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZone: TZ}) : at(d).toLocaleDateString('en-US', {weekday: 'short', month: 'short', day: 'numeric', timeZone: TZ});
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
// Cuts long text at a sentence (or word) near n characters, so each update stays two or three lines.
function clip(s, n = 220) {
  s = String(s || '').trim();
  if (s.length <= n) return s;
  const cut = s.slice(0, n), dot = cut.lastIndexOf('. ');
  return dot > n * 0.5 ? cut.slice(0, dot + 1) : cut.replace(/\s+\S*$/, '') + '…';
}

// Double opt-in confirmation (subscribe.js). what: plain-text description; isRule: rule alert vs weekly digest.
// govs: government names for a digest sign-up (optional, for the subject line).
function confirmEmail({what, isRule, link, govs}) {
  const names = govs && govs.length ? govs : null;
  const weeklyOnly = !isRule && names && names.length === 1 && names[0] === WEEKLY_NAME;
  const subject = isRule ? 'Confirm your BayCounty.me alert' : weeklyOnly ? `Confirm your ${WEEKLY_NAME} email` : names && names.length === 1 ? `Confirm your ${names[0]} weekly updates` : 'Confirm your BayCounty.me weekly updates';
  const tail = ui.small('The link works for 7 days. If you didn’t ask for this, ignore this email and nothing will be sent.');
  const body = isRule
    ? ui.p('Please confirm you want this alert. We check every morning and email you only when something new matches.') +
      ui.facts([['Alert', `<b>${esc(what)}</b>`], ['How often', 'Only when something new matches']]) + ui.button(link, 'Confirm my alert') + tail
    : weeklyOnly ? ui.p(`You asked for <b>${WEEKLY_NAME}</b>. Each Monday morning you’ll get one short email with:`) +
      ui.steps([['Events', 'What’s happening around the county that week'], ['Meetings', 'Public meetings, with agendas'], ['Votes', 'New votes, split votes and failed motions first'], ['Contracts', 'New contracts and change orders, biggest first']]) + ui.spacer(12) +
      ui.button(link, 'Confirm my email') + tail
    : ui.p(`You asked for weekly BayCounty.me updates for <b>${esc(names ? names.join(', ') : what.replace(/^.*\bfor\s+/, ''))}</b>. Each Monday you’ll get:`) +
      ui.steps([['Coming up', 'Meetings with agendas, and events in town'], ['Decided', 'New votes and contracts, with who voted no'], ['Posted', 'Alerts, public notices and job openings']]) + ui.spacer(12) +
      ui.button(link, 'Confirm my updates') + tail;
  const html = ui.layout({title: subject, preheader: isRule ? `${what}. Tap to start it.` : 'One tap and you’re set. The link works for 7 days.',
    kicker: 'Email alerts', hero: {tone: isRule ? 'teal' : 'blue', icon: 'bell', eyebrow: 'One more step', title: isRule ? 'Confirm your alert' : weeklyOnly ? 'Confirm your weekly email' : 'Confirm your weekly updates'}, body});
  const text = `Please confirm you want ${isRule ? 'this BayCounty.me alert: ' : ''}${what}.\n\nConfirm: ${link}\n\nThe link works for 7 days. If you didn't ask for this, ignore this email.`;
  return {subject, html, text};
}

// "Email me a link" from the manage page (manage.js).
function manageLinkEmail(link) {
  const subject = 'Your link to manage BayCounty.me emails';
  return {subject,
    html: ui.layout({title: subject, preheader: 'Change what you follow or unsubscribe.', kicker: 'Email alerts',
      hero: {tone: 'blue', icon: 'mail', eyebrow: 'Your emails', title: 'Change what you follow'},
      body: ui.p('Here’s your link to pick which governments you follow, change your alerts, or unsubscribe from everything.') + ui.button(link, 'Manage my emails') +
        ui.small('If you didn’t ask for this, you can ignore it. Nothing changes until you use the link.')}),
    text: `Change what you follow or unsubscribe: ${link}\n\nIf you didn't ask for this, you can ignore it.`};
}

// Admin sign-in link (admin.js).
function adminSignInEmail(link) {
  const subject = 'Sign in to BayCounty.me admin';
  return {subject,
    text: `Sign in to the BayCounty.me admin:\n\n${link}\n\nThe link works once and expires in 15 minutes. If you didn't ask for it, ignore this email.`,
    html: ui.layout({title: subject, preheader: 'Your sign-in link. It works once and expires in 15 minutes.', kicker: 'Admin',
      hero: {tone: 'blue', icon: 'key', eyebrow: 'Admin', title: 'Sign in to BayCounty.me'},
      body: ui.p('Use this button to sign in to the admin. It works once and expires in 15 minutes.') + ui.button(link, 'Sign in') +
        ui.note('Didn’t ask for this? Ignore this email. Nobody can sign in without the link.'),
      footer: 'You’re getting this because someone asked to sign in to the BayCounty.me admin with this address.'})};
}

function realtorSignInEmail(link, minutes = 20) {
  const subject = 'Your BayCounty.me realtor console sign-in link';
  return {subject,
    text: `Sign in to the BayCounty.me realtor console:\n\n${link}\n\nThe link works once and expires in ${minutes} minutes. If you didn't ask for it, ignore this email.`,
    html: ui.layout({title: subject, preheader: `Your sign-in link. It works once and expires in ${minutes} minutes.`, kicker: 'Realtor console',
      hero: {tone: 'blue', icon: 'key', eyebrow: 'Realtor console', title: 'Sign in to run address reports'},
      body: ui.p(`Use this button to sign in. It works once and expires in ${minutes} minutes.`) + ui.button(link, 'Sign in') +
        ui.note('Didn’t ask for this? Ignore this email. Nobody can sign in without the link.'),
      footer: 'You’re getting this because someone asked to sign in to the BayCounty.me realtor console with this address.'})};
}

// A property report an agent emails from the realtor console (_realtor.js action=email). It goes out from
// hello@baycounty.me under the agent's name with Reply-To set to the agent; the PDF is attached by the caller.
// agent: {name, title, brokerage, phone, email}; message: the agent's own note (plain text), optional.
function realtorReportEmail({agent, address, message, preparedFor}) {
  const who = agent.name || agent.email;
  const subject = `Property report: ${address}`;
  const facts = [['Prepared by', esc(who) + (agent.title ? `, ${esc(agent.title)}` : '')], agent.brokerage && ['Brokerage', esc(agent.brokerage)],
    agent.phone && ['Phone', esc(agent.phone)], ['Email', esc(agent.email)], preparedFor && ['Prepared for', esc(preparedFor)]].filter(Boolean);
  const intro = message ? ui.quote(message) : ui.p(`${esc(who)} sent you a property report for <b>${esc(address)}</b>.`);
  const html = ui.layout({title: subject, preheader: `${who} sent you a property report for ${address}. The PDF is attached.`, kicker: 'Property report',
    hero: {tone: 'blue', icon: 'file', eyebrow: agent.brokerage ? `${who} · ${agent.brokerage}` : who, title: address},
    body: intro + ui.facts(facts) + ui.note(`The full report is attached as a PDF. Reply to this email to reach ${esc(who)}.`),
    footer: `${esc(who)} sent this report from the BayCounty.me realtor console. BayCounty.me compiles Bay County public records and isn’t part of any sale. Replies go to ${esc(who)}, not to BayCounty.me.`});
  const text = [message || `${who} sent you a property report for ${address}.`, '',
    ...facts.map(([k, v]) => `${k}: ${v.replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>')}`), '',
    `The full report is attached as a PDF. Reply to this email to reach ${who}.`, '',
    `${who} sent this report from the BayCounty.me realtor console. BayCounty.me compiles Bay County public records and isn't part of any sale.`].join('\n');
  return {subject, html, text};
}

// Weekly email for one government (digest.js), from one entry of /data/digest.json (site/alerts_page.py digest_json):
// what changed in that city or agency in the last `days` days (alerts, votes and contracts that reached the site,
// public notices, job openings) and what's coming up in the next 8 (meetings with agendas, events in town).
// Returns null when there's nothing in any section, which means no email that week.
// The footer keeps Resend's broadcast placeholders ({{{RESEND_UNSUBSCRIBE_URL}}}, the prefs_token property).
const DIGEST_CAP = {alerts: 4, meetings: 6, events: 6, votes: 5, contracts: 5, notices: 5, jobs: 5};
const ALERT_KIND = {'boil-water': 'Boil-water notice', water: 'Boil-water notice', road: 'Road closure', utility: 'Outage', weather: 'Weather', evacuation: 'Evacuation', shelter: 'Shelter', storm: 'Update', news: 'Update'};
const ALERT_STATUS = {active: 'Still active', lifted: 'Lifted'};
function digestEmail(g, {now = Date.now(), days = 7} = {}) {
  const since = now - days * day, until = now + 8 * day;
  const local = s => localTime(s.length === 10 ? s + 'T00:00:00' : s); // date-only starts count from midnight
  const recent = xs => (xs || []).filter(x => x.date && Date.parse(x.date.slice(0, 10) + 'T23:59:59-05:00') >= since);
  const soon = (xs, key) => (xs || []).filter(x => { const t = local(x[key]).getTime(); return t >= now - day / 2 && t <= until; });
  const S = {alerts: recent(g.alerts), meetings: soon(g.meetings, 'start').sort((a, b) => local(a.start) - local(b.start)), events: soon(g.events, 'start'),
    votes: recent(g.votes), contracts: recent(g.contracts).sort((a, b) => Math.abs(b.amount || 0) - Math.abs(a.amount || 0)), notices: recent(g.notices), jobs: recent(g.jobs)};
  const n = Object.fromEntries(Object.entries(S).map(([k, v]) => [k, v.length]));
  if (!Object.values(n).some(Boolean)) return null;
  const top = Object.fromEntries(Object.entries(S).map(([k, v]) => [k, v.slice(0, DIGEST_CAP[k])]));
  const page = `${SITE}/governments/${g.slug}`;
  const weekOf = new Date(now - 6 * day).toLocaleDateString('en-US', {month: 'short', day: 'numeric', timeZone: TZ});
  const tile = (iso, o) => { const d = local(iso); return ui.meeting({mon: d.toLocaleDateString('en-US', {month: 'short', timeZone: TZ}).toUpperCase(), day: d.toLocaleDateString('en-US', {day: 'numeric', timeZone: TZ}), ...o}); };
  const start = x => x.all_day || x.start.length === 10 ? local(x.start).toLocaleDateString('en-US', {weekday: 'short', timeZone: TZ}) + (x.all_day ? ' · All day' : '')
    : local(x.start).toLocaleString('en-US', {weekday: 'short', hour: 'numeric', minute: '2-digit', timeZone: TZ}).replace(':00', '');
  const nameLink = p => p.url ? ui.a(p.url, esc(p.name)) : esc(p.name);
  // The numbers strip: the four biggest things this week, money as a short figure.
  const splits = S.votes.filter(v => v.split).length, spent = S.contracts.reduce((a, c) => a + Math.abs(c.amount || 0), 0);
  let body = ui.stats([n.meetings && [n.meetings, n.meetings === 1 ? 'meeting' : 'meetings'], n.events && [n.events, n.events === 1 ? 'event' : 'events'],
    n.votes && (splits ? [splits, splits === 1 ? 'split vote' : 'split votes'] : [n.votes, n.votes === 1 ? 'new vote' : 'new votes']), spent && [short(spent), 'in contracts'],
    n.alerts && [n.alerts, n.alerts === 1 ? 'alert' : 'alerts'], n.notices && [n.notices, n.notices === 1 ? 'notice' : 'notices'], n.jobs && [n.jobs, n.jobs === 1 ? 'job opening' : 'job openings']].filter(Boolean));
  let text = `What changed in ${g.name} last week and what's coming up.\n`;
  const sec = (tone, ic, title, k, href) => ui.section(tone, ic, title, n[k], href);
  if (n.alerts) {
    body += sec('salmon', 'alert', 'Alerts', 'alerts', `${SITE}/emergency`) + top.alerts.map(x => ui.item({title: esc(x.title), url: x.url,
      meta: esc([ALERT_KIND[x.kind] || 'Alert', nice(x.date)].join(' · ')), text: esc(clip(x.text, 180)),
      right: x.status === 'active' ? ui.pill('salmon', 'Still active') : ui.pill('green', ALERT_STATUS[x.status] || 'Ended')})).join('');
    text += '\nALERTS\n' + top.alerts.map(x => `- ${x.title} (${nice(x.date)}${x.status === 'active' ? ', still active' : ''}) ${x.url}`).join('\n') + '\n';
  }
  if (n.meetings) {
    body += sec('blue', 'megaphone', 'Meetings coming up', 'meetings', `${SITE}/meetings`) + top.meetings.map(m => tile(m.start, {title: esc(m.title),
      time: esc([start(m), m.location && m.location.replace(/\s*\(typical; confirm on agenda\)$/, '')].filter(Boolean).join(' · ')), agendaUrl: m.agenda_url, pending: m.agenda_url ? '' : 'No agenda yet'})).join('');
    text += '\nMEETINGS COMING UP\n' + top.meetings.map(m => `- ${when(m.start)}: ${m.title}${m.agenda_url ? ' ' + m.agenda_url : ' (agenda not posted yet)'}`).join('\n') + '\n';
  }
  if (n.events) {
    body += sec('blue', 'calendar', `Happening in ${esc(g.name)}`, 'events', `${SITE}/events`) + top.events.map(x => tile(x.start, {title: esc(x.title),
      time: esc([start(x), x.venue].filter(Boolean).join(' · ')), agendaUrl: x.url, linkLabel: 'Details'})).join('');
    text += `\nHAPPENING IN ${g.name.toUpperCase()}\n` + top.events.map(x => `- ${start(x)}: ${x.title}${x.venue ? ', ' + x.venue : ''} ${x.url || ''}`).join('\n') + '\n';
  }
  if (n.votes) {
    body += sec('blue', 'vote', 'New votes', 'votes', `${SITE}/public-money/votes`) + top.votes.map(v => {
      const sum = v.text && v.text !== v.title ? esc(clip(v.text, 160)) : '';
      const no = (v.voted_no || []).length ? `${sum ? '<br>' : ''}Voted no: ${v.voted_no.map(nameLink).join(', ')}` : '';
      return ui.item({title: esc(v.title), url: v.url, meta: esc([v.board, v.held && `Voted ${nice(v.held)}`].filter(Boolean).join(' · ')), text: sum + no, right: resultPill(v.outcome, v.tally)});
    }).join('');
    text += '\nNEW VOTES\n' + top.votes.map(v => `- ${v.title} (${[v.held && nice(v.held), v.tally && v.tally !== 'not found' && v.tally].filter(Boolean).join(', ')})${(v.voted_no || []).length ? ' Voted no: ' + v.voted_no.map(p => p.name).join(', ') + '.' : ''} ${v.url}`).join('\n') + '\n';
  }
  if (n.contracts) {
    body += sec('blue', 'dollar', 'New contracts', 'contracts', `${SITE}/public-money/contracts`) + top.contracts.map(c => ui.item({title: esc(c.vendor || 'Vendor not named'), url: c.url,
      meta: esc([c.kind === 'change_order' ? 'Change order' : 'Contract', c.held && `Approved ${nice(c.held)}`].filter(Boolean).join(' · ')), text: esc(clip(c.text, 160)),
      more: c.source_url ? 'Source' : '', moreUrl: c.source_url, right: ui.amount(money(c.amount || 0))})).join('');
    text += '\nNEW CONTRACTS\n' + top.contracts.map(c => `- ${money(c.amount || 0)} ${c.vendor || 'Vendor not named'}${c.kind === 'change_order' ? ' (change order)' : ''}: ${c.text || ''} ${c.url}`).join('\n') + '\n';
  }
  if (n.notices) {
    body += sec('blue', 'file', 'Public notices', 'notices', `${SITE}/notices?gov=${g.key}`) + top.notices.map(x => { const t = clip(x.title, 110);
      return ui.item({title: esc(t), url: x.url, meta: esc([x.kind, `Published ${nice(x.date)}`, x.event_date && `Date: ${when(x.event_date)}`].filter(Boolean).join(' · ')),
        text: x.text && !x.text.toLowerCase().startsWith(String(x.title || '').replace(/…$/, '').toLowerCase().slice(0, 40)) ? esc(clip(x.text, 160)) : ''}); }).join('');
    text += '\nPUBLIC NOTICES\n' + top.notices.map(x => `- ${clip(x.title, 110)} (published ${nice(x.date)}) ${x.url}`).join('\n') + '\n';
  }
  if (n.jobs) {
    body += sec('blue', 'search', 'New job openings', 'jobs', `${SITE}/jobs?gov=${g.key}`) + top.jobs.map(j => ui.item({title: esc(j.title), url: j.url,
      meta: esc([j.department, j.job_type, j.pay, j.closes ? `Closes ${nice(j.closes)}` : 'Open until filled'].filter(Boolean).join(' · '))})).join('');
    text += '\nNEW JOB OPENINGS\n' + top.jobs.map(j => `- ${j.title}${j.department ? ', ' + j.department : ''} ${j.url}`).join('\n') + '\n';
  }
  body += ui.button(page, `See ${g.name} on BayCounty.me`, {mt: 26});
  const footer = `You’re getting this because you signed up for ${esc(g.name)} updates on BayCounty.me. ${ui.footLink(PREFS_LINK_TEMPLATE, 'Change what you follow')} · ${ui.footLink('{{{RESEND_UNSUBSCRIBE_URL}}}', 'Unsubscribe')}<br><br>${ui.ABOUT}`;
  text += `\n${page}\n\nChange what you follow: ${PREFS_LINK_TEMPLATE}\nUnsubscribe: {{{RESEND_UNSUBSCRIBE_URL}}}`;
  const counts = [n.alerts && plural(n.alerts, 'alert'), n.meetings && plural(n.meetings, 'meeting'), n.events && plural(n.events, 'event'), n.votes && plural(n.votes, 'new vote'),
    n.contracts && plural(n.contracts, 'new contract'), n.notices && plural(n.notices, 'public notice'), n.jobs && plural(n.jobs, 'job opening')].filter(Boolean);
  const subject = `${g.name} this week: ${counts.slice(0, 3).join(', ')}`;
  const pre = [top.alerts[0] && top.alerts[0].title, top.votes[0] && top.votes[0].title, top.meetings[0] && `${top.meetings[0].title} ${nice(top.meetings[0].start)}`, top.events[0] && top.events[0].title]
    .filter(Boolean).slice(0, 2).join(' · ');
  const html = ui.layout({title: subject, preheader: pre, kicker: new Date(now).toLocaleDateString('en-US', {weekday: 'short', month: 'short', day: 'numeric', timeZone: TZ}),
    hero: {tone: 'blue', eyebrow: `Week of ${weekOf}`, title: `This week in ${esc(g.name)}`, sub: 'What changed last week and what’s coming up.'}, body, footer});
  return {subject, html, text, counts: n};
}

// This week in Bay County (weekly.js), from /data/weekly.json (site/weekly.py; the same rows as the weekly-roundup
// dataset and /this-week). Shows the featured rows of each section: events this week, public meetings this week, and
// votes and contracts first seen on the site last week. Returns null when the edition has nothing in it.
// The footer keeps Resend's broadcast placeholders, like the per-government digest.
const money = n => { const a = Math.abs(n); return (n < 0 ? '-' : '') + (a >= 1e6 ? `$${(a / 1e6).toFixed(1).replace(/\.0$/, '')} million` : `$${Math.round(a).toLocaleString('en-US')}`); };
// Short money for the numbers strip ("$786K", "$1.4M").
const short = n => n >= 1e6 ? `$${(n / 1e6).toFixed(1).replace(/\.0$/, '')}M` : n >= 1e3 ? `$${Math.round(n / 1e3)}K` : `$${Math.round(n)}`;
// "Passed 4-1" / "Failed 2-2" pill for the right side of a vote row; nothing when the result isn't known.
function resultPill(outcome, tally) {
  const o = outcome && !/not yet|unclear/.test(outcome) ? outcome[0].toUpperCase() + outcome.slice(1) : '';
  const t = tally && tally !== 'not found' ? tally : '';
  if (!o && !t) return '';
  return ui.pill(/^fail|^den|^rej/i.test(o) ? 'salmon' : /^pass|^appr|^adopt|^carr/i.test(o) ? 'green' : 'blue', [o, t].filter(Boolean).join(' '));
}
// event times without an offset are local (Central); October to early November is CDT, the rest of the year CST
const local = s => new Date(/[zZ]|[+-]\d\d:\d\d$/.test(s) ? s : s + (isCdt(s) ? '-05:00' : '-06:00'));
function localTime(s) { return local(s); } // for digestEmail, which wraps it
function isCdt(s) { // US daylight time: second Sunday of March to first Sunday of November
  const d = new Date(s.slice(0, 10) + 'T12:00:00Z'), y = d.getUTCFullYear();
  const nth = (m, k) => { const f = new Date(Date.UTC(y, m, 1)); return new Date(Date.UTC(y, m, 1 + ((7 - f.getUTCDay()) % 7) + 7 * (k - 1))); };
  return d >= nth(2, 2) && d < nth(10, 1);
}
function weeklyEmail(ed) {
  const rows = (ed && ed.rows) || [];
  const all = s => rows.filter(r => s.includes(r.section)), feat = s => all(s).filter(r => r.featured);
  const byStart = (a, b) => local(a.starts) - local(b.starts);
  const ev = feat(['event']).sort(byStart), mt = feat(['meeting']), vt = feat(['vote']), ct = feat(['contract', 'change_order']);
  const n = {ev: all(['event']).length, mt: all(['meeting']).length, vt: all(['vote']).length, ct: all(['contract', 'change_order']).length};
  if (!ev.length && !mt.length && !vt.length && !ct.length) return null;
  const weekOf = at(ed.week_of).toLocaleDateString('en-US', {month: 'long', day: 'numeric', timeZone: TZ});
  const page = `${SITE}/this-week`;
  const tile = (r, o) => { const d = local(r.starts); return ui.meeting({mon: d.toLocaleDateString('en-US', {month: 'short', timeZone: TZ}).toUpperCase(), day: d.toLocaleDateString('en-US', {day: 'numeric', timeZone: TZ}), ...o}); };
  const time = r => r.all_day ? local(r.starts).toLocaleDateString('en-US', {weekday: 'short', timeZone: TZ}) + ' · All day'
    : local(r.starts).toLocaleString('en-US', {weekday: 'short', hour: 'numeric', minute: '2-digit', timeZone: TZ}).replace(':00', '');
  const place = v => v && v.includes('; ') ? v.split('; ').pop() : v; // "Venue not stated...; City offices: ..." -> the address
  const nameLink = (url, name) => url ? ui.a(url, esc(name)) : esc(name);
  const splits = all(['vote']).filter(r => (r.people || []).length || r.voted_no).length, spent = all(['contract', 'change_order']).reduce((a, r) => a + Math.abs(r.amount || 0), 0);
  let body = ui.stats([n.ev && [n.ev, n.ev === 1 ? 'event' : 'events'], n.mt && [n.mt, n.mt === 1 ? 'meeting' : 'meetings'],
    n.vt && (splits ? [splits, splits === 1 ? 'split vote' : 'split votes'] : [n.vt, n.vt === 1 ? 'new vote' : 'new votes']), spent && [short(spent), 'in contracts']].filter(Boolean));
  let text = `${WEEKLY_NAME}, week of ${weekOf}.\n`;
  const sec = (tone, icon, title, count, href) => ui.section(tone, icon, title, count, href);
  if (ev.length) {
    body += sec('blue', 'calendar', 'Happening this week', n.ev, `${SITE}/events`) + ev.map(r => tile(r, {title: esc(r.title), time: esc([time(r), r.venue, r.town].filter(Boolean).join(' · ')), agendaUrl: r.url, linkLabel: 'Details'})).join('');
    text += '\nHAPPENING THIS WEEK\n' + ev.map(r => `- ${time(r)}: ${r.title}${r.venue ? ', ' + r.venue : ''}${r.town ? ', ' + r.town : ''} ${r.url || ''}`).join('\n') + '\n';
  }
  if (mt.length) {
    body += sec('blue', 'megaphone', 'Public meetings', n.mt, `${SITE}/meetings`) + mt.map(r => tile(r, {title: esc(r.title), time: esc([time(r), place(r.venue)].filter(Boolean).join(' · ')), agendaUrl: r.agenda_posted ? r.url : '', pending: r.agenda_posted ? '' : 'No agenda yet'})).join('');
    text += '\nPUBLIC MEETINGS\n' + mt.map(r => `- ${time(r)}: ${r.title}${r.agenda_posted ? ' ' + r.url : ' (agenda not posted yet)'}`).join('\n') + '\n';
  }
  if (vt.length) {
    body += sec('blue', 'vote', 'New votes', n.vt, page + '#votes') + vt.map(r => {
      const sum = r.summary && r.summary !== r.title ? esc(clip(r.summary, 180)) : '';
      const no = (r.people || []).length ? `${sum ? '<br>' : ''}Voted no: ${r.people.map(p => nameLink(p.url, p.name)).join(', ')}` : '';
      return ui.item({title: esc(r.title), url: r.url, meta: esc([r.government || r.board, nice(r.date)].filter(Boolean).join(' · ')), text: sum + no, right: resultPill(r.outcome, r.tally)});
    }).join('');
    text += '\nNEW VOTES\n' + vt.map(r => `- ${r.title} (${r.government || r.board}, ${nice(r.date)}${r.tally && r.tally !== 'not found' ? ', ' + r.tally : ''})${r.voted_no ? ' Voted no: ' + r.voted_no + '.' : ''} ${r.url}`).join('\n') + '\n';
  }
  if (ct.length) {
    body += sec('blue', 'dollar', 'New contracts', n.ct, page + '#contracts') + ct.map(r => {
      const kind = r.section === 'change_order' ? 'Change order' : 'Contract';
      return ui.item({title: esc(r.title || 'Vendor not named'), url: r.vendor_url || r.url, right: ui.amount(money(r.amount || 0)),
        meta: esc([kind, r.government, nice(r.date)].filter(Boolean).join(' · ')), text: esc(clip(r.summary || '', 180)), more: r.source_url ? 'Source' : '', moreUrl: r.source_url});
    }).join('');
    text += '\nNEW CONTRACTS\n' + ct.map(r => `- ${money(r.amount || 0)} ${r.title || 'Vendor not named'} (${r.section === 'change_order' ? 'change order, ' : ''}${r.government}, ${nice(r.date)}): ${r.summary || ''} ${r.vendor_url || r.url}`).join('\n') + '\n';
  }
  body += ui.button(page, 'See the whole week on BayCounty.me', {mt: 26});
  const footer = `You’re getting this because you signed up for ${WEEKLY_NAME} on BayCounty.me. ${ui.footLink(PREFS_LINK_TEMPLATE, 'Change what you get')} · ${ui.footLink('{{{RESEND_UNSUBSCRIBE_URL}}}', 'Unsubscribe')}<br><br>${ui.ABOUT}`;
  text += `\n${page}\n\nChange what you get: ${PREFS_LINK_TEMPLATE}\nUnsubscribe: {{{RESEND_UNSUBSCRIBE_URL}}}`;
  const counts = [n.ev && plural(n.ev, 'event'), n.vt && plural(n.vt, 'new vote'), n.ct && plural(n.ct, 'new contract')].filter(Boolean);
  const subject = `${WEEKLY_NAME}: ${counts.join(', ') || plural(n.mt, 'public meeting')}`;
  const pre = [vt[0] && vt[0].title, ct[0] && `${money(ct[0].amount || 0)} ${ct[0].title}`, ev[0] && ev[0].title].filter(Boolean).join(' · ');
  const html = ui.layout({title: subject, preheader: pre, kicker: `Weekly email · ${nice(ed.week_of)}`,
    hero: {tone: 'blue', eyebrow: `Week of ${weekOf}`, title: WEEKLY_NAME, sub: 'Events, meetings, and what was decided last week.'}, body, footer});
  return {subject, html, text, counts: n};
}


// Citizen accounts (/account, api/_account.js). The sign-in email carries a 6-digit code (typed on the site or in the
// app) and a button that signs in on the device where the email is opened.
function accountCodeEmail(code, link, minutes = 15) {
  const subject = `${code} is your BayCounty.me sign-in code`;
  return {subject,
    text: `Your BayCounty.me sign-in code is ${code}\n\nType it where you asked to sign in, or open this link on this device:\n${link}\n\nThe code works once and expires in ${minutes} minutes. If you didn't ask for it, ignore this email.`,
    html: ui.layout({title: subject, preheader: `Your code is ${code}. It works once and expires in ${minutes} minutes.`, kicker: 'Your account',
      hero: {tone: 'blue', icon: 'key', eyebrow: 'Sign in', title: 'Your sign-in code'},
      body: ui.p('Type this code where you asked to sign in, on the website or in the BayCounty.me app.') + ui.code(code) +
        ui.p('Reading this on the device you’re signing in on? Use the button instead.', {size: 14, lh: 21}) + ui.button(link, 'Sign in on this device') +
        ui.note(`The code works once and expires in ${minutes} minutes. Didn’t ask for this? Ignore this email. Nobody can sign in without the code.`),
      footer: 'You’re getting this because someone asked to sign in to BayCounty.me with this address.'})};
}

// Welcome email for a new account (api/_account.js sendWelcome). weekly: the /api/confirm link that joins the countywide
// weekly email (This week in Bay County); it only shows a Confirm button, so nobody is added without a tap.
// manage: the signed link to change or stop account emails. name: first name if we have it.
function accountWelcomeEmail({weekly, manage, name}) {
  const subject = 'Welcome to BayCounty.me';
  const body = ui.p(`${name ? `Hi ${esc(name)}, your` : 'Your'} BayCounty.me account is ready. Want the news in your inbox too? Each Monday morning, <b>${WEEKLY_NAME}</b> is one short email with:`) +
    ui.steps([['Events', 'What’s happening around the county that week'], ['Meetings', 'Public meetings, with agendas'], ['Votes', 'New votes, split votes and failed motions first'], ['Contracts', 'New contracts and change orders, biggest first']]) +
    ui.button(weekly, 'Send me the weekly email', {mt: 22, mb: 10}) +
    ui.p('One tap and you’re on the list. The link works for 7 days. Not interested? Do nothing and we won’t send it.', {size: 13, lh: 20, muted: true, mb: 18, center: true}) +
    ui.note(`Save your home address in ${ui.link(`${SITE}/account`, 'My home')} to also get a Monday email about what’s near you and alerts when an emergency affects your street.`);
  const footer = `You’re getting this because you just made a BayCounty.me account with this address. ${ui.footLink(manage, 'Change or stop account emails')}<br><br>${ui.ABOUT}`;
  const text = `Your BayCounty.me account is ready.\n\nWant ${WEEKLY_NAME} too? Each Monday morning: events around the county, public meetings with agendas, new votes and new contracts.\n\nSend me the weekly email: ${weekly}\n\nThe link works for 7 days. Not interested? Do nothing and we won't send it.\n\nSave your home address at ${SITE}/account to also get a Monday email about what's near you and alerts when an emergency affects your street.\n\nChange or stop account emails: ${manage}`;
  return {subject, text, html: ui.layout({title: subject, preheader: `Your account is ready. One tap gets you ${WEEKLY_NAME} every Monday.`, kicker: 'Your account',
    hero: {tone: 'teal', eyebrow: 'Welcome', title: 'Your account is ready', sub: 'Bay County’s public records, meetings and alerts, in one place.'}, body, footer})};
}

// The fuller weekday/time for an item's date ("Tue, Nov 3, 6 PM" or "Tue, Nov 3").
const itemWhen = d => (!d ? '' : String(d).length > 10 ? local(String(d)).toLocaleString('en-US', {weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZone: TZ}).replace(':00', '')
  : at(String(d)).toLocaleDateString('en-US', {weekday: 'short', month: 'short', day: 'numeric', timeZone: TZ}));
const LOOK = {alerts: ['salmon', 'alert'], meetings: ['blue', 'calendar'], events: ['teal', 'spark'], projects: ['amber', 'search'], notices: ['blue', 'file'], food: ['salmon', 'check'], business: ['teal', 'dollar']};

// "Your home this week" (Monday, api/_account.js weekly run). f is the GET /api/v1/nearby answer for the saved home;
// manage is the signed link to change or stop these emails. Returns null when there's nothing to say.
function homeWeeklyEmail(f, {home, name, manage}) {
  const secs = (f.sections || []).filter(s => s.items && s.items.length);
  if (!secs.length) return null;
  const total = secs.reduce((a, s) => a + s.items.length, 0);
  const where = home.label && home.label !== 'Home' ? home.label : (f.city || 'your home');
  let body = name ? ui.p(`Hi ${esc(name)}, here’s what’s coming up and new near ${esc(home.address)}.`) : ui.p(`Here’s what’s coming up and new near <b>${esc(home.address)}</b>.`);
  let text = `What's coming up and new near ${home.address}.\n`;
  const t = f.today_card || {};
  const facts = [t.trash && t.trash.length && ['Pickup', esc(t.trash.map(x => `${x.service}: ${x.days}`).join(' · '))], f.zone && ['Evacuation zone', `Zone ${esc(f.zone)}`],
    t.beach && ['Beach flag today', esc(t.beach.flag)]].filter(Boolean);
  if (facts.length) body += ui.facts(facts);
  secs.forEach((s, i) => {
    const [tone, icon] = LOOK[s.id] || ['blue', 'bell'];
    const items = s.items.slice(0, s.id === 'alerts' ? 6 : 5);
    body += ui.section(tone, icon, esc(s.title), s.count || s.items.length) +
      items.map(it => ui.item({title: esc(it.title), url: it.url, meta: esc([itemWhen(it.date), it.miles != null ? `${it.miles} mi` : null].filter(Boolean).join(' · ')), text: esc(it.detail || '')})).join('');
    text += `\n${s.title.toUpperCase()}\n` + items.map(it => `- ${it.title}${it.date ? ' (' + itemWhen(it.date) + ')' : ''}${it.url ? ' ' + it.url : ''}`).join('\n') + '\n';
  });
  body += ui.button(`${SITE}/account`, 'Open My home', {mt: 22});
  const subject = `Your week near ${where}: ${plural(total, 'thing')} to know`;
  const footer = `You’re getting this because you turned on the weekly email in your BayCounty.me account. ${ui.footLink(manage, 'Change or stop these emails')}<br><br>${ui.ABOUT}`;
  text += `\nOpen My home: ${SITE}/account\nChange or stop these emails: ${manage}\n`;
  const first = secs[0].items[0];
  const html = ui.layout({title: subject, preheader: `${first.title}${total > 1 ? ` and ${total - 1} more` : ''}.`, kicker: `My home · Week of ${nice(f.today)}`,
    hero: {tone: 'teal', icon: 'calendar', eyebrow: esc(f.local_government || 'Bay County'), title: `Your week near ${esc(where)}`}, body, footer});
  return {subject, html, text, items: total};
}

// One emergency notice that reaches a saved home (an evacuation order for its zone, a boil-water notice in its city,
// a weather warning), sent right away when the account turned that topic on for email.
function homeAlertEmail(n, {home, manage}) {
  const LABEL = {evacuation: 'Evacuation order', water: 'Boil-water notice', weather: n.event || 'Weather alert', shelters: 'Shelter open', roads: 'Road closed',
    safety: 'Public safety alert', outages: 'Outage', general: 'Update'};
  const head = LABEL[n.topic] || 'Alert';
  const subject = `${head}${n.topic === 'evacuation' && home && home.zone ? ` for Zone ${home.zone}` : ''}: ${clip(n.title || '', 70)}`;
  const url = `${SITE}/emergency#n-${encodeURIComponent(n.notice_id)}`;
  // home.affected === false: the notice is for another area the account follows, not the saved home's.
  const forHome = home && home.affected !== false;
  const other = home && !forHome ? `This notice is for ${home.notice_area || 'another part of Bay County'}${home.home_area ? `, not ${home.home_area}` : ''}. You get it because your alert settings follow ${home.follows_all ? 'all of Bay County' : home.notice_area || 'more areas'}.` : '';
  const where = forHome ? `This affects your saved home at <b>${esc(home.address)}</b>${home.zone ? ` (evacuation Zone ${esc(home.zone)})` : ''}.` : home ? esc(other) : 'This is for an area you follow in Bay County.';
  const lead = clip(n.summary || n.instruction || '', 400);
  const body = (lead ? ui.p(esc(lead), {size: 17, lh: 27, mb: 18}) : '') +
    ui.across([['Where', esc(home && home.notice_area || n.area || 'Bay County')], ['From', esc(n.source || 'Bay County')], n.issued && ['Posted', esc(itemWhen(n.issued))]].filter(Boolean)) +
    ui.note(where) + ui.button(url, 'See the details', {mt: 4}) +
    ui.small('Always follow instructions from emergency officials. BayCounty.me passes notices along from the National Weather Service, FEMA’s emergency alert system, Bay County and the cities.', 4);
  const footer = `You’re getting this because you asked for emergency alerts by email in your BayCounty.me account. ${ui.footLink(manage, 'Change or stop these emails')}<br><br>${ui.ABOUT}`;
  const plainWhere = forHome ? `This affects your saved home at ${home.address}.` : home ? other : 'This is for an area you follow in Bay County.';
  return {subject, text: `${head}\n\n${n.title || ''}\n${n.summary || ''}\n\n${plainWhere}\n${url}\n\nChange or stop these emails: ${manage}`,
    html: ui.layout({title: subject, preheader: clip(n.summary || n.title || '', 120), kicker: forHome ? 'Alert for your home' : 'Bay County alert', hero: {tone: 'salmon', eyebrow: `Alert · ${esc(head)}`, title: esc(clip(n.title || head, 90))}, body, footer})};
}

module.exports = {accountCodeEmail, accountWelcomeEmail, homeWeeklyEmail, homeAlertEmail, confirmEmail, manageLinkEmail, adminSignInEmail, realtorSignInEmail, realtorReportEmail, digestEmail, weeklyEmail, clip};
