"""Home page for baycounty.me: a photo of the county with the address search, today's facts, a photo card per menu
section, this week, and the money in one band."""
import json, os, html
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')


def _j(*p):
    return json.load(open(os.path.join(DATA, *p)))


def M(n, d=1):
    return f'${n/1e9:,.2f}B' if n >= 1e9 else f'${n/1e6:,.{d}f}M'


def stats():
    from tax_page import build_data
    td = build_data(); lv = {g: v[td['levyYear']] for g, v in td['levy'].items()}; lv_tot = sum(lv.values())
    cra = _j('merged.json')['payments']
    cra_done = [p for p in cra if p['count'] and p['amount'] and p['status'] in ('Spent', 'Committed')]  # planned and budgeted records are not counted
    cra_spent = sum(p['amount'] for p in cra_done)
    mi = _j('michael', 'michael.json'); pa = mi['fema_pa']['bay_totals']
    da = _j('debt_audit', 'debt_audit.json')
    debt = sum(x['total_debt'] for x in da['debt'] if x['total_debt'])
    latest = {}
    for a in da['audits']:
        latest.setdefault(a['government'], a)
    findings = sum(len(a['findings']) for a in latest.values())  # latest audit of each entity, the same scope as the repeats
    repeats = sum(1 for a in latest.values() for f in a['findings'] if f.get('repeat'))
    ts = _j('tourism', 'tourism_surtax.json')
    bt25 = sum(c['amount'] for c in ts['bed_tax']['collections'] if c['fy'] == 2025)
    pcb25 = sum(c['amount'] for c in ts['bed_tax']['collections'] if c['fy'] == 2025 and c['district'] == 'Panama City Beach')
    sp = ts['infra_surtax']['projects']
    done = sum(1 for p in sp if p['status'] == 'completed')
    ct = _j('contracts', 'contracts.json'); ct_n = sum(1 for c in ct['contracts'] if c.get('amount'))
    rec = _j('amendment3', 'rec_bay.json')
    a3 = -sum(r['impact']['FY2029'] for r in rec['bay'])
    return dict(lv_tot=lv_tot, school_share=lv['school'] / lv_tot, ngovs=len(td['govs']), cra_spent=cra_spent, cra_n=len(cra_done),
                fema=pa['federal_obligated'], fema_n=pa['projects'], ia=mi['fema_ia']['bay_total_approved_ihp_owners_plus_renters'],
                debt=debt, findings=findings, repeats=repeats, bt25=bt25, pcb_share=pcb25 / bt25, sp_n=len(sp), sp_done=done, a3=a3, ct_n=ct_n)


def topics(s):
    """(href, eyebrow, heading, blurb, stat, stat label) for every topic card; also used for link-preview images."""
    return [
        ('/public-money/tax-dollars', 'Tax Dollars', 'How your tax dollars are allocated', 'Your property tax bill, slice by slice, and where each government gets and spends its money.', M(s['lv_tot']), 'property tax levied, FY2026'),
        ('/public-money/cra-spending', 'CRA Spending', "Where the CRA money goes", 'Map and ledger of what the six redevelopment agencies bought, built and granted, and who was paid.', M(s['cra_spent']), f'documented across {s["cra_n"]} records'),
        ('/public-money/hurricane-michael', 'Hurricane Michael', 'Where the recovery money went', 'Every FEMA rebuilding project, aid to households, Rebuild Florida awards and debris costs.', M(s['fema'], 0), f'FEMA rebuilding money, {s["fema_n"]} projects'),
        ('/public-money/sales-tax-projects', 'Sales Tax Projects', 'Promised vs built', 'Every half-cent sales tax project on the county map, with its status, plus the school half-cent.', f'{s["sp_done"]:,} of {s["sp_n"]:,}', 'projects marked completed'),
        ('/public-money/tourist-tax', 'Tourist Tax', 'What visitors pay, and where it goes', 'Ten years of bed tax collections, how the pennies are split and what Visit PCB spends.', M(s['bt25']), f'collected in FY2025, {s["pcb_share"]:.0%} from the PCB zone'),
        ('/compare', 'Debt', 'What local governments owe', 'Debt per resident for every government, side by side; each government\'s page lists its bonds and loans.', M(s['debt']), 'owed, latest audit of each (FY2024 or FY2025)'),
        ('/governments', 'Audit Findings', 'What the auditors found', 'Up to three years of audit findings in plain English on each government\'s page, including problems that keep coming back.', f'{s["findings"]}', f'findings in the latest audits, {s["repeats"]} of them repeats'),
        ('/public-money/fees-and-bills', 'Fees & Bills', 'Fees on your tax bill, and water and garbage', 'Fire, stormwater and other flat fees, plus a typical monthly utility bill in each city.', '$28.1M', 'in flat fees on FY2026 tax bills'),
        ('/people', 'Officials', 'Officials and pay', 'Every official and candidate, the five county officers, and what top officials are paid.', '5', 'independently elected county officers'),
        ('/public-money/contracts', 'Contracts', 'Who gets the contracts', 'Major contracts since 2022: winners, how they were awarded, change orders and who the county paid most.', str(s['ct_n']), 'contracts tracked'),
        ('/public-money/amendment-3', 'Amendment 3', 'Passed: what changes, and when', 'The bigger homestead exemption starts with 2027 tax bills: your bill before and after, and the state\'s estimates.', M(s['a3']), 'less for Bay governments in FY2029 (state est.)'),
    ]


# ---- Tax bill and budget figures for the Your money band ----

AREA_SHORT = {'Panama City - Downtown DIB': 'Downtown Panama City', 'unincorporated': 'Unincorporated',
              'unincorporated - beach area': 'Unincorporated beach'}
DEFAULT_AREA = 'Lynn Haven'
DEFAULT_VALUE = 200000


def bill_data():
    """Rates by taxing authority and the stack each area pays, latest tax year (tax/millage.json via tax_page).
    The same numbers are in the property-tax-rates and tax-districts datasets."""
    from tax_page import build_data, FY
    td = build_data()
    i = len(td['years']) - 1
    used = {a for d in td['districts'] for a in d['stack']}
    auth = {a: {'n': v['n'], 'g': v['g'], 'm': v['m'][i]} for a, v in td['auth'].items() if a in used}
    areas = [{'id': d['id'], 'n': AREA_SHORT.get(d['id'], d['label']), 'stack': d['stack'], 't': d['total'][i]} for d in td['districts']]
    return {'year': td['years'][i], 'fy': FY[i], 'auth': auth, 'areas': areas, 'value': DEFAULT_VALUE, 'area': DEFAULT_AREA}


def budget_data():
    """This year's adopted budgets: the total for every government, and the everyday General Fund
    spending of the county and cities grouped by service (same grouping as the budget explorer)."""
    from money_pages import SERVICES, _bench
    from govs import GOVS
    d = _j('civic', 'budgets_detail.json')
    kind = {g['key']: g['kind'] for g in GOVS}
    svc = {}
    for g in d['governments']:
        if kind.get(g['gov']) == 'schools':
            continue
        for k, v in _bench(g.get('general_fund_departments')).items():
            if k != 'total':
                svc[k] = svc.get(k, 0) + v['amount']
    names = dict(SERVICES)
    fy = d['governments'][0]['fiscal_year'].split(' ')[0]
    # the headline total is the adopted FY2027 budget of each government as it published it (Panama City's leaves out interfund
    # transfers; the county's and Parker's final-hearing figures await posted minutes); governments with no total are named, not guessed
    from page_datasets import government_years
    y27 = {r['gov_id']: r for r in government_years() if r['fiscal_year'] == 2027}
    have = [g for g in GOVS if (y27.get(g['key']) or {}).get('budget_total')]
    missing = [g['short'] for g in GOVS if g not in have]
    pending = [g['short'] for g in have if 'final hearing' in (y27[g['key']].get('budget_status') or '')]  # hearing held, minutes not posted yet
    return {'fy': fy, 'total': sum(g['total'] for g in d['governments']), 'n': len(d['governments']),
            'total27': sum(y27[g['key']]['budget_total'] for g in have), 'n27': len(have), 'n_all': len(GOVS), 'missing27': missing, 'pending27': pending,
            'services': sorted(((names[k], v) for k, v in svc.items()), key=lambda r: -r[1])}


def _money(v):
    return f'${round(v):,}'


# ---- Home page (2026-12 "Civic Atlas" layout): split masthead with address lookup + auto-generated GIS map from
# geo/basemap.json, hairline-ruled Today strip, interactive 2026 tax & money ledger, and ruled directory + this week. ----

# the links each homepage section shows first; the rest of its menu section opens under "All N"
DOOR_PICKS = {'Living here': ['/my-address', '/utilities', '/schools', '/beaches', '/restaurants', '/emergency'],
              'Your money': ['/public-money/tax-dollars', '/public-money/fees-and-bills', '/compare', '/public-money/cra-spending', '/public-money/contracts', '/public-money/votes'],
              'Your government': ['/people', '/governments', '/connections', '/connections/campaign-gifts', '/connections/overlaps', '/elections/results'],
              'Get involved': ['/meetings', '/notices', '/volunteer', '/alerts', '/records-request', '/this-week']}
# how the tax-bill sentence names each area ("A $200,000 home in ... pays")
AREA_IN = {'Panama City - Downtown DIB': 'downtown Panama City', 'unincorporated': 'unincorporated Bay County',
           'unincorporated - beach area': 'the unincorporated beach area'}


def _dp_simplify(ring, eps=2.8):
    """Douglas-Peucker simplification for SVG map paths."""
    import math
    if len(ring) <= 3:
        return ring
    def dist(p, a, b):
        if a == b:
            return math.hypot(p[0] - a[0], p[1] - a[1])
        t = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))
        return math.hypot(p[0] - (a[0] + t * (b[0] - a[0])), p[1] - (a[1] + t * (b[1] - a[1])))
    dmax, idx = 0.0, 0
    for i in range(1, len(ring) - 1):
        dd = dist(ring[i], ring[0], ring[-1])
        if dd > dmax:
            dmax, idx = dd, i
    if dmax > eps:
        return _dp_simplify(ring[:idx + 1], eps)[:-1] + _dp_simplify(ring[idx:], eps)
    return [ring[0], ring[-1]]


def _county_map_svg(default_area, gov_slugs):
    """Build an interactive SVG map of the county and its cities directly from geo/basemap.json.
    Zero manual artwork: any county with a basemap.json gets an accurate clickable map automatically."""
    import math
    bm_path = os.path.join(HERE, '..', 'geo', 'basemap.json')
    if not os.path.exists(bm_path):
        return ''
    bm = json.load(open(bm_path))
    pts = []
    def collect(obj):
        if isinstance(obj, list) and obj and isinstance(obj[0], (int, float)):
            pts.append(obj)
        elif isinstance(obj, list):
            for x in obj:
                collect(x)
        elif isinstance(obj, dict):
            for x in obj.values():
                collect(x)
    collect(bm.get('county', []))
    if not pts:
        return ''
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    minx, maxx = min(xs) - 0.03, max(xs) + 0.03
    miny, maxy = min(ys) - 0.03, max(ys) + 0.03
    mid_lat = (miny + maxy) / 2
    coslat = math.cos(math.radians(mid_lat))
    W, H = 360.0, 390.0
    scale = min(W / ((maxx - minx) * coslat), H / (maxy - miny)) * 0.92
    ox = (W - (maxx - minx) * coslat * scale) / 2
    oy = (H - (maxy - miny) * scale) / 2

    def proj(p):
        return (round(ox + (p[0] - minx) * coslat * scale, 1), round(oy + (maxy - p[1]) * scale, 1))

    def to_path(geom, eps=2.4, min_box=18.0):
        out = []
        def walk(g):
            if not g:
                return
            if isinstance(g[0], list) and g[0] and isinstance(g[0][0], (int, float)):
                pr = [proj(p) for p in g]
                sr = _dp_simplify(pr, eps)
                px = [p[0] for p in sr]
                py = [p[1] for p in sr]
                if len(sr) >= 3 and (max(px) - min(px)) * (max(py) - min(py)) >= min_box:
                    out.append('M' + 'L'.join(f'{x},{y}' for x, y in sr) + 'Z')
            elif isinstance(g[0], list):
                for sub in g:
                    walk(sub)
        walk(geom)
        return ''.join(out)

    county_d = to_path(bm.get('county', []), eps=1.8, min_box=12.0)
    # Optional custom label offsets for Bay County cities so zero labels collide
    LABEL_POS = {
        'Panama City Beach': ('PCB', -14, 18),
        'Lynn Haven': ('Lynn Haven', 0, -14),
        'Panama City': ('Panama City', -24, 16),
        'Springfield': ('Springfield', 22, -2),
        'Parker': ('Parker', -10, 14),
        'Callaway': ('Callaway', 20, 6),
        'Mexico Beach': ('Mexico Beach', -18, 4),
    }
    city_paths = []
    city_labels = []
    for cname, geom in (bm.get('cities') or {}).items():
        d = to_path(geom, eps=2.4, min_box=16.0)
        if not d:
            continue
        cpts = []
        def colc(g):
            if isinstance(g, list) and g and isinstance(g[0], (int, float)):
                cpts.append(proj(g))
            elif isinstance(g, list):
                for x in g:
                    colc(x)
        colc(geom)
        cx = round(sum(x for x, _ in cpts) / len(cpts), 1)
        cy = round(sum(y for _, y in cpts) / len(cpts), 1)
        short, dx, dy = LABEL_POS.get(cname, (cname, 0, -8))
        sel = ' is-sel' if cname == default_area else ''
        slug = gov_slugs.get(cname, '')
        ea = html.escape(cname, quote=True)
        city_paths.append(
            f'<path class="at-city{sel}" data-map-area="{ea}" data-slug="{html.escape(slug, quote=True)}" '
            f'd="{d}" role="button" tabindex="0" aria-label="Select {ea}"/>'
        )
        city_labels.append(
            f'<g class="at-clbl{sel}" data-map-area="{ea}" data-slug="{html.escape(slug, quote=True)}">'
            f'<circle cx="{cx}" cy="{cy}" r="3"/>'
            f'<text x="{round(cx + dx, 1)}" y="{round(cy + dy, 1)}" text-anchor="middle">{html.escape(short)}</text></g>'
        )

    return (
        f'<svg class="at-map-svg" viewBox="0 0 {int(W)} {int(H)}" role="img" aria-label="Interactive map of cities">'
        f'<rect class="at-water" width="{int(W)}" height="{int(H)}" rx="10"/>'
        f'<g class="at-grid" aria-hidden="true">'
        f'<line x1="0" y1="95" x2="360" y2="95"/><line x1="0" y1="195" x2="360" y2="195"/><line x1="0" y1="295" x2="360" y2="295"/>'
        f'<line x1="90" y1="0" x2="90" y2="390"/><line x1="180" y1="0" x2="180" y2="390"/><line x1="270" y1="0" x2="270" y2="390"/>'
        f'</g>'
        f'<path class="at-county" d="{county_d}" fill-rule="evenodd"/>'
        f'{"".join(city_paths)}'
        f'{"".join(city_labels)}'
        f'</svg>'
    )


def _img(r, cls='', eager=False, big=False, alt=None):
    """An <img> for a site-photos row: the small copy for cards, the big one (with the small in srcset) for bands."""
    e = html.escape
    alt = r['title'] if alt is None else alt
    if big and r['small_path'] != r['photo_path']:
        src = (f'src="{e(r["photo_path"])}" srcset="{e(r["small_path"])} 800w, {e(r["photo_path"])} 1600w" sizes="(max-width: 640px) 100vw, 1360px"')
    else:
        src = f'src="{e(r["small_path"])}"'
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" {src} alt="{e(alt)}" {load} decoding="async">'


def _credit(r, cls='h-pc-credit'):
    from site_photos import credit_html
    return f'<p class="{cls}">{html.escape(r["title"])} · {credit_html(r)}</p>'


def _doors():
    """Ruled index columns for each menu section (site_menu.menu()), so the homepage and menu stay in sync."""
    from site_menu import menu, links
    out = []
    idx = 0
    for m in menu():
        if m.get('footer') or m.get('season'):
            continue
        idx += 1
        ls = links(m)
        start_item = m.get('start') or ls[0]
        picks = [l for h in DOOR_PICKS.get(m['label'], []) for l in ls if l['href'] == h and l['href'] != start_item['href']]
        if not picks:
            picks = [l for l in ls if l['href'] != start_item['href']][:5]
        shown_hrefs = {start_item['href']} | {l['href'] for l in picks}
        rest = [l for l in ls if l['href'] not in shown_hrefs]
        li = lambda l: f'<li><a href="{l["href"]}">{html.escape(l["label"])}</a></li>'
        more = (f'<details class="h-more"><summary>All {len(ls)} pages</summary><ul>{"".join(li(l) for l in rest)}</ul></details>' if rest else '')
        out.append(
            f'<div class="h-at-col">'
            f'<div class="h-at-col-hd"><h3><a href="{start_item["href"]}">0{idx}. {html.escape(m["label"])}</a></h3>'
            f'<span class="h-at-cnt">{len(ls)}</span></div>'
            f'<p class="h-at-col-q">{html.escape(m["question"])}</p>'
            f'<ul class="h-at-links">'
            f'<li class="h-at-start"><a href="{start_item["href"]}">Start: {html.escape(start_item["label"])} →</a></li>'
            f'{"".join(li(l) for l in picks[:4])}'
            f'</ul>{more}</div>'
        )
    return ''.join(out)


def _election_card():
    """The Today strip's election card, in election season only: where to vote until Election Day, then results."""
    from site_menu import election_season, ELECTION_DAY
    from ui import ico
    t = date.today()
    if not election_season(t):
        return ''
    day = f"{ELECTION_DAY.strftime('%a %b')} {ELECTION_DAY.day}"
    if t < ELECTION_DAY:
        href, title, sub = '/elections/voting', f'Election Day · {day}', 'Where and when to vote'
    elif t == ELECTION_DAY:
        href, title, sub = '/elections/live', 'Election Day is today', 'Live results from 7 p.m.'
    elif (t - ELECTION_DAY).days <= 17:
        href, title, sub = '/elections/live', 'Election results', f'The {ELECTION_DAY.strftime("%B")} {ELECTION_DAY.day} count, race by race'
    else:
        href, title, sub = '/elections/results', 'Election results', f'The {ELECTION_DAY.strftime("%B")} {ELECTION_DAY.day} election'
    return f'<a class="h-td" href="{href}">{ico("vote", "salmon")}<span><b>{title}</b><span>{sub}</span></span></a>'


def _election_banner():
    """Banner across the top of the homepage from Election Day until the count is 17 days old: links to /elections/live.
    home.js fills in the live status (precincts in, ballots counted) from /api/v1/election-live."""
    from site_menu import ELECTION_DAY
    d = (date.today() - ELECTION_DAY).days
    if d < 0 or d > 17:
        return ''
    when = 'Election night' if d <= 1 else f'{ELECTION_DAY.strftime("%B")} {ELECTION_DAY.day} election'
    sub = 'Live results from 7 p.m., updated every few seconds' if d <= 1 else 'Results race by race'
    return (f'<a class="h-elb" id="hElb" href="/elections/live"><span class="h-elb-live" id="hElbTag"><i aria-hidden="true"></i>Live</span>'
            f'<span class="h-elb-t"><b>{when}: Bay County results</b><span id="hElbSub">{sub}</span></span>'
            f'<span class="h-elb-go">See results<span class="ico i-arrow" aria-hidden="true"></span></span></a>')


def _today():
    """Live cards: today's beach flag, active alerts, the next public meeting and, in election season, the election.
    A signed-in resident's trash card (#hTrash) stays hidden unless their saved home's pickup is today, or tomorrow once
    it's evening (home.js). The alert map (#hAlertMap) goes under the strip, filled by home.js."""
    from datetime import datetime
    from page_datasets import beach_conditions, emergency_notices
    from govs import _load
    from ui import ico
    card = lambda href, icon, tone, title, sub, id='': (f'<a class="h-td" href="{href}"{f" id={chr(34)}{id}{chr(34)}" if id else ""}>{ico(icon, tone)}<span><b>{title}</b>'
                                                        f'<span>{sub}</span></span></a>')
    fc = sorted((r for r in beach_conditions() if r['kind'] == 'forecast'), key=lambda r: r['sort_order'])
    now = fc[0] if fc else {}
    flag = now.get('flag_color')
    beach = card('/beaches', 'flag', 'amber', html.escape(f'{flag} beach flag') if flag else 'Beach flags',
                 html.escape(f"{now['rip_current_risk']} rip current risk") if now.get('rip_current_risk') else "Today's flag at each beach")
    act = [n for n in emergency_notices() if n.get('status') == 'active' and not n.get('same_as')]
    kinds = {'weather': 'weather', 'boil-water': 'boil-water', 'evacuation': 'evacuation', 'road': 'road', 'utility': 'utility', 'safety': 'safety'}
    if act:
        by = {}
        for n in act:
            k = kinds.get(n['kind'], 'other')
            by[k] = by.get(k, 0) + 1
        sub = ', '.join(f'{v} {k}' for k, v in sorted(by.items(), key=lambda x: -x[1]))
        alerts = card('/emergency', 'storm', 'salmon', f'{len(act)} active notice{"s" if len(act) != 1 else ""}', html.escape(sub), 'hAlerts')
    else:
        alerts = card('/emergency', 'storm', 'salmon', 'No active alerts', 'Weather, boil-water and road notices', 'hAlerts')
    md = _load().get('meetings') or {'boards': [], 'meetings': []}
    boards = {b['id']: b for b in md.get('boards', [])}
    stamp = datetime.now().strftime('%Y-%m-%dT%H:%M')
    up = sorted((m for m in md['meetings'] if not m.get('past') and (m.get('start') or '') >= stamp), key=lambda m: m['start'])
    if up:
        m0 = up[0]
        dt = datetime.fromisoformat(m0['start'][:16])
        when = f"{dt.strftime('%a %b')} {dt.day}"
        meet = card('/meetings', 'calendar', 'blue', 'Next meeting · ' + when, html.escape(boards.get(m0['board'], {}).get('name') or m0['board']))
    else:
        meet = card('/meetings', 'calendar', 'blue', 'Meetings', 'When every board meets, with agendas')
    # each government's next few meetings, so a signed-in resident's card shows their own government's (home.js)
    per = {}
    for m in up:
        g = boards.get(m['board'], {}).get('gov') or 'county'
        if len(per.setdefault(g, [])) < 3:
            per[g].append([m['start'][:16], boards.get(m['board'], {}).get('name') or m['board']])
    if up:
        meet = meet.replace('<a class="h-td" href="/meetings">', f'<a class="h-td" href="/meetings" id="hMeet" data-next="{html.escape(json.dumps(per, separators=(",", ":")))}">', 1)
    trash = (f'<a class="h-td" id="hTrash" href="/utilities" hidden>{ico('trash', 'teal')}<span><b id="hTrashT"></b>'
             f'<span id="hTrashS"></span></span></a>')
    amap = '<div class="h-td h-amap" id="hAlertMap" hidden><a id="hAlertMapT" href="/emergency"></a><div id="hAlertMapBox" role="img" aria-label="Map of where this alert applies"></div></div>'
    return trash + beach + alerts + meet + _election_card(), amap


def _week():
    """This week: the special event on now (its road-closure page, with a photo) beside the next one-off events from
    the community-events dataset. Built daily; with no special event the list runs the full width."""
    import datetime as dtm
    from events_page import rows, _time
    from special_events import events as special
    from site_photos import photo
    from place import NAME
    e = html.escape
    rs = rows()
    today = date.today()
    t0, wk, soon = today.isoformat(), (today + dtm.timedelta(days=6)).isoformat(), (today + dtm.timedelta(days=21)).isoformat()
    n_week = sum(1 for r in rs if t0 <= r['starts'][:10] <= wk or r['starts'][:10] <= t0 <= (r['ends'] or r['starts'])[:10])
    cand = [r for r in rs if not r['recurring'] and r['category'] != 'Public meeting' and t0 < r['starts'][:10] <= soon]
    cand.sort(key=lambda r: (r['category'] == 'Library', r['starts']))  # community and chamber events before library programs
    seen, picks = set(), []
    for r in cand:
        if r['title'] in seen:
            continue
        seen.add(r['title'])
        picks.append(r)
    feat = ''
    for ev in special():
        first = (dtm.date.fromisoformat(ev['starts_at'][:10]) - dtm.timedelta(days=7)).isoformat()
        if first <= t0 <= ev['ends_at'][:10]:
            ph = photo('event:' + ev['id']) or photo('feature')
            day = dtm.date.fromisoformat(ev.get('race_day') or ev['starts_at'][:10])
            n = len(ev['closures'])
            img = _img(ph, 'h-pc-fimg', big=True, alt='') if ph else ''
            feat = (f'<a class="h-pc-feat" href="{e(ev["page"])}">{img}<span class="h-pc-fbody">'
                    f'<span class="h-pc-tag">{day.strftime("%A, %b")} {day.day} · {e(ev["town"])}</span><b>{e(ev["name"])}</b>'
                    f'<span>{n} road closures and delays. See what\'s closed now and play through the day on the map.</span>'
                    f'<span class="h-pc-btn">See the closure map →</span></span></a>')
            if ph:
                feat = f'<div class="h-pc-featw">{feat}{_credit(ph, "h-pc-fcred")}</div>'
            break
    picks = sorted(picks[:4 if feat else 6], key=lambda r: r['starts'])

    def row(r):
        d = dtm.date.fromisoformat(r['starts'][:10])
        when = d.strftime('%A') + ('' if r['all_day'] else ', ' + _time(r['starts']))
        where = ' · '.join(e(x) for x in (when, r['venue'] or r['town']) if x)
        return (f'<li><span class="h-pc-date" aria-hidden="true"><b>{d.strftime("%b").upper()}</b>{d.day}</span>'
                f'<span><a href="{e(r["url"])}" rel="noopener">{e(r["title"])}</a><small>{where}</small></span></li>')
    lst = (f'<div class="h-pc-list"><ul>{"".join(row(r) for r in picks) or "<li class=ev-none>No one-off events listed in the next three weeks.</li>"}</ul>'
           f'<a class="h-pc-lmore" href="/meetings">Public meetings this week →</a></div>')
    return f'''<section class="h-pc-sec" aria-labelledby="hweek">
    <div class="h-sec-hd"><div><h2 id="hweek" class="h-pc-h2">This week in {e(NAME)}</h2><p class="h-pc-lede">{n_week} events from public calendars.</p></div><a href="/events">All events →</a></div>
    <div class="h-pc-week{'' if feat else ' solo'}">{feat}{lst}</div>
  </section>'''


def _calm_front(area, val, b, restaurant_count):
    """Layer 1 + Layer 2 Calm Front Door on `/` (shown when html[data-view='simple'])."""
    from civic_icons import civic_svg
    from page_datasets import beach_conditions, emergency_notices
    from place import NAME, STATE
    fc = sorted((r for r in beach_conditions() if r['kind'] == 'forecast'), key=lambda r: r['sort_order'])
    now = fc[0] if fc else {}
    flag = now.get('flag_color') or 'Green'
    water = (now.get('water_temperature') or '66 degrees').replace(' degrees', '°F')
    risk = now.get('rip_current_risk') or 'Low'
    act = [n for n in emergency_notices() if n.get('status') == 'active' and not n.get('same_as')]
    alert_text = f'{len(act)} active notice{"s" if len(act) != 1 else ""}' if act else 'zero active alerts'
    today_href = '/emergency' if act else '/beaches'
    est = _money(area['t'] * val / 1000)

    return f'''<div class="h-calm-front">
  <section class="h-cl-hero" aria-labelledby="hCalmTitle">
    <p class="h-cl-eyebrow">{html.escape(NAME.upper())}, {html.escape(STATE.upper())} · PUBLIC RECORDS IN PLAIN ENGLISH</p>
    <h1 id="hCalmTitle">Plain answers about your street, <em class="hl">your taxes, and your town.</em></h1>
    <p class="h-cl-sub">Start with your address or ask a question. We keep all 160 raw datasets out of your way until you want them.</p>
    <form class="h-cl-search" id="hCalmForm" action="/my-address/" method="get" role="search">
      <label class="sr" for="hqCalm">Enter your address or ask a question</label>
      <span class="h-cl-sico">{civic_svg('search', 18)}</span>
      <input id="hqCalm" name="q" type="search" placeholder='Enter your {html.escape(NAME)} address, or ask "Why did my tax bill change?"' autocomplete="street-address">
      <button type="submit">Look up →</button>
    </form>
    <div class="h-cl-qpills">
      <a class="h-cl-qpill" href="/beaches">{civic_svg('beach', 16)}<span>Beach flag today</span></a>
      <a class="h-cl-qpill" href="/utilities">{civic_svg('home', 16)}<span>Trash pickup day</span></a>
      <a class="h-cl-qpill" href="/restaurants">{civic_svg('dining', 16)}<span>Restaurant check</span></a>
      <a class="h-cl-qpill" href="/meetings">{civic_svg('events', 16)}<span>Meetings this week</span></a>
    </div>
  </section>

  <section class="h-cl-grid" aria-label="Everyday guides">
    <a class="h-cl-card is-lead" href="{today_href}">
      <div class="h-cl-chd">
        <span class="h-cl-ckick is-teal">1 · RIGHT NOW</span>
        <span class="h-cl-cbadge">{civic_svg('beach', 20)}</span>
      </div>
      <h2>Today in {html.escape(NAME)}</h2>
      <p>{html.escape(flag)} beach flag ({html.escape(water)} water, {html.escape(risk.lower())} rip risk), {html.escape(alert_text)}, and upcoming local meetings.</p>
    </a>

    <a class="h-cl-card" href="/public-money/tax-dollars">
      <div class="h-cl-chd">
        <span class="h-cl-ckick is-accent">2 · TAXES &amp; BILLS</span>
        <span class="h-cl-cbadge">{civic_svg('tax', 20)}</span>
      </div>
      <h2>Your Property Tax ({est} / yr)</h2>
      <p>Interactive home-value slider for a {_money(val)} home in {html.escape(area['n'])}, cents-per-dollar breakdown &amp; rate history.</p>
    </a>

    <a class="h-cl-card" href="/restaurants">
      <div class="h-cl-chd">
        <span class="h-cl-ckick is-amber">3 · OUT &amp; ABOUT</span>
        <span class="h-cl-cbadge">{civic_svg('dining', 20)}</span>
      </div>
      <h2>Restaurants, Beaches &amp; Parks</h2>
      <p>Check {restaurant_count:,} state kitchen inspections before going out, plus beach access points, water quality and weekend events.</p>
    </a>

    <a class="h-cl-card" href="/governments">
      <div class="h-cl-chd">
        <span class="h-cl-ckick is-blue">4 · YOUR TOWN</span>
        <span class="h-cl-cbadge">{civic_svg('town', 20)}</span>
      </div>
      <h2>Schools, Utilities &amp; Officials</h2>
      <p>Zoned public schools, utility &amp; trash providers, who sits on your commission, and how to watch the next meeting.</p>
    </a>
  </section>

  <section class="h-cl-vault" aria-label="Public Records Research Library">
    <div class="h-cl-vleft">
      <span class="h-cl-vico">{civic_svg('library', 24, cls='on-ink')}</span>
      <div>
        <p class="h-cl-vkick">LAYER 3 · JOURNALISTS, RESEARCHERS &amp; POWER USERS</p>
        <h2>Need raw public records? Open the Research Library.</h2>
        <p class="h-cl-vsub">All datasets, audit findings, CRA tax increment, Money Map, donor overlaps and bulk CSV downloads.</p>
      </div>
    </div>
    <div class="h-cl-vacts">
      <a class="h-cl-vcta" href="/open-data">Browse datasets →</a>
      <button type="button" class="h-cl-vswitch" data-set-view="full">Full Atlas view</button>
    </div>
  </section>
</div>'''


def home_page():
    s = stats()
    from place import NAME, STATE, SCOPE_PATH, governments, city_scope_path
    from ui import ico
    b = bill_data()
    bd = budget_data()
    govs = governments()
    cities = [g for g in govs if g.get('kind') == 'city']
    gov_slugs = {g['short']: g['slug'] for g in cities}
    area = next(a for a in b['areas'] if a['id'] == b['area'])
    val = b['value']
    try:
        restaurant_count = len(_j('restaurants.json').get('restaurants') or []) or 1445
    except Exception:
        restaurant_count = 1445
    calm_html = _calm_front(area, val, b, restaurant_count)
    today, amap = _today()
    map_svg = _county_map_svg(area['id'], gov_slugs)
    data = json.dumps({
        'area': b['area'],
        'value': val,
        'scope': SCOPE_PATH,
        'areas': [
            {'id': a['id'], 'n': a['n'], 'p': AREA_IN.get(a['id'], a['n']), 't': a['t'], 'slug': gov_slugs.get(a['id'], '')}
            for a in b['areas']
        ]
    }, separators=(',', ':'))

    city_chips = ''.join(
        f'<a class="h-at-chip" href="/governments/{g["slug"]}">{html.escape(g["short"])}</a>'
        for g in cities
    )
    tax_pills = ''.join(
        f'<button type="button" class="h-at-pill{" is-on" if a["id"] == area["id"] else ""}" data-tax-area="{html.escape(a["id"], quote=True)}">{html.escape(a["n"])}</button>'
        for a in b['areas'] if a['id'] != 'unincorporated - beach area'
    )
    # Initial district benchmark bars (updated dynamically by home.js when area or slider changes)
    max_m = max(a['t'] for a in b['areas']) or 1
    bench_ids = [area['id'], 'unincorporated', 'Panama City', 'Panama City Beach']
    seen_b = []
    for bid in bench_ids:
        a_obj = next((x for x in b['areas'] if x['id'] == bid), None)
        if a_obj and a_obj['id'] not in [x['id'] for x in seen_b]:
            seen_b.append(a_obj)
    bars_html = ''.join(
        f'<div class="h-at-brow{" is-sel" if x["id"] == area["id"] else ""}" data-bar-area="{html.escape(x["id"], quote=True)}">'
        f'<span class="h-at-blbl">{html.escape(x["n"])}</span>'
        f'<span class="h-at-btrack"><span class="h-at-bfill" style="width:{round(x["t"] / max_m * 100, 1)}%"></span></span>'
        f'<span class="h-at-bval">{_money(x["t"] * val / 1000)}</span></div>'
        for x in seen_b
    )
    sel_slug = gov_slugs.get(area['id'], '')
    sel_href = f'/governments/{sel_slug}' if sel_slug else '/governments'
    sel_route = city_scope_path(sel_slug) if sel_slug else SCOPE_PATH

    return f'''<div class="page home h-home h-atlas">
{calm_html}
<div class="h-full-atlas">
  {_election_banner()}
  <section class="h-at-hero" aria-labelledby="h1">
    <div class="h-at-hleft">
      <p class="h-at-kick">{html.escape(NAME)}, {html.escape(STATE)} · {len(govs)} Local Governments</p>
      <h1 id="h1">Everything about {html.escape(NAME)}, <em class="hl">in plain view.</em></h1>
      <p class="h-at-sub">Look up any address to see your property tax bill, trash day, zoned schools, evacuation zone and who votes on public spending. Every figure links to its source.</p>
      <form class="h-addr" action="/my-address/" method="get" role="search">
        <label class="sr" for="hq">Your address</label>
        <input id="hq" name="q" type="search" placeholder="Enter your {html.escape(NAME)} address" autocomplete="street-address">
        <button type="submit">Look up</button>
      </form>
      <p class="h-addr-note" id="hAddrNote">One page for your address: tax bill, trash day, schools, evacuation zone and who represents you.</p>
      <div class="h-mine" id="hMine" hidden>
        <a class="h-mine-main" id="hMineLink" href="/my-address/">{ico('home', 'blue')}<span class="h-mine-t"><span class="h-mine-k">Your home</span><b id="hMineAddr"></b><span id="hMineSub"></span></span><span class="h-mine-go">Open<span class="ico i-arrow" aria-hidden="true"></span></span></a>
        <p class="h-mine-more"><a href="/account">My home: what's happening nearby</a><button type="button" id="hMineOther">Look up another address</button></p>
      </div>
      <div class="h-at-cities" aria-label="Cities in {html.escape(NAME)}">
        <span class="h-at-clabel">Cities:</span>{city_chips}
      </div>
    </div>

    <div class="h-at-map">
      <div class="h-at-mhd">
        <div>
          <span class="h-at-mkick">Interactive County Map</span>
          <strong class="h-at-mtitle" id="hMapCity">{html.escape(area['n'])}</strong>
        </div>
        <div class="h-at-mrate">
          <b id="hMapMill">{area['t']:.2f} mills</b>
          <span id="hMapTax">{_money(area['t'] * val / 1000)} / yr</span>
        </div>
      </div>
      <div class="h-at-mwrap">{map_svg}</div>
      <div class="h-at-mft">
        <span class="h-at-mhint">Click any city on the map</span>
        <a id="hMapGo" href="{sel_href}">Open <span class="h-at-route">{html.escape(sel_route)}</span><span class="h-at-rname">{html.escape(area['n']) if sel_slug else 'all governments'}</span> →</a>
      </div>
    </div>
  </section>

  <section class="h-at-today" aria-labelledby="htd">
    <h2 class="sr" id="htd">Today in {html.escape(NAME)}</h2>
    <div class="h-today">{today}</div>
    {amap}
  </section>

  <section class="h-at-money" aria-labelledby="hmoneyband">
    <div class="h-at-mleft">
      <p class="h-at-kick is-accent">Your money · Tax year {b['year']}</p>
      <h2 id="hmoneyband">A <span class="h-at-num" id="hTeaseVal">{_money(val)}</span> home in <span class="h-at-area" id="hTeaseArea">{html.escape(AREA_IN.get(area['id'], area['n']))}</span> pays <span class="h-at-amt" id="hTeaseAmt">{_money(area['t'] * val / 1000)}</span> a year.</h2>
      <p class="h-at-mlede">Before homestead or veteran exemptions. Pick an area or adjust home value to compare districts across {html.escape(NAME)}.</p>
      <div class="h-at-pills" role="group" aria-label="Choose a taxing area">{tax_pills}</div>
      <div class="h-at-calc">
        <div class="h-at-slider-row">
          <label for="hValRange">Assessed home value</label>
          <input id="hValRange" type="range" min="100000" max="750000" step="25000" value="{val}" aria-label="Assessed home value">
          <span class="h-at-rval" id="hValReadout">{_money(val)}</span>
        </div>
        <div class="h-at-bars" id="hTaxBars">{bars_html}</div>
      </div>
      <a class="h-at-cta" href="/public-money/tax-dollars">Open full tax bill breakdown →</a>
    </div>

    <div class="h-at-ledger">
      <a class="h-at-lrow" href="/compare#services">
        <span><small>Adopted FY2027 budgets</small><span>{bd['n27']} of {bd['n_all']} {html.escape(NAME)} governments reported</span></span>
        <b>{M(bd['total27'])}</b>
      </a>
      <a class="h-at-lrow" href="/compare#m-debt">
        <span><small>Total public debt</small><span>Owed by the county, cities, schools and authorities, latest audits</span></span>
        <b>{M(s['debt'])}</b>
      </a>
      <a class="h-at-lrow is-alert" href="/compare#m-findings">
        <span><small>Latest audit findings</small><span>{s['repeats']} of {s['findings']} are repeat findings from prior audits</span></span>
        <b>{s['findings']}</b>
      </a>
      <a class="h-at-lfoot" href="/compare">
        <span>Compare budgets, taxes, debt and audits per resident</span>
        <b>Compare all {bd['n_all']} →</b>
      </a>
    </div>
  </section>

  <section class="h-at-dirweek" aria-labelledby="hdoors">
    <div class="h-at-index">
      <div class="h-at-sechd">
        <h2 id="hdoors">Index to public records</h2>
        <span>Every figure linked to its source</span>
      </div>
      <div class="h-at-cols">{_doors()}</div>
    </div>
    <div class="h-at-weekwrap">
      {_week()}
    </div>
  </section>
</div>
</div>
<script type="application/json" id="homeData">{data}</script>
<script src="/assets/home.js" defer></script>'''
