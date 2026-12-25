"""How They Voted page for baycounty.me.

Data: data/votes/votes.json (hand-researched votes) plus data/votes/minutes_votes.json (every motion read from the
official minutes since 2016, data/minutes/export_votes.py). Both are the votes and member-votes datasets in /api/v1.
The browser data is split per government (/data/votes-page/<gov>.json) so a government page loads only its own votes."""
import json, os, html, shutil
from collections import defaultdict, Counter
from city_filter import city_bar, data_g, by_city

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'data', 'votes', 'votes.json')
MINUTES = os.path.join(HERE, '..', 'data', 'votes', 'minutes_votes.json')
e = lambda s: html.escape(str(s if s is not None else ''))
from datetime import date as _date
import re as _re2


def board_name(n):
    return _re2.sub(r'\bCity City\b', 'City', n or '')


def nice(d):
    try:
        return _date.fromisoformat(d[:10]).strftime('%b %-d, %Y')
    except Exception:
        return d or ''


def tally(t):
    return _re2.sub(r'\s*\(.*?\)', '', t or '').strip()


def src_label(v):
    t = (v.get('source_title') or '').lower()
    kind = 'Minutes' if 'minute' in t else 'Agenda' if 'agenda' in t else 'Source'
    return f'{kind}, {nice(v.get("date"))}'


METHOD = [
    'Each vote comes from the official minutes posted by that government. A few recent votes whose minutes aren\'t posted yet come from the agenda packet or local news, and the source link says so.',
    'Panama City, Lynn Haven, Panama City Beach and Parker minutes list how each member voted. Callaway, Mexico Beach and Springfield minutes usually say "carried unanimously" and name only the no votes, so members present are shown as yes. A member shown as absent may also have abstained or stepped out.',
    'Votes since 2016 were read from the official minutes by an automated reader, then checked: the named votes must add up to the printed count, and every voter must have held a seat that day. Votes that fail a check wait for a person to review them before they appear here.',
    'County Commission items on the consent agenda are approved together in one vote. The count shown is that vote.',
    'Many city minutes are scanned images read with text recognition, so a name or number can be misread. Every vote links to its minutes so you can check.',
    'The headline and summary for each vote are rewritten in plain English from the motion in the minutes, without adding anything the minutes don\'t say. The dollar amount is the largest figure in the motion.',
    'Lynn Haven: Judy Vandergrift served through May 2025 and Judy Tinder\'s recorded votes run through September 2026. Corey Langford now holds that seat. Mayor Jesse Nelson was followed by Dave Lowery in early 2026.',
]

GOVS = [('county', 'Bay County Commission', ('bay-',)), ('pc', 'Panama City', ('pc-',)), ('pcb', 'Panama City Beach', ('pcb-',)),
        ('lh', 'Lynn Haven', ('lh-',)), ('cw', 'Callaway', ('cw-',)), ('sp', 'Springfield', ('sp-',)), ('parker', 'Parker', ('parker-',)),
        ('mb', 'Mexico Beach', ('mb-',)), ('schools', 'School Board', ('bds-',))]


def gov_of(body):
    for k, _, pre in GOVS:
        if body.startswith(pre):
            return k
    return 'other'


ORDER = {'no': 0, 'yes': 1, 'abstain': 2, 'absent': 3, 'unknown': 4}
VL = {'yes': 'Yes', 'no': 'No', 'absent': 'Absent', 'abstain': 'Abstained', 'unknown': '?'}


def chips(bm):
    items = sorted((bm or {}).items(), key=lambda kv: ORDER.get(kv[1], 9))
    return ''.join(f'<span class="vchip v-{e(x)}">{e(n)} <b>{VL.get(x, e(x))}</b></span>' for n, x in items)


CAT = {'budget': 'Budget', 'millage': 'Tax rate', 'contract': 'Contract', 'cra': 'CRA', 'land': 'Land', 'land use': 'Land use', 'debt': 'Borrowing',
       'grant': 'Grant', 'property': 'Property', 'fees': 'Fees and rates', 'ordinance': 'Ordinance', 'resolution': 'Resolution',
       'appointment': 'Appointment', 'personnel': 'Personnel', 'settlement': 'Settlement', 'policy': 'Policy',
       'consent agenda': 'Consent agenda', 'procedural': 'Procedural', 'other': 'Other'}
S_MAX = 320  # characters of motion text kept for each vote read from minutes (the full text is in /api/v1)


def all_votes(d):
    """Hand-researched votes plus every vote read from minutes (export_votes.py already drops minutes votes that repeat
    a researched one)."""
    try:
        mv = json.load(open(MINUTES)).get('votes') or []
    except (OSError, ValueError):
        mv = []
    out = list(d['votes'])
    for v in mv:
        s = v.get('summary') or ''
        out.append({**v, 'summary': s if len(s) <= S_MAX else s[:S_MAX].rsplit(' ', 1)[0] + '…', 'minutes': True})
    return out


def vote_people():
    """Person id -> {n: name, k: [[government, name as in the roll calls], ...]}, so one link (?p=<person id>) finds
    every vote a person cast, under every spelling the minutes use (Bill Dozier and William T. Dozier)."""
    import entity_graph as EG
    names = {p['id']: p['name'] for p in (EG.ids._load('people.json') or {'people': []})['people']}
    out = {}
    for r in EG._ds('member-votes'):
        pid = r.get('person_id')
        if not pid or not r.get('member'):
            continue
        x = out.setdefault(pid, {'n': names.get(pid) or r['member'], 'k': []})
        if [r['gov_id'], r['member']] not in x['k']:
            x['k'].append([r['gov_id'], r['member']])
    for r in EG._ds('officeholder-terms'):  # seats held, so the year chart can say "Not in office" for years between seats
        if r.get('person_id') in out:
            out[r['person_id']].setdefault('t', []).append([r.get('start_date') or '0000', r.get('end_date') or '9999'])
    return out


def votes_page(out_dir):
    d = json.load(open(SRC))
    bodies = {b['id']: b for b in d['bodies']}
    vs = sorted(all_votes(d), key=lambda v: v.get('date') or '', reverse=True)
    cnt = Counter(v['body'] for v in vs)
    import re as _re

    def is_split(v):
        if isinstance(v.get('by_member'), dict) and 'no' in v['by_member'].values():
            return True
        m = _re.search(r'(\d+)\s*(?:-|to)\s*(\d+)', v.get('tally') or '')
        return bool(m and int(m.group(2)) > 0)
    split = [v for v in vs if is_split(v)]
    # per-member tallies (only members with recorded roll calls)
    mem = defaultdict(lambda: Counter())
    for v in vs:
        for n, x in (v.get('by_member') or {}).items():
            mem[(v['body'], n)][x] += 1
    data = {'bodies': {k: {'n': board_name(b['name']), 'g': gov_of(k)} for k, b in bodies.items()}, 'cat': CAT,
            'govs': [[k, n] for k, n, _ in GOVS if any(gov_of(v['body']) == k for v in vs)],
            'votes': [{'b': v['body'], 'g': gov_of(v['body']), 'd': v.get('date'), 'dn': nice(v.get('date')), 'c': v.get('category'), 'i': v.get('item'), 'a': v.get('amount'), 'o': v.get('outcome'), 't': tally(v.get('tally')),
                       'm': v.get('by_member') or {}, 'x': is_split(v), 'h': v.get('headline') or v.get('item'), 's': v.get('summary') or v.get('plain_summary'),
                       'u': v.get('source_url'), 'ut': v.get('source_title'), 'ul': src_label(v)} for v in vs]}
    # one file per government; votes-page.json keeps the lists and names, with each government's file and count
    per_g = defaultdict(list)
    for v in data['votes']:
        per_g[v['g']].append(v)
    os.makedirs(os.path.join(out_dir, 'data', 'votes-page'), exist_ok=True)
    for g, rows in per_g.items():
        json.dump({'cat': CAT, 'votes': rows}, open(os.path.join(out_dir, 'data', 'votes-page', f'{g}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    meta = {k: data[k] for k in ('bodies', 'cat', 'govs')}
    meta['people'] = vote_people()
    meta['files'] = {g: {'url': f'/data/votes-page/{g}.json', 'n': len(rows)} for g, rows in per_g.items()}
    json.dump(meta, open(os.path.join(out_dir, 'data', 'votes-page.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    shutil.copy(os.path.join(HERE, 'votes.js'), os.path.join(out_dir, 'assets', 'votes.js'))

    roster = ''
    for k, b in bodies.items():
        ms = [m for m in b.get('members', []) if isinstance(m, dict)]
        if not ms:
            continue
        rows = ''
        for m in ms:
            c = mem.get((k, m['name']), Counter())
            rec = sum(c.values())
            rows += f'<tr><th scope="row">{e(m["name"])}</th><td class="small">{e(m.get("seat"))}</td><td class="small">{e(m.get("term_end"))}</td><td class="num">{rec or "—"}</td><td class="num">{c["no"] or ("0" if rec else "—")}</td></tr>'
        roster += f'''<details class="tbl-toggle"{data_g(gov_of(k))}{" open" if cnt[k] else ""}><summary>{e(board_name(b["name"]))} <span class="muted">· {cnt[k]} votes recorded</span></summary><div class="tablewrap"><table class="tx-table"><thead><tr><th scope="col">Member</th><th scope="col">Seat</th><th scope="col">Term</th><th scope="col" class="num">Recorded votes</th><th scope="col" class="num">Voted no</th></tr></thead><tbody>{rows}</tbody></table></div>{f'<p class="note"><a class="src" href="{e(b["source_url"])}" target="_blank" rel="noopener">Roster source</a></p>' if b.get("source_url") else ""}</details>'''
    def card(v):
        meta = ' · '.join(x for x in [nice(v.get('date')), CAT.get(v.get('category'), v.get('category') or ''), ('$' + format(v['amount'], ',.0f')) if v.get('amount') else ''] if x)
        return f'''<li class="fd vt"{data_g(gov_of(v["body"]))} data-d="{e(v.get("date") or "")}" data-n="{e(v.get("headline") or v.get("item") or "")}"><div class="vt-top"><span class="vt-board">{e(board_name(bodies.get(v["body"], {}).get("name", v["body"])))}</span><span class="badge warn">{e(tally(v.get("tally")))} {e((v.get("outcome") or "").capitalize())}</span></div>
      <span class="vt-meta muted">{e(meta)}</span>
      <div class="vt-h">{e(v.get("headline") or v.get("item"))}</div>
      <p class="vt-s">{e(v.get("summary") or v.get("plain_summary") or "")}</p>
      {f'<p class="votes-row">{chips(v.get("by_member"))}</p>' if v.get("by_member") else ""}
      <a class="src" href="{e(v.get("source_url"))}" target="_blank" rel="noopener" title="{e(v.get("source_title") or "")}">{e(src_label(v))}</a></li>'''
    # the 25 newest split votes, plus each government's own newest, so the list still has content for one city
    keep = {id(v) for v in split[:25]}
    for g in {gov_of(v['body']) for v in split}:
        keep |= {id(v) for v in [x for x in split if gov_of(x['body']) == g][:10]}
    sp_html = ''.join(card(v) for v in split if id(v) in keep)
    gk = [k for k, _, _ in GOVS if any(gov_of(v['body']) == k for v in vs)]
    def per(fn):
        return by_city({'': fn(vs, None), **{k: fn([v for v in vs if gov_of(v['body']) == k], k) for k in gk}})
    def boards(xs, k):
        bs = [b for b in bodies if not b.endswith('-cra') and (k is None or gov_of(b) == k)]
        return f'{sum(1 for b in bs if cnt[b] or cnt[b.split("-")[0] + "-cra"])} of {len(bs)}'
    missing = [board_name(bodies[k]['name']) for k in bodies if not cnt[k] and not k.endswith('-cra')]
    ds = sorted(v['date'] for v in vs if v.get('date'))
    span = f"{_date.fromisoformat(ds[0]).strftime('%b %Y')} to {_date.fromisoformat(ds[-1]).strftime('%b %Y')}" if ds else ''
    try:
        updated = nice(json.load(open(MINUTES)).get('as_of') or d.get('as_of') or '')
    except (OSError, ValueError):
        updated = nice(d.get('as_of') or '')
    return f'''<div class="page tax">
  <header class="tx-top"><div class="tx-brand"><span class="eyebrow">Accountability · Votes</span><h1>How they voted</h1>
    <p class="lede">Budgets, tax rates, big contracts, land deals and borrowing are decided by recorded votes. Here's how each elected official voted on every motion in the official minutes since 2016.</p></div>
    <div class="stamp"><button type="button" class="pdf-btn" id="pdf"><svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2v8m0 0l-3-3m3 3l3-3M3 12v2h10v-2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>Export PDF</button><span>Minutes {e(span)}<br>Data updated {e(updated)}</span></div></header>
  {city_bar(gk, legacy='g', hide=True)}
  <div class="ct-strip">
    <div class="ct-scell"><span class="ct-skick">Votes recorded</span><span class="ct-sval"{per(lambda xs, k: f"{len(xs):,}")}>{len(vs):,}</span><span class="ct-ssub">Each one links to its minutes</span></div>
    <div class="ct-scell"><span class="ct-skick is-red">Split votes</span><span class="ct-sval is-red"{per(lambda xs, k: sum(1 for v in xs if is_split(v)))}>{len(split)}</span><span class="ct-ssub">Not unanimous</span></div>
    <div class="ct-scell"><span class="ct-skick">Tax rate votes</span><span class="ct-sval"{per(lambda xs, k: sum(1 for v in xs if v.get("category") == "millage"))}>{sum(1 for v in vs if v.get("category") == "millage")}</span><span class="ct-ssub">Millage adoptions</span></div>
    <div class="ct-scell"><span class="ct-skick">Boards covered</span><span class="ct-sval"{per(boards)}>{boards(vs, None)}</span><span class="ct-ssub">Every county, city and School Board</span></div>
  </div>
  <section class="explain"><div class="ex-txt"><span class="eyebrow">The simple version</span><h2>Reading the votes</h2>
    <ol class="ex-steps">
      <li><b>Most votes are unanimous.</b> Many items pass 5-0, often together on a "consent agenda" with no discussion. A unanimous vote still means every member approved it.</li>
      <li><b>Split votes show disagreement.</b> When the tally isn't unanimous, those are the decisions where members saw it differently. They're listed first below.</li>
      <li><b>Absent isn't a no.</b> Members who missed a meeting are shown as absent.</li>
    </ol></div></section>
  <section class="tx-sec"><div class="sec-hd"><h2 id="split">Split votes</h2><span class="muted">Most recent first</span></div><ol class="findings" data-tt-list data-city-empty="No split votes recorded for {{city}} yet." aria-label="Split votes">{sp_html}</ol></section>
  <section class="tx-sec"><div class="sec-hd"><h2 id="all">Every recorded vote</h2><span class="muted">Filter by government, member, year or outcome</span></div>
    <div class="vt-filters">
      <input id="vtQ" type="search" placeholder="Search votes, vendors or names" aria-label="Search votes" class="vf-q">
      <label class="vf" hidden><span>Government</span><select id="vtG" data-city-link><option value="">All governments</option></select></label>
      <label class="vf"><span>Member</span><select id="vtM"><option value="">Anyone</option></select></label>
      <label class="vf"><span>Type</span><select id="vtC"><option value="">All types</option></select></label>
      <label class="vf"><span>Year</span><select id="vtY"><option value="all">All years</option></select></label>
      <label class="vf"><span>Outcome</span><select id="vtO"><option value="">All votes</option><option value="split">Split votes</option><option value="unan">Unanimous</option><option value="failed">Failed motions</option></select></label>
      <label class="vf"><span>Sort</span><select id="vtSort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="amt">Largest amount</option><option value="close">Closest votes</option><option value="az">Item A to Z</option></select></label>
    </div>
    <div class="vt-status"><span id="vtCount" class="muted" aria-live="polite">Loading votes…</span><span id="vtMember" class="vt-memsum"></span><button type="button" class="linkbtn" id="vtClear" hidden>Clear filters</button><button type="button" class="tt-csv" id="vtCsv">Download CSV</button></div>
    <div id="vtYears" class="vt-years" hidden></div>
    <ol class="findings" id="vtList"></ol><button type="button" class="pill" id="vtMore">Show more</button></section>
  <section class="tx-sec"><div class="sec-hd"><h2 id="who">Members and their records</h2><span class="muted">Counts cover only the votes recorded on this page</span></div>{roster}</section>
  <section class="tx-sec method"><div class="sec-hd"><h2 id="src">Coverage and gaps</h2></div>
    <p>{f"Not yet compiled: {e(', '.join(missing))}. Their minutes are being reviewed and will be added." if missing else ""} Votes come from official minutes; where minutes give only a tally, members are shown as "unknown". Minutes for Lynn Haven, Callaway, Panama City Beach, Mexico Beach, Parker and Springfield are mostly scanned and were read with text recognition, so check the linked minutes before relying on any single vote.</p>
    <h3 class="m-h">How we read the minutes</h3>
    <ul class="plain">{''.join(f"<li>{x}</li>" for x in METHOD)}</ul>
    {f'<details class="gaps"><summary>What we couldn\'t find ({len(d.get("gaps") or [])})</summary><ul>' + ''.join(f"<li>{e(g)}</li>" for g in d.get("gaps") or []) + '</ul></details>' if d.get("gaps") else ''}</section>
</div>
<link rel="stylesheet" href="/assets/tax.css">
<script src="/assets/votes.js" defer></script>'''
