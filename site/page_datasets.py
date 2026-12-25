"""Datasets for pages whose data used to live only inside the page (or only in the app's /data/app files).

Every page's data is published as an open-data dataset so it reaches the database (db/scripts/load.py) and the API
(/api/v1/datasets/<id>). Rows are flat, one record per row, with plain column names. Same privacy rules as the site:
individual campaign donors are named only when they run a registered business (owner-gifts); everyone else appears
only in summed totals. Grant programs' unnamed recipients stay grouped.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'data', 'entities'))
import cutoff  # noqa: E402  the site's first year (2016)
sys.path.insert(0, os.path.join(HERE, '..', 'data'))
import dupes  # noqa: E402  posts listed twice (data/dupes.py)


# --- Connections (/connections) ----------------------------------------------------------------------------------------

def _network():
    from connections import network_data
    return network_data()


KIND = {'biz': 'business', 'gov': 'government', 'prop': 'property owner', 'unnamed': 'payee not named', 'grants': 'grant recipients (grouped)'}
PAYER_KIND = {'gov': 'government', 'cra': 'redevelopment agency', 'tourism': 'tourism agency'}


def cra_payee_ids():
    """payee_entity_id for each cra-payments row (same order as data/merged.json payments), or None.
    The ids are the Connections payee ids (connections-payees.entity_id)."""
    import json
    from connections import _entity, CRA_CODE, DATA
    M = json.load(open(os.path.join(DATA, 'merged.json')))
    V = {v['id']: v for v in json.load(open(os.path.join(DATA, 'entities', 'vendors.json')))['vendors']}
    out = []
    for p in M['payments']:
        code = CRA_CODE.get(p['cra'])
        out.append(_entity(p, code, V)[0] if code else None)
    return out


def _payer_gov(D, pk):
    return pk[2:] if pk.startswith('g:') else D['payers'][pk]['g']


def connections_payees():
    D = _network()
    gave = {d['e'] for d in D['don'] if d['e']}
    agg = {}
    for r in D['recs']:
        a = agg.setdefault(r['e'], {'payers': [], 'types': [], 'records': 0, 'total': 0.0})
        if r['p'] not in a['payers']:
            a['payers'].append(r['p'])
        if r['t'] not in a['types']:
            a['types'].append(r['t'])
        a['records'] += 1
        a['total'] += 0 if r.get('x') else (r['a'] or 0)  # x: already counted inside a project total
    rows = []
    for key, e in D['ents'].items():
        a = agg.get(key, {'payers': [], 'types': [], 'records': 0, 'total': 0.0})
        rows.append({'entity_id': key, 'name': e['n'], 'kind': KIND.get(e['k'], e['k']), 'subconsultant_only': bool(e.get('sub')),
                     'paid_by': [D['payers'][p]['n'] for p in a['payers']], 'record_types': [D['types'][t] for t in a['types']],
                     'records': a['records'], 'dollars_in_records': round(a['total'], 2), 'gave_to_campaigns': key in gave,
                     'vendor_page': f"/public-money/vendors/{e['vp']}" if e.get('vp') else None, 'nonprofit_id': e.get('np')})
    rows.sort(key=lambda r: (-r['dollars_in_records'], r['name']))
    return rows


def connections_payments():
    D = _network()
    return [{'record_id': r['id'], 'payer_id': r['p'], 'payer': D['payers'][r['p']]['n'], 'payer_kind': PAYER_KIND[D['payers'][r['p']]['k']],
             'payer_gov_id': _payer_gov(D, r['p']), 'entity_id': r['e'], 'payee': D['ents'][r['e']]['n'], 'record_type': D['types'][r['t']],
             'amount': r['a'], 'date': r['when'] or None, 'what': r['w'] or None, 'cra_status': r.get('s'),
             'inside_project_total': bool(r.get('x')), 'source_url': D['urls'][r['u']] if r.get('u') is not None else None} for r in D['recs']]


def connections_links():
    D = _network()
    return [{'entity_a': x['a'], 'name_a': D['ents'][x['a']]['n'], 'entity_b': x['b'], 'name_b': D['ents'][x['b']]['n'],
             'connection': x['t'], 'source_url': x['u']} for x in D['rel']]


def connections_gifts():
    D = _network()
    out = []
    for d in D['don']:
        o = D['off'][d['o']]
        out.append({'donor': d['dn'], 'donor_type': d['ty'], 'official': o['n'], 'office': o['off'], 'official_gov_id': o['gid'] or None,
                    'candidate_2026': bool(o['cand'] and not o.get('yr')), 'past_campaign_year': o.get('yr'), 'sits_on': [D['payers'][p]['n'] for p in o['gp']] or None,
                    'amount': d['a'], 'gifts': d['n'], 'dates': d['date'] or None, 'payee_entity_id': d['e'], 'match_confidence': d['cf'],
                    'report_url': D['urls'][d['u']] if d.get('u') is not None else None, 'as_of': D.get('as_of')})
    return out


# --- Money map (/connections#donors) ----------------------------------------------------------------------------------

def _mm():
    from money_map import map_data
    return map_data()


def money_map_gifts():
    M = _mm()
    O, Dn = {o['id']: o for o in M['officials']}, {d['id']: d for d in M['donors']}
    return [{'donor': Dn[g['d']]['n'], 'donor_type': Dn[g['d']]['t'], 'official': O[g['o']]['n'], 'office': O[g['o']]['off'], 'gov': O[g['o']]['g'],
             'amount': g['a'], 'dates': g['dates'] or None, 'donor_holds_contracts_here': g['same'],
             'official_total_raised': O[g['o']]['raised'], 'official_from_individuals': O[g['o']]['ind'],
             'official_individual_gifts': O[g['o']]['indn'], 'report_url': O[g['o']]['url']} for g in M['gifts']]


def money_map_contracts():
    M = _mm()
    Dn = {d['id']: d for d in M['donors']}
    return [{'donor': Dn[c['d']]['n'], 'donor_type': Dn[c['d']]['t'], 'gov': c['g'], 'government': M['govs'].get(c['g']),
             'awarded_total': c['a'], 'paid_total': c['p'], 'awards': c['n'], 'other_records': c['co'], 'records': c['items'],
             'source_urls': c['urls'], 'likely_match_only': c['likely'], 'vendor': c['ent']} for c in M['contracts']]


def money_map_votes():
    M = _mm()
    O, Dn = {o['id']: o for o in M['officials']}, {d['id']: d for d in M['donors']}
    return [{'donor': Dn[v['d']]['n'], 'official': O[v['o']]['n'], 'office': O[v['o']]['off'], 'gov': O[v['o']]['g'], 'gift_amount': v['gift'],
             'gift_dates': v['gift_dates'] or None, 'vote_date': v['date'], 'item': v['h'], 'amount': v['amount'], 'vote': v['vote'],
             'outcome': v['outcome'], 'tally': v['tally'], 'consent_agenda': v['consent'], 'gift_before_or_after_vote': v['timing'],
             'source_url': v.get('url')} for v in M['votes']]


# --- App-only reference data -----------------------------------------------------------------------------------------

def site_updates():
    from app_data import updates
    return [{'date': u['date'], 'title': u['title'], 'text': u['text'], 'pages': u['pages'] or None} for u in updates()]


def glossary_terms():
    from app_data import glossary
    g = glossary()
    names = {x['id']: x['name'] for x in g['groups']}
    return [{'term_id': t['id'], 'group_id': t['group'], 'group_name': names.get(t['group']), 'term': t['term'], 'simple': t.get('simple'),
             'more': t.get('more'), 'example': t.get('example')} for t in g['terms']]


def people_directory():
    from app_data import people
    from people_pages import TITLE_RANKS
    return [{'person_id': p['id'], 'name': p['name'], 'district': p['district'], 'gov_ids': p['gov_ids'] or None, 'roles': p['roles'] or None,
             'primary_gov_id': p['gov'], 'title_rank': p['rank'], 'title_group': TITLE_RANKS[p['rank']], 'status': p['status'], 'sort_order': p['order']}
            for p in people()['people']]


def vendors_directory():
    from app_data import vendors
    return [{'vendor_id': v['id'], 'name': v['name'], 'aliases': v['aliases'] or None, 'gov_ids': v['gov_ids'] or None,
             'records': v['records'] or None, 'vendor_type': v['type'], 'page': v['page']} for v in vendors()['vendors']]


def donor_contracts():
    from app_data import donor_contracts as dc
    return [{k: (v if v not in ([], '') else None) for k, v in m.items()} for m in dc()['matches']]


# --- CRA tax increment (/public-money/cra-tax-increment) -----------------------------------------------------------------

def _cra_increment():
    """Yearly tax increment for each CRA (reported, gap-filled, adopted budget, projected) and the county/city split.
    Facts in data/cra/tax_increment.json; yearly figures from each CRA's budget_by_year; millage from data/tax/millage.json.
    Split: both the county and the city pay 95% of their own levy on the same growth in value, so the county's share is
    county millage / (county + city millage) for the tax year that funds the fiscal year (TY = FY - 1)."""
    import json
    data = os.path.join(HERE, '..', 'data')
    F = json.load(open(os.path.join(data, 'cra', 'tax_increment.json')))
    mill = json.load(open(os.path.join(data, 'tax', 'millage.json')))
    M = {a['id']: {y['tax_year']: y['millage'] for y in a['years'] if y['millage'] is not None} for a in mill['authorities']}

    def rate(aid, ty):
        if not aid:
            return 0.0
        r = M[aid]
        return r.get(ty, r[min(r)] if ty < min(r) else r[max(r)])  # before 2020: the 2020 rate (assumption)

    def share(c, fy):
        cm, km = rate('bay_county_general', fy - 1), rate(c.get('city_millage'), fy - 1)
        return cm / (cm + km) if cm + km else 1.0

    last = F['last_reported_fy']
    files = {}
    agencies, years = [], []
    for c in F['cras']:
        d = files.setdefault(c['file'], json.load(open(os.path.join(data, c['file']))))
        if isinstance(d, list):
            d = next(x for x in d if x['cra'] == c['cra'])
        rep = {int(r['fy'][2:]): r for r in d['budget_by_year'] if r['tif_revenue'] is not None and r['district'] == c['district'] and cutoff.keep(r['fy'])}
        known = sorted(k for k in rep if k <= last)
        hist = []
        for fy in range(known[0], last + 1):
            if fy in rep:
                v, kind, src = rep[fy]['tif_revenue'], 'reported', rep[fy]['source_url']
            else:
                a, b = max(k for k in known if k < fy), min(k for k in known if k > fy)
                va, vb = rep[a]['tif_revenue'], rep[b]['tif_revenue']
                v = va * (vb / va) ** ((fy - a) / (b - a)) if va > 0 and vb > 0 else va + (vb - va) * (fy - a) / (b - a)
                kind, src = 'filled gap', None
            hist.append((fy, v, kind, src))
        anchors = {fy: (r['tif_revenue'], r['source_url']) for fy, r in rep.items() if fy > last}
        anchors.update({a['fy']: (a['increment'], a['source_url']) for a in c.get('anchors', [])})
        base = dict(cra_id=c['id'], cra=c['name'], gov_id=c['gov_id'])

        def row(fy, v, kind, scen, src):
            sh = share(c, fy)
            return dict(base, fiscal_year=fy, fy=f'FY{fy}', basis=kind, scenario=scen, increment=round(v),
                        county_share=round(sh, 4), county_amount=round(v * sh), city_amount=round(v * (1 - sh)), source_url=src)
        for fy, v, kind, src in hist:
            years.append(row(fy, v, kind, 'history', src))
        for scen, g in F['scenarios'].items():
            v = hist[-1][1]
            for fy in range(last + 1, c['sunset_fy'] + 1):
                if fy in anchors:
                    v, kind, src = anchors[fy][0], 'adopted budget', anchors[fy][1]
                else:
                    v, kind, src = v * (1 + g), f'projected {round(g * 100)}% a year', None
                years.append(row(fy, min(v, c.get('cap') or v), kind, scen, src))
        h = [r for r in years if r['cra_id'] == c['id'] and r['scenario'] == 'history']
        fut = lambda s: sum(r['increment'] for r in years if r['cra_id'] == c['id'] and r['scenario'] == s)
        agencies.append(dict(base, city={'pcb': 'Panama City Beach', 'pc': 'Panama City', 'lh': 'Lynn Haven', 'cw': 'Callaway', 'sp': 'Springfield', 'parker': 'Parker'}[c['gov_id']],
                             created=c['created'], base_year=c['base'], first_fy_on_record=h[0]['fiscal_year'], years_filled=sum(1 for r in h if r['basis'] == 'filled gap'),
                             increment_fy2025=h[-1]['increment'], county_share_fy2025=h[-1]['county_share'], county_fy2025=h[-1]['county_amount'], city_fy2025=h[-1]['city_amount'],
                             paid_on_record=sum(r['increment'] for r in h), county_paid_on_record=sum(r['county_amount'] for r in h),
                             sunset_fy=c['sunset_fy'], sunset_assumed=c['sunset_assumed'], sunset_basis=c['sunset_basis'], yearly_cap=c.get('cap'),
                             to_come_low=fut('low'), to_come_mid=fut('mid'), to_come_high=fut('high'),
                             source_url=next((r['source_url'] for r in reversed(h) if r['source_url']), None)))
    hist = [r for r in years if r['scenario'] == 'history']
    model = {'county_except_fbr': lambda fy: sum(r['county_amount'] for r in hist if r['fiscal_year'] == fy and r['cra_id'] != 'pcb-fbr'),
             'county_budget_fy2026': lambda fy: sum(r['county_amount'] for r in years if r['fiscal_year'] == fy and r['scenario'] == 'mid')}
    checks = []
    for k in F['checks']:
        m = model[k['model']](k['fiscal_year'])
        checks.append({'figure': k['check'], 'fiscal_year': k['fiscal_year'], 'official_figure': k['official'], 'estimate': m,
                       'difference_pct': round((m - k['official']) / k['official'] * 100, 1), 'source_url': k['source_url']})
    return agencies, years, checks, F


def cra_agencies():
    return _cra_increment()[0]


def cra_tax_increment():
    return _cra_increment()[1]


def cra_increment_checks():
    return _cra_increment()[2]


# --- Chambers of commerce (/chambers) -------------------------------------------------------------------------------------

def _chamber_files():
    """data/chambers/<county>/chambers.json (hand-copied from each chamber's site) and events.json (fetch_events.py)."""
    import json
    from place import PLACE_ID
    d = os.path.join(HERE, '..', 'data', 'chambers', PLACE_ID.split('-', 1)[-1])
    if not os.path.exists(os.path.join(d, 'chambers.json')):
        return None, {'events': []}
    ev = os.path.join(d, 'events.json')
    return json.load(open(os.path.join(d, 'chambers.json'))), (json.load(open(ev)) if os.path.exists(ev) else {'events': []})


def _member_key(name):
    """The board-member id the nonprofits build gives this name ('b_' + sha1(county|LAST FIRST|middle), nicknames
    folded; data/nonprofits/build_nonprofits.py group_key), so a chamber board member and the same person on another
    nonprofit's IRS filing share one profile."""
    import hashlib, re, ids
    s = re.sub(r'\b(dr|mr|mrs|ms|jr|sr|ii|iii|iv)\b\.?', ' ', re.sub(r'\([^)]*\)', ' ', name), flags=re.I)
    toks = [t for t in re.sub(r'[^A-Za-z ]', '', s.replace('-', ' ')).split() if len(t) > 1]
    first, last = toks[0].lower(), toks[-1].upper()
    county = os.environ.get('PLACE', 'fl-bay').split('-', 1)[-1]
    return 'b_' + hashlib.sha1(f"{county}|{last} {ids.NICK.get(first, first).upper()}|".encode()).hexdigest()[:12]


def _np_by_doc(_c={}):
    """Sunbiz document number (lowercase) -> nonprofit entity id, for filings that are a nonprofit with a profile."""
    if 'm' not in _c:
        _c['m'] = {n['sunbiz_doc_number'].lower(): 'nonprofit:' + n['nonprofit_id'] for n in nonprofits() if n.get('sunbiz_doc_number')}
    return _c['m']


def _sunbiz_names(_c={}):
    """Active Bay County Sunbiz filings by normalized name (only names that match one filing)."""
    if 'm' not in _c:
        _c['m'] = _sunbiz_names_load()
    return _c['m']


def _sunbiz_names_load():
    import csv, gzip, re
    from collections import defaultdict
    p = os.path.join(HERE, '..', 'data', 'sunbiz', 'bay', 'entities.csv.gz')
    by = defaultdict(set)
    if os.path.exists(p):
        for r in csv.DictReader(gzip.open(p, 'rt', encoding='utf-8', errors='replace')):
            if r.get('status') == 'A':
                by[_org_norm(r['name'])].add((r['doc_number'], r['name']))
    return {k: next(iter(v)) for k, v in by.items() if len(v) == 1 and k}


def _org_norm(s):
    import re
    s = re.sub(r"[.,'’&°]", ' ', (s or '').lower())
    return ' '.join(w for w in s.split() if w not in ('inc', 'llc', 'co', 'corp', 'corporation', 'company', 'the', 'pa', 'pllc', 'of', 'incorporated'))


def _chamber_rows():
    import ids
    from entity_graph import page_url
    C, E = _chamber_files()
    if not C:
        return [], [], []
    from opendata import datasets
    fn = {d[0]: d[3] for d in datasets()}
    nps = {n['nonprofit_id']: n for n in fn['nonprofits']()}
    np_by_name = {_org_norm(n['name']): n['nonprofit_id'] for n in nps.values()}
    members = {r['person_id'] for r in fn['nonprofit-board-members']()}
    pay = fn['nonprofit-payments']()
    sb = _sunbiz_names()
    place = C['place_id']

    def org_entity(name, explicit=None):
        """How an organization name links: hand-set id, a government, a company paid by one, a local nonprofit, or one
        active Sunbiz filing with exactly this name (two or more words, so 'Firefly' doesn't match a stranger)."""
        if explicit:
            return explicit, 'set by hand'
        if not name or name == 'Consultant':
            return None, None
        g = ids.gov_id(name)
        if g:
            return 'gov:' + g, 'government'
        v = ids.vendor_id(name)
        if v:
            return 'vendor:' + v, 'company paid by a local government'
        k = _org_norm(name)
        if k in np_by_name:
            return 'nonprofit:' + np_by_name[k], 'nonprofit'
        if len(k.split()) >= 2 and k in sb:
            return 'business:' + sb[k][0].lower(), 'Sunbiz filing with the same name'
        return None, None

    import json as _json
    pf = os.path.join(HERE, '..', 'data', 'chambers', place.split('-', 1)[-1], 'photos.json')
    photos = {(p['chamber_id'], p['name']): p for p in (_json.load(open(pf))['photos'] if os.path.exists(pf) else [])}
    chambers, leaders = [], []
    for c in C['chambers']:
        n = nps.get(c['nonprofit_id']) or {}
        f = nps.get(c.get('foundation_id') or '') or {}
        cp = [p for p in pay if p['nonprofit_id'] == c['nonprofit_id']]
        rows = C['leaders'].get(c['chamber_id'], [])
        chambers.append({
            'place_id': place, 'chamber_id': c['chamber_id'], 'name': c['name'], 'short_name': c['short_name'],
            'legal_name': ids.biz_case(n.get('name') or c['name']), 'entity_id': 'nonprofit:' + c['nonprofit_id'], 'page_url': page_url('nonprofit:' + c['nonprofit_id']),
            'ein': n.get('ein'), 'sunbiz_doc_number': n.get('sunbiz_doc_number'), 'tax_status': n.get('subsection'), 'founded': c.get('founded'),
            'serves': c['serves'], 'tagline': c.get('tagline'), 'about': c['about'], 'mission': (n.get('mission') or '').capitalize() or None,
            'board_meets': c.get('board_meets'), 'board_seats': sum(1 for r in rows if r['group'] not in ('Staff', 'Past chairs')),
            'staff_listed': sum(1 for r in rows if r['group'] == 'Staff'),
            'latest_return_year': n.get('latest_return_year'), 'latest_return_form': n.get('latest_return_form'),
            'revenue': n.get('total_revenue'), 'expenses': n.get('total_expenses'), 'assets': n.get('total_assets'), 'employees': n.get('employees'),
            'public_money_total': round(sum(p['amount'] or 0 for p in cp), 2) or None,
            'public_money_from': '; '.join(dict.fromkeys(p['payer'] for p in cp)) or None,
            'foundation_name': ids.biz_case(f['name']) if f else None, 'foundation_entity_id': 'nonprofit:' + f['nonprofit_id'] if f else None,
            'foundation_revenue': f.get('total_revenue') if f else None,
            'website': c['website'], 'events_url': c['events_url'], 'directory_url': c['directory_url'], 'join_url': c['join_url'],
            'board_url': c['board_url'], 'staff_url': c['staff_url'], 'as_of': C['as_of'], 'source_url': c['about_url']})
        for i, r in enumerate(rows):
            if r.get('person_id'):
                pid, pmatch = 'person:' + r['person_id'], 'official, named with their government post on the chamber site'
            else:
                k = _member_key(r['name'])
                pid, pmatch = 'member:' + k, ('same name on a local nonprofit filing' if k in members else None)
            oid, omatch = org_entity(r.get('organization'), r.get('organization_id'))
            leaders.append({
                'place_id': place, 'chamber_id': c['chamber_id'], 'chamber': c['short_name'], 'chamber_entity_id': 'nonprofit:' + c['nonprofit_id'],
                'role_group': r['group'], 'sort_order': i + 1,
                'person_name': r['name'], 'title': r['title'], 'organization': r.get('organization'), 'term_ends': r.get('term_ends'), 'year': r.get('year'),
                'current': r['group'] != 'Past chairs', 'person_entity_id': pid, 'person_url': page_url(pid), 'person_match': pmatch,
                'organization_entity_id': oid, 'organization_url': page_url(oid) if oid else None, 'organization_match': omatch,
                'photo': (photos.get((c['chamber_id'], r['name'])) or {}).get('photo'),
                'as_of': C['as_of'], 'source_url': c['staff_url'] if r['group'] == 'Staff' else c['board_url']})
    programs = []
    for c in C['chambers']:
        for i, p in enumerate(C.get('programs', {}).get(c['chamber_id'], [])):
            programs.append({'place_id': place, 'chamber_id': c['chamber_id'], 'chamber': c['short_name'], 'kind': 'program', 'sort_order': i + 1,
                             'title': p['name'], 'schedule': p['schedule'], 'about': p['about'], 'starts': None, 'ends': None, 'all_day': None,
                             'venue': None, 'city': None, 'category': 'Signature program', 'chamber_event': True, 'cost': None,
                             'event_id': f"{c['chamber_id']}:program:{i + 1}", 'url': p['url'], 'source_url': p['url']})
    short = {c['chamber_id']: c['short_name'] for c in C['chambers']}
    events = [{'place_id': place, 'chamber_id': e['chamber_id'], 'chamber': short.get(e['chamber_id']), 'kind': 'event', 'sort_order': None,
               'title': e['title'], 'schedule': None, 'about': None, **{k: e.get(k) for k in ('starts', 'ends', 'all_day', 'venue', 'city', 'category', 'chamber_event', 'cost', 'event_id', 'url', 'source_url')}}
              for e in E['events']]
    return chambers, leaders, programs + events


def chambers():
    return _chamber_rows()[0]


def chamber_leaders():
    return _chamber_rows()[1]


def chamber_events():
    return _chamber_rows()[2]


def community_events():
    """Upcoming events from public calendars around the county (data/events/<county>/events.json, from
    data/events/fetch_events.py): city and county calendars, the library system, visitor bureaus and the PCB Chamber."""
    import json
    from place import PLACE_ID
    p = os.path.join(HERE, '..', 'data', 'events', PLACE_ID.split('-', 1)[-1], 'events.json')
    if not os.path.exists(p):
        return []
    cols = ['event_id', 'source_id', 'source', 'gov', 'town', 'title', 'starts', 'ends', 'all_day', 'venue', 'category',
            'recurring', 'cost', 'url', 'source_url']
    E = json.load(open(p))
    rows = [{'place_id': PLACE_ID, **{k: e.get(k) for k in cols}} for e in E['events']]
    # One event on two calendars (or twice on one): same day, same town, start within 2 hours, titles alike. The row kept
    # is from the calendar listed first in events.json sources (the government's own before visitor bureaus and chambers);
    # the others get same_as and pages leave them out (data/dupes.py).
    order = {s['id']: i for i, s in enumerate(E.get('sources') or [])}
    items = [{'id': r['event_id'], 'group': (r['starts'] or '')[:10], 'when': r['starts'], 'title': r['title'], 'place': r['town'],
              'rank': order.get(r['source_id'], 99), 'source': r['source'], 'url': r['url']} for r in rows if r.get('starts')]
    return dupes.mark(rows, dupes.find(items, window_hours=2, decisions=dupes.load_decisions(), feed='events'), 'event_id', 'starts')


# --- Beaches, beach water quality, parks (/beaches, /parks) ------------------------------------------------------------

FLAG_COLORS = [  # the International Life Saving Federation flags Bay County's beach patrols fly
    ('Double red', 'Water closed to the public', 'Swimming and wading are against the law while double red flags fly (fines apply in Panama City Beach and unincorporated Bay County).'),
    ('Red', 'High hazard', 'High surf and/or strong currents. Experienced swimmers only, and only close to shore.'),
    ('Yellow', 'Medium hazard', 'Moderate surf and/or currents. Use caution.'),
    ('Green', 'Low hazard', 'Calm conditions. Rip currents can still form near piers, jetties and sandbars.'),
    ('Purple', 'Dangerous marine life', 'Jellyfish, stingrays or other marine life seen. Flies with another flag.'),
]


def _outdoor_files():
    """data/outdoors/<county>/places.json, water_quality.json and conditions.json (data/outdoors/fetch_outdoors.py)."""
    import json
    from place import PLACE
    d = os.path.join(HERE, '..', 'data', 'outdoors', PLACE['id'].split('-', 1)[-1])
    load = lambda n: json.load(open(os.path.join(d, n))) if os.path.exists(os.path.join(d, n)) else {}
    return PLACE['id'], load('places.json'), load('water_quality.json'), load('conditions.json')


def beach_access():
    place, P, _, _ = _outdoor_files()
    gov = {'Panama City Beach': 'Panama City Beach', 'Mexico Beach': 'Mexico Beach'}
    return [{'place_id': place, **r, 'run_by': gov.get(r['area'], 'Bay County')} for r in P.get('beach_access', [])]


def beach_parking():
    place, P, _, _ = _outdoor_files()
    return [{'place_id': place, **r} for r in P.get('beach_parking', [])]


def beach_water_samples():
    place, _, W, _ = _outdoor_files()
    return [{'place_id': place, **r} for r in W.get('samples', []) if r['date'] >= cutoff.FIRST_DATE]


def beach_water_sites():
    """One row per Healthy Beaches sampling site, with its latest result and how its samples have rated."""
    place, _, W, _ = _outdoor_files()
    S = beach_water_samples()
    out = []
    for s in W.get('sites', []):
        mine = sorted((r for r in S if r['site_id'] == s['site_id']), key=lambda r: r['date'])
        rated = [r for r in mine if r.get('rating') in ('Good', 'Moderate', 'Poor')]
        last = rated[-1] if rated else None
        out.append({'place_id': place, 'site_id': s['site_id'], 'name': s['name'], 'active': s['active'], 'epa_beach_id': s['epa_beach_id'],
                    'latitude': s['latitude'], 'longitude': s['longitude'],
                    'latest_date': last['date'] if last else None, 'latest_enterococcus': last['enterococcus'] if last else None,
                    'latest_rating': last['rating'] if last else None, 'latest_advisory': last['advisory'] if last else None,
                    'samples': len(rated), 'first_date': rated[0]['date'] if rated else None,
                    'good': sum(1 for r in rated if r['rating'] == 'Good'), 'moderate': sum(1 for r in rated if r['rating'] == 'Moderate'),
                    'poor': sum(1 for r in rated if r['rating'] == 'Poor'), 'advisories': sum(1 for r in rated if r['advisory']),
                    'source_url': s['source_url']})
    return out


def beach_conditions():
    """The latest surf zone forecast (kind forecast, one row per period), active beach alerts (kind alert), the flag color
    reported each day (kind flag) and what each flag means (kind legend)."""
    place, _, _, C = _outdoor_files()
    base = {'place_id': place, 'zone': C.get('zone'), 'issued': None, 'period': None, 'flag_color': None, 'meaning': None, 'rip_current_risk': None,
            'surf_height': None, 'uv_index': None, 'water_temperature': None, 'weather': None, 'high_temperature': None, 'winds': None,
            'sunrise': None, 'sunset': None, 'summary': None, 'date': None, 'ends': None, 'sort_order': None, 'source_url': None}
    rows = []
    for i, p in enumerate(C.get('periods', [])):
        rows.append({**base, **p, 'kind': 'forecast', 'issued': C.get('issued'), 'flag_color': C.get('flag') if i == 0 else None,
                     'summary': p.get('summary') or (C.get('outlook') if i == 0 else None), 'sort_order': i + 1, 'source_url': C.get('product_url')})
    for a in C.get('alerts', []):
        rows.append({**base, 'kind': 'alert', 'issued': C.get('issued'), 'period': a['event'], 'summary': a.get('headline'), 'date': a.get('starts'),
                     'ends': a.get('ends'), 'source_url': a.get('url')})
    for h in C.get('flag_history', []):
        if h['date'] >= cutoff.FIRST_DATE:
            rows.append({**base, 'kind': 'flag', 'issued': h['issued'], 'date': h['date'], 'flag_color': h['flag'], 'source_url': h['source_url']})
    for i, (color, meaning, about) in enumerate(FLAG_COLORS):
        rows.append({**base, 'kind': 'legend', 'flag_color': color, 'meaning': meaning, 'summary': about, 'sort_order': i + 1,
                     'source_url': 'https://www.pcbfl.gov/174/Beach-Flags'})
    for r in rows:
        r['kind'] = r.pop('kind')
    return rows


def parks():
    place, P, _, _ = _outdoor_files()
    return [{'place_id': place, **r} for r in P.get('parks', [])]


def boat_ramps():
    place, P, _, _ = _outdoor_files()
    return [{'place_id': place, **r} for r in P.get('boat_ramps', [])]


def trails():
    place, P, _, _ = _outdoor_files()
    return [{'place_id': place, **r} for r in P.get('trails', [])]


def recreation_departments():
    """data/outdoors/<county>/recreation.json: each government's parks and recreation pages (hand-checked)."""
    import json
    from place import PLACE, governments
    fp = os.path.join(HERE, '..', 'data', 'outdoors', PLACE['id'].split('-', 1)[-1], 'recreation.json')
    if not os.path.exists(fp):
        return []
    R = json.load(open(fp))
    short = {g['key']: g['short'] for g in governments()}
    return [{'place_id': PLACE['id'], 'gov_id': d['gov_id'], 'name': d['name'], 'run_by': d.get('run_by') or short.get(d['gov_id']),
             'parks_url': d['parks_url'], 'programs_url': d.get('programs_url'), 'programs_label': d.get('programs_label'),
             'as_of': R.get('as_of'), 'source_url': d['parks_url']} for d in R['departments']]



# --- Building and development (/development) and road projects (/roads) ----------------------------------------------

def _place_file(*parts):
    """data/<topic>/<county>/<file> for the current place, or None when this place has none yet."""
    import json
    from place import PLACE_ID
    p = os.path.join(HERE, '..', 'data', parts[0], PLACE_ID.split('-', 1)[-1], *parts[1:])
    return json.load(open(p)) if os.path.exists(p) else None


def _gov_short(gid):
    from govs import GOVS
    return next((g['short'] for g in GOVS if g['key'] == gid), None)


def development_projects():
    """Development projects on each government's public planning map (data/development/fetch.py)."""
    d = _place_file('development', 'projects.json')
    if not d:
        return []
    layer = {L['id']: L for L in d['layers']}
    return [{'place_id': d['place_id'], 'project_id': r['project_id'], 'gov_id': r['gov_id'], 'government': _gov_short(r['gov_id']),
             'name': r['name'], 'case_number': r['case_number'], 'description': r['description'], 'size': r['size'], 'location': r['location'],
             'status': r['status'], 'applied_date': r['applied_date'], 'approved_date': r['approved_date'], 'permit_date': r['permit_date'],
             'occupancy_date': r['occupancy_date'], 'plans_url': r['plans_url'], 'lat': r['lat'], 'lng': r['lng'],
             'source': layer[r['layer']]['label'], 'source_page': layer[r['layer']]['page'], 'fetched': d['fetched'], 'source_url': r['source_url']}
            for r in d['projects']]


def housing_permits():
    """New homes authorized by building permits per year and area (Census Building Permits Survey)."""
    d = _place_file('development', 'permits.json')
    if not d:
        return []
    def summary(r):
        v = r['total_value']
        money = f'${v / 1e6:,.1f} million' if v >= 1e6 else f'${v:,}'
        return f"{r['total_units']:,} new homes ({r['single_family_units']:,} single-family), {money} on the permits" + (' (Census estimate)' if r['estimated'] else '')
    return [{'place_id': d['place_id'], **r, 'summary': summary(r)} for r in d['permits']]


def road_contracts():
    """FDOT construction and maintenance contracts in the county since 2016 (data/roads/fetch_fdot.py)."""
    d = _place_file('roads', 'fdot.json')
    if not d:
        return []
    return [{'place_id': d['place_id'], 'agency': 'Florida Department of Transportation', **{k: v for k, v in r.items()}, 'fetched': d['fetched']}
            for r in d['contracts']]


def road_work_program():
    """Projects in FDOT's current adopted five-year work program in the county, one row per project and phase."""
    d = _place_file('roads', 'fdot.json')
    if not d:
        return []
    return [{'place_id': d['place_id'], 'agency': 'Florida Department of Transportation', **r, 'fetched': d['fetched']} for r in d['work_program']]


# --- Schools (/schools) -------------------------------------------------------------------------------------------------
# data/schools/<county>/: schools.json, zones.json and calendar.json (data/schools/fetch_schools.py), grades.json and
# spending.json (data/schools/fetch_fldoe.py), zone_schools.json (which school each attendance zone feeds, by hand).

SCHOOL_GOV = 'schools'  # the district's gov_id in places/<id>/place.json
# Charter schools run by a local nonprofit, by state school number (checked by hand against each school's site and
# the nonprofits dataset). University Academy and Central High aren't matched to a local filing.
CHARTER_OPERATORS = {
    '03-0701': 'np-651121807', '03-0711': 'np-651121807', '03-0731': 'np-651121807', '03-0741': 'np-651121807', '03-0751': 'np-651121807',
    '03-0771': 'np-261413851', '03-0801': 'np-261413851', '03-0781': 'np-861145087', '03-2701': 'np-800688292', '03-0764': 'np-880556695',
}


def _school_files():
    import json
    from place import PLACE_ID, PLACE
    d = os.path.join(HERE, '..', 'data', 'schools', PLACE_ID.split('-', 1)[-1])
    j = lambda n, default: json.load(open(os.path.join(d, n))) if os.path.exists(os.path.join(d, n)) else default
    return {'conf': PLACE.get('schools') or {}, 'place': PLACE_ID, 'dir': j('schools.json', None), 'zones': j('zones.json', {'zones': []}),
            'calendar': j('calendar.json', {'events': []}), 'grades': j('grades.json', {'rows': []}),
            'spending': j('spending.json', {'rows': [], 'files': []}), 'zone_schools': j('zone_schools.json', {'zones': {}}),
            'bell': j('bell_times.json', {'times': [], 'early_release': []})}


def _sy(end_year):
    """School year label from the year it ends: 2025 -> '2024-25'."""
    return f'{end_year - 1}-{str(end_year)[2:]}'


def _school_rows():
    if '_schools' in _SCH:
        return _SCH['_schools']
    F = _school_files()
    D = F['dir']
    if not D:
        _SCH['_schools'] = {k: [] for k in ('schools', 'grades', 'grade_state', 'spending', 'enrollment', 'calendar', 'zones', 'bell')}
        return _SCH['_schools']
    place = F['place']
    name = {s['school_number']: s['name'] for s in D['schools']}
    for r in F['grades'].get('rows', []):  # a school in the state's grade file but not the federal directory
        name.setdefault(r['school_number'], (r.get('school_name_raw') or r['school_number']).title())
    grade_src = F['grades'].get('source_url') or 'https://www.fldoe.org/accountability/accountability-reporting/school-grades/'
    spend_src = {f['year']: f['source_url'] for f in F['spending'].get('files', [])}

    # enrollment, one row per school and year (CCD year 2024 = the 2024-25 school year, which ends in 2025)
    enrollment = []
    for s in D['schools']:
        for y, n in sorted(s.get('enrollment_by_year', {}).items()):
            if n and int(y) + 1 >= cutoff.FIRST_YEAR:
                enrollment.append({'place_id': place, 'school_id': s['school_number'], 'school': s['name'], 'year': int(y) + 1,
                                   'school_year': _sy(int(y) + 1), 'enrollment': n, 'source_url': D['source_url'].replace(str(D['directory_year']), y)})
    enr = {(r['school_id'], r['year']): r['enrollment'] for r in enrollment}

    grades = []
    comp_keys = ['grade3_ela_achievement', 'ela_achievement', 'ela_gains', 'ela_gains_low25', 'math_achievement', 'math_gains', 'math_gains_low25', 'science_achievement',
                 'social_studies_achievement', 'middle_acceleration', 'graduation_rate', 'college_career_acceleration', 'total_points',
                 'percent_of_points', 'percent_tested', 'pct_economically_disadvantaged']
    for r in sorted(F['grades'].get('rows', []), key=lambda r: (r['school_number'], r['year'])):
        if r['year'] < cutoff.FIRST_YEAR:
            continue
        g = {'place_id': place, 'school_id': r['school_number'], 'school': name.get(r['school_number']), 'year': r['year'], 'school_year': _sy(r['year']),
             'grade': r['grade'], 'informational_baseline': r['year'] == 2023, 'school_type': r.get('school_type')}
        g.update({k: r.get(k) for k in comp_keys})
        g['source_url'] = grade_src
        grades.append(g)

    # statewide averages and grade counts by school type, for each school grades file read (the state's own file)
    grade_state = []
    for r in sorted(F['grades'].get('state', []), key=lambda r: (r['year'], r['school_type'])):
        if r['year'] < cutoff.FIRST_YEAR:
            continue
        x = {'state': 'FL', 'year': r['year'], 'school_year': _sy(r['year']), 'school_type': r['school_type'], 'schools_graded': r['schools_graded']}
        x.update({f'grade_{c}': r.get(f'grade_{c}', 0) for c in 'abcdfi'})
        x.update({k: r.get(k) for k in comp_keys if k not in ('total_points',)})
        if r['school_type'] in ('Middle', 'High'):  # third-grade reading only applies to schools with a third grade
            x['grade3_ela_achievement'] = None
        x['source_url'] = f"https://www.fldoe.org/file/18534/SchoolGrades{str(r['year'])[2:]}.xlsx"
        grade_state.append(x)

    spending = []
    rows = F['spending'].get('rows', [])
    for r in sorted(rows, key=lambda r: (r['year'], r['school_number'])):
        if not r.get('year') or r['year'] < cutoff.FIRST_YEAR:
            continue
        n = enr.get((r['school_number'], r['year']))
        spending.append({'place_id': place, 'school_id': r['school_number'], 'school': name.get(r['school_number']) or r.get('school_name_raw'),
                         'year': r['year'], 'school_year': _sy(r['year']), 'federal_per_student': r.get('federal_ppe'),
                         'state_local_per_student': r.get('state_local_ppe'), 'total_per_student': r.get('total_ppe'), 'enrollment': n,
                         'estimated_total': round(r['total_ppe'] * n) if r.get('total_ppe') and n else None,
                         'source_url': spend_src.get(r['year']) or F['spending'].get('page_url')})

    zs = F['zone_schools'].get('zones', {})
    zones = []
    import json, math, re
    for z in F['zones'].get('zones', []):
        sid = zs.get(z['zone_name'])
        geom = {'type': 'Polygon', 'coordinates': z['rings']} if len(z['rings']) == 1 else {'type': 'MultiPolygon', 'coordinates': [[r] for r in z['rings']]}
        # Shoelace area on a local flat projection. Esri rings: outer rings run clockwise (negative signed area),
        # holes counter-clockwise, so flipping the sign and summing gives the zone's area with holes taken out.
        lat0 = sum(p[1] for r in z['rings'] for p in r) / max(1, sum(len(r) for r in z['rings']))
        kx, ky = 69.172 * math.cos(math.radians(lat0)), 69.0
        tot = 0.0
        for r in z['rings']:
            pts = [(x * kx, y * ky) for x, y in r]
            tot -= sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts))) / 2
        area = round(abs(tot), 2) if z['rings'] else None
        zones.append({'place_id': place, 'zone_id': re.sub(r'[^a-z0-9]+', '-', f"{z['level']} {z['zone_name']}".lower()).strip('-'),
                      'level': z['level'], 'zone_name': z['zone_name'], 'school_id': sid, 'school': name.get(sid),
                      'mou_area': 'MOU' in z['zone_name'], 'pieces': z['pieces'], 'area_sq_mi': area, 'last_edited': z.get('last_edited'),
                      'geometry': json.dumps(geom, separators=(',', ':')), 'source_url': z.get('layer_url') or F['zones'].get('source_url')})

    by_g = {}
    for g in grades:
        by_g.setdefault(g['school_id'], []).append(g)
    by_s = {}
    for s in spending:
        by_s.setdefault(s['school_id'], []).append(s)
    zoned = {}
    for z in zones:
        if z['school_id'] and not z['mou_area']:
            zoned.setdefault(z['school_id'], set()).add(z['level'])
    schools = []
    for s in D['schools']:
        sid = s['school_number']
        gl = sorted(by_g.get(sid, []), key=lambda g: g['year'])
        sl = sorted((x for x in by_s.get(sid, []) if x['total_per_student']), key=lambda x: x['year'])
        op = CHARTER_OPERATORS.get(sid) if s['charter'] else None
        st = s.get('teachers_fte')
        schools.append({
            'place_id': place, 'school_id': sid, 'nces_id': s['nces_id'], 'name': s['name'], 'status': s['status'], 'level': s['level'],
            'school_type': s['school_type'], 'grades': s['grades'], 'charter': s['charter'], 'virtual': s['virtual'],
            'operator_entity_id': 'nonprofit:' + op if op else None,
            'address': s['address'], 'city': s['city'], 'zip': s['zip'], 'phone': s['phone'], 'latitude': s['latitude'], 'longitude': s['longitude'],
            'enrollment': s['enrollment'] if s['status'] == 'Open' else None, 'enrollment_year': D['school_year'] if s['status'] == 'Open' else None,
            'last_year_open': None if s['status'] == 'Open' else _sy(s['last_directory_year'] + 1),
            'teachers_fte': st if s['status'] == 'Open' else None,
            'students_per_teacher': round(s['enrollment'] / st, 1) if s['status'] == 'Open' and st and s.get('enrollment') else None,
            'free_reduced_lunch_pct': round(100 * s['free_reduced_lunch'] / s['enrollment'], 1) if s.get('free_reduced_lunch') and s.get('enrollment') else None,
            'latest_grade': gl[-1]['grade'] if gl else None, 'latest_grade_year': gl[-1]['year'] if gl else None,
            'prior_grade': gl[-2]['grade'] if len(gl) > 1 else None, 'grades_on_record': len(gl),
            'latest_per_student': sl[-1]['total_per_student'] if sl else None, 'latest_spending_year': sl[-1]['year'] if sl else None,
            'zoned_levels': ', '.join(l for l in ('Elementary', 'Middle', 'High') if l in zoned.get(sid, ())) or None,
            'district': F['conf'].get('district_name'), 'page_url': f'/schools/#s-{sid}', 'source_url': D['source_url'],
        })
    schools.sort(key=lambda r: (r['status'] != 'Open', r['name']))

    cal_src = F['calendar'].get('source_url')
    calendar = [{'place_id': place, 'event_id': e['event_id'], 'title': e['title'], 'kind': e['kind'], 'starts': e['starts'], 'ends': e.get('ends'),
                 'all_day': e['all_day'], 'venue': re.sub(r',?\s*(United States|USA)\s*$', '', e.get('venue') or '').strip(' ,') or None, 'school_year': e.get('school_year'), 'source_url': cal_src}
                for e in F['calendar'].get('events', [])]
    # start and end times, typed by hand from the district's yearly chart (data/schools/<county>/bell_times.json)
    B = F['bell']
    bell = [{'place_id': place, 'school_id': r['school_id'], 'school': name.get(r['school_id']) or r['school'], 'part': r.get('part'),
             'kind': 'school day', 'start_time': r['start'], 'end_time': r['end'], 'note': r.get('note'), 'group_name': r.get('group'),
             'school_year': B.get('school_year'), 'source_url': B.get('source_url')} for r in B.get('times', [])]
    bell += [{'place_id': place, 'school_id': None, 'school': None, 'part': x['level'], 'kind': 'early release', 'start_time': None,
              'end_time': x['dismissal'], 'note': 'Early release days let out 2.5 hours before the end of the school day', 'group_name': x['level'],
              'school_year': B.get('school_year'), 'source_url': B.get('source_url')} for x in B.get('early_release', [])]
    _SCH['_schools'] = {'schools': schools, 'grades': grades, 'grade_state': grade_state, 'bell': bell, 'spending': spending, 'enrollment': enrollment, 'calendar': calendar, 'zones': zones}
    return _SCH['_schools']


_SCH = {}


def schools():
    return _school_rows()['schools']


def school_grades():
    return _school_rows()['grades']


def school_bell_times():
    return _school_rows()['bell']


def school_grade_state():
    return _school_rows()['grade_state']


def school_spending():
    return _school_rows()['spending']


def school_enrollment():
    return _school_rows()['enrollment']


def school_calendar():
    return _school_rows()['calendar']


def school_zones():
    return _school_rows()['zones']



# --- Restaurant inspections (/restaurants) and new businesses (/new-businesses) ---------------------------------------

DBPR_PAGE = 'https://www2.myfloridalicense.com/hotels-restaurants/public-records/'
LICENSE_TYPE = {'2010': 'Restaurant or food service', '2012': 'Theme park food cart', '2013': 'Caterer', '2014': 'Food truck or cart',
                '2015': 'Vending machine', '2016': 'Temporary event vendor'}
RANK = {'SEAT': 'Restaurant with seating', 'NOST': 'Takeout, no seating', 'MFDV': 'Food truck', 'HTDG': 'Hot dog cart', 'CATR': 'Caterer',
        'PARK': 'Theme park food cart', 'VEND': 'Vending machine'}
NO_ADDRESS = {'2013', '2014', '2016'}  # caterers, food trucks and event vendors: the license address can be a home
# plain words for each inspection outcome, and how serious it is (ok, warning, fine, closed)
RESULT = {
    'Inspection Completed - No Further Action': ('Met inspection standards', 'ok'),
    'Warning Issued': ('Warning, follow-up visit set', 'warning'),
    'Call Back - Complied': ('Follow-up visit: fixed', 'ok'),
    'Call Back - Extension given, pending': ('Follow-up visit: more time given', 'warning'),
    'Administrative complaint recommended': ('Fine recommended (administrative complaint)', 'fine'),
    'Call Back - Admin. complaint recommended': ('Follow-up visit: not fixed, fine recommended', 'fine'),
    'Admin. Complaint Callback Complied': ('Follow-up after complaint: fixed', 'ok'),
    'Admin. Complaint Callback Not Complied': ('Follow-up after complaint: not fixed', 'fine'),
    'Administrative Complaint Time Extension': ('Follow-up after complaint: more time given', 'fine'),
    'Administrative determination recommended': ('Referred for an administrative decision', 'fine'),
    'Emergency order recommended': ('Ordered closed (emergency order)', 'closed'),
    'Emergency Order Callback Complied': ('Allowed to reopen', 'ok'),
    'Emergency Order Callback Not Complied': ('Stayed closed: not fixed', 'closed'),
    'Emergency Order Callback Time Extension': ('Stayed closed: more time given', 'closed'),
}
# the state's food service violation items since 2013 (DBPR public records layout), in short form
VIOLATION = {
    '01': 'Food from an approved source', '02': 'Labeling, date marking or consumer advisory', '03': 'Food held at the wrong temperature',
    '04': 'Equipment to keep food hot or cold', '05': 'Food thermometers', '06': 'Thawing food', '07': 'Food served again',
    '08': 'Cross-contamination', '09': 'Bare hands on ready-to-eat food', '10': 'Utensils stored in food', '11': 'Sick employee or health policy',
    '12': 'Handwashing and hygiene', '13': 'Clothes, hair restraints, jewelry', '14': 'Equipment built or kept in poor repair',
    '16': 'Dishwashing and sanitizer test kits', '21': 'Wiping cloths and linens', '22': 'Food-contact surfaces not clean or sanitized',
    '23': 'Other surfaces not clean', '24': 'Storing clean equipment and utensils', '25': 'Single-use items', '27': 'Hot and cold water',
    '28': 'Sewage and wastewater', '29': 'Plumbing, backflow, mop sink', '31': 'Handwashing sinks and supplies', '32': 'Bathrooms',
    '33': 'Garbage and premises', '35': 'Roaches, rodents or other pests', '36': 'Floors, walls, ceilings, ventilation', '38': 'Lighting',
    '40': "Employees' belongings", '41': 'Chemicals and toxic items', '42': 'Cleaning equipment', '43': 'Separated from living area',
    '45': 'Fire extinguishers (reported to fire officials)', '46': 'Exits (reported to fire officials)', '47': 'Electrical (reported to fire officials)',
    '48': 'Gas appliances (reported to fire officials)', '49': 'Flammable materials (reported to fire officials)', '50': 'License not displayed',
    '51': 'Other sanitary or safety conditions', '52': 'Misrepresenting food', '53': 'Food manager certification or employee training',
    '54': 'Florida Clean Indoor Air Act', '55': 'Automatic tip notice'}


def _rest_dir():
    from place import PLACE_ID
    return os.path.join(HERE, '..', 'data', 'restaurants', PLACE_ID.split('-', 1)[-1])


def _csv_rows(path):
    import csv
    return list(csv.DictReader(open(path, encoding='utf-8'))) if os.path.exists(path) else []


_KEEP_UPPER = {'LLC', 'II', 'III', 'IV', 'VI', 'USA', 'IHOP', 'TGI', 'YMCA', 'VFW', 'AFB', 'NSA', 'FSU', 'GCSC', 'USO', 'DBA', 'UPS', 'BP', 'AMC', 'TCBY'}
_ABBR = {'ST', 'MT', 'DR', 'JR', 'SR', 'BLVD', 'HWY', 'PKWY', 'STE', 'RD', 'LN', 'CT', 'PL', 'CIR', 'PT', 'FT'}
_KEEP_LOWER = {'AND', 'OF', 'THE', 'AT', 'ON', 'BY', 'FOR', 'DE', 'DEL', 'Y', 'N', 'IN', 'TO'}


def rest_case(name):
    """A restaurant name from the state's all-caps file in normal casing: "DON JOSE'S" -> "Don Jose's", "MOSEY`S
    DOWNTOWN" -> "Mosey's Downtown", "BRINE BBQ" -> "Brine BBQ", "CAPTAIN D'S" -> "Captain D's". Short words with no
    vowel (BBQ, PCB, KFC) and known initials stay in capitals. Names with lower-case letters are left as they are."""
    if not name:
        return name
    name = re.sub(r"[`\u2019\u00b4]", "'", name.strip())
    if re.search(r'[a-z]', name):
        return name

    def piece(w):
        if not re.search(r'[A-Z]', w):
            return w
        base, apo, tail = w.partition("'")
        core = re.sub(r'[^A-Z]', '', base)
        if re.fullmatch(r'#?\d+[A-Z]', w):  # 30A
            return w
        if core in _KEEP_UPPER or (len(core) <= 4 and not re.search(r'[AEIOUY]', core) and not base.endswith('.') and core not in _ABBR):
            return base + apo + (tail.lower() if len(re.sub(r'[^A-Z]', '', tail)) <= 2 else piece(tail))
        out, cap = [], True
        for i, ch in enumerate(w):
            if ch == "'":
                rest = re.match(r"[A-Z]*", w[i + 1:]).group(0)
                out.append(ch); cap = len(rest) > 2  # O'CHARLEY -> O'Charley, D'S -> D's
                continue
            if ch.isalpha():
                out.append(ch.upper() if cap else ch.lower()); cap = False
            else:
                out.append(ch); cap = ch in '-/.(&+'
        t = ''.join(out)
        return 'Mc' + t[2:].capitalize() if len(t) > 3 and t.startswith('Mc') else t

    words = name.split()
    return ' '.join(w.lower() if 0 < i < len(words) - 1 and w in _KEEP_LOWER else piece(w) for i, w in enumerate(words))


_ADDR_UPPER = {'N', 'S', 'E', 'W', 'NE', 'NW', 'SE', 'SW', 'US', 'SR', 'CR', 'FL', 'PO', 'II', 'III'}


def rest_addr(addr):
    """'1127 1/2 BECK AVE' -> '1127 1/2 Beck Ave', '1409 N US 231 STE B' -> '1409 N US 231 Ste B', 'HWY 77 S' -> 'Hwy 77 S'."""
    if not addr:
        return addr
    if re.search(r'[a-z]', addr):
        addr = addr.upper() if re.search(r'\b[A-Z]{2,}\b', addr) else addr
        if re.search(r'[a-z]', addr):
            return addr
    words = addr.split()
    out = []
    for i, w in enumerate(words):
        core = re.sub(r'[^A-Z]', '', w)
        if core in _ADDR_UPPER or re.fullmatch(r'[#\d/-]+[A-Z]?', w) or (len(core) == 1 and i == len(words) - 1):
            out.append(w)
        else:
            out.append(re.sub(r"[A-Z]+", lambda m: m.group(0).capitalize(), w))
    return re.sub(r'\b(\d+)(St|Nd|Rd|Th)\b', lambda m: m.group(1) + m.group(2).lower(), ' '.join(out))

def rest_city(raw):
    """One spelling per city in the state's files: 'PANAMA CITY BCH' and 'PANAMA CITH BCH' are Panama City Beach."""
    t = re.sub(r'\s+', ' ', (raw or '').upper()).strip()
    if not t:
        return None
    if re.match(r'^PANAMA CIT\w* (B|BCH|BEA)', t):
        t = 'PANAMA CITY BEACH'
    elif t == 'PANAMA':
        t = 'PANAMA CITY'
    elif t == 'MEXICO BCH':
        t = 'MEXICO BEACH'
    return 'Tyndall AFB' if t == 'TYNDALL AFB' else t.title()


def restaurant_slug(name, license_number):
    """The page for one license: /restaurants/<name>-<license number>."""
    s = re.sub(r'[^a-z0-9]+', '-', (name or '').lower().replace("'", '')).strip('-')[:60].strip('-')
    return f'/restaurants/{s}-{license_number}' if s else f'/restaurants/{license_number}'


def _officer_at(name, zip_code, address, _c={}):
    """The Sunbiz document number of the business a person runs when the name and street address on a license are the
    same as an officer, manager or registered agent on that filing ('' when they run several), else None."""
    sys.path.insert(0, os.path.join(HERE, '..', 'data', 'sunbiz'))
    import build_sunbiz as B
    from collections import defaultdict
    if 'idx' not in _c:
        _c['idx'] = defaultdict(set)
        try:
            _, roles = B.load_registry('bay')
        except FileNotFoundError:
            roles = []
        for r in roles:
            if r.get('is_person') and r.get('street') and r.get('zip5'):
                _c['idx'][(B.split_name(r['raw_name'])[0], r['zip5'], r['street'])].add(r['doc_number'])
    docs = _c['idx'].get((B.split_name((name or '').upper())[0], B.zip5(zip_code), B.street_key(address)))
    if not docs:
        return None
    return next(iter(docs)) if len(docs) == 1 else ''


def _doc_entity(doc):
    from entity_graph import build
    bid = 'business:' + doc.lower()
    G = build()
    return G.alias[bid][0] if bid in G.alias else bid


def _licensee_entity(name, sunbiz):
    """The profile id for a license holder: a company local governments paid, a nonprofit, or one Sunbiz filing with the
    same name (business:<doc>, which the API turns into a profile even when nothing else names it)."""
    import ids
    from entity_graph import build
    if not name:
        return None
    G = build()
    gid = ids.gov_id(name)
    if gid and 'gov:' + gid in G.ents and ids.gov(gid)['short'].lower() in name.lower():
        return 'gov:' + gid
    vid = ids.vendor_id(name)
    if vid and 'vendor:' + vid in G.ents:
        return 'vendor:' + vid
    hit = sunbiz.get(_org_norm(name))
    if hit:
        bid = 'business:' + hit[0].lower()
        if bid in G.alias:
            return G.alias[bid][0]
        np = _np_by_doc().get(hit[0].lower())
        return np if np and np in G.ents else bid
    return None


def _is_org(name):
    import re
    return bool(re.search(r'\b(LLC|L\.L\.C|INC|CORP|CORPORATION|CO|COMPANY|LTD|LP|LLP|PA|ENTERPRISES?|GROUP|HOLDINGS|RESTAURANTS?|FOODS?|'
                          r'MANAGEMENT|SERVICES?|PARTNERS|ASSOCIATION|CLUB|CHURCH|SCHOOL|BOARD|COUNTY|CITY|UNIVERSITY|COLLEGE|HOSPITAL|'
                          r'DISTRICT|TRUST|INTERNATIONAL|OF|THE|AND|&)\b', name or '', re.I))


def _restaurant_rows():
    """(restaurants, inspections) from data/restaurants/<county>/ (data/restaurants/fetch_dbpr.py)."""
    if 'rest' in _RC:
        return _RC['rest']
    import ids
    from collections import defaultdict
    from place import PLACE_ID
    d = _rest_dir()
    ins, seen = [], set()
    for r in sorted(_csv_rows(os.path.join(d, 'inspections.csv')), key=lambda r: (len(r['visit_id'] or ''), r['visit_id'] or '')):
        k = tuple(v for c, v in r.items() if c not in ('visit_id', 'inspection_number'))
        if r['date'][:4] >= str(cutoff.FIRST_YEAR) and k not in seen:  # the state file records some visits twice under two ids
            seen.add(k)
            ins.append(r)
    lic = _csv_rows(os.path.join(d, 'licenses.csv'))
    if not ins and not lic:
        _RC['rest'] = ([], [])
        return _RC['rest']
    src_cur = 'https://www2.myfloridalicense.com/sto/file_download/extracts/'
    try:
        import json
        log = json.load(open(os.path.join(d, 'fetch.json')))
        file_of = {u['url'].rsplit('/', 1)[1]: u['url'] for u in log.get('files', []) if u.get('url')}
    except (OSError, ValueError):
        file_of = {}
    lic_file = next((u for n, u in file_of.items() if n.startswith('hrfood')), DBPR_PAGE)
    today = __import__('datetime').date.today()
    year_ago = (today - __import__('datetime').timedelta(days=365)).isoformat()

    # inspections, newest first
    out_i = []
    by_lic = defaultdict(list)
    for r in ins:
        res, level = RESULT.get(r['disposition'], (r['disposition'], 'ok'))
        items = []
        for part in (r.get('violations') or '').split(';'):
            if ':' in part:
                code, n = part.split(':')
                items.append(f"{VIOLATION.get(code, 'Item ' + code)}" + (f' ({n})' if n != '1' else ''))
        row = {'place_id': PLACE_ID, 'visit_id': r['visit_id'] or f"{r['inspection_number']}-{r['visit_number']}", 'license_number': r['license_number'],
               'business_name': rest_case(r['business_name']), 'city': rest_city(r['city']), 'date': r['date'],
               'inspection_type': r['inspection_type'], 'visit_number': int(r['visit_number'] or 1), 'disposition': r['disposition'],
               'result': res, 'result_level': level, 'high_priority': int(r['high_priority'] or 0), 'intermediate': int(r['intermediate'] or 0),
               'basic': int(r['basic'] or 0), 'total_violations': int(r['total_violations'] or 0),
               'violation_codes': (r.get('violations') or '').replace(';', '; ') or None, 'violation_items': '; '.join(items) or None,
               'source_url': DBPR_PAGE}
        out_i.append(row)
        by_lic[r['license_number']].append((row, r))
    # newest first: by date, then the later visit of the same day (an emergency closure, then the reopening visit)
    newest = lambda t: (t[0]['date'], t[0]['visit_number'], len(t[0]['visit_id']), t[0]['visit_id'])
    for v in by_lic.values():
        v.sort(key=newest, reverse=True)
    out_i.sort(key=lambda x: (x['date'], x['visit_number'], len(x['visit_id']), x['visit_id']), reverse=True)

    # one row per license: today's license list, plus every license inspected since 2016 that is no longer listed
    sunbiz = _sunbiz_names()
    cur = {re.sub(r'\D', '', l['license_number']).lstrip('0'): l for l in lic}
    out_r = []
    for key in sorted(set(cur) | {k.lstrip('0') for k in by_lic}):
        l = cur.get(key)
        hist = by_lic.get(key) or by_lic.get(key.zfill(7)) or []
        last_row, last_raw = hist[0] if hist else (None, None)
        tcode = (l or {}).get('license_type_code') or (last_raw or {}).get('license_type_code') or ''
        if tcode not in LICENSE_TYPE:
            continue  # hotels and condos inspected for their food service are on the lodging side of the state's records
        name = (l or {}).get('business_name') or (last_raw or {}).get('business_name') or ''
        addr = '' if tcode in NO_ADDRESS else ' '.join(x for x in [(l or {}).get('address') or (last_raw or {}).get('address'), (l or {}).get('address2')] if x and x.strip())
        licensee = (l or {}).get('licensee') or None
        runs = None if not licensee or _is_org(licensee) else _officer_at((l or {}).get('licensee'), (l or {}).get('zip'), (l or {}).get('address'))
        if licensee and not _is_org(licensee) and runs is None:
            licensee = None  # a private person is named only when they run a registered business (Jeremy, 2026-10-28)
        lname = (ids.biz_case(licensee) if _is_org(licensee) else ids.sunbiz_person(licensee)) if licensee else None
        opened = min((x['date'] for x, raw in hist if raw['inspection_type'] == 'Food-Licensing Inspection'), default=None)
        recent = [x for x, raw in hist if x['date'] >= year_ago]
        closures = [x for x, raw in hist if x['disposition'] == 'Emergency order recommended']
        routine = [x for x, raw in hist if x['inspection_type'].startswith('Routine') and x['visit_number'] == 1]
        out_r.append({
            'place_id': PLACE_ID, 'license_number': key, 'license_type': LICENSE_TYPE[tcode], 'kind': RANK.get((l or {}).get('rank'), LICENSE_TYPE[tcode]),
            'business_name': rest_case(name), 'licensee': lname,
            'licensee_entity_id': _licensee_entity(licensee, sunbiz) if licensee and _is_org(licensee) else _doc_entity(runs) if runs else None,
            'address': rest_addr(addr) if addr else None, 'city': rest_city((l or {}).get('city') or (last_raw or {}).get('city')),
            'zip': (l or {}).get('zip') or (last_raw or {}).get('zip') or None, 'seats': int(l['seats']) if l and l.get('seats') not in (None, '', '0') else None,
            'licensed_now': bool(l), 'license_expires': (l or {}).get('expires') or None, 'risk_level': (l or {}).get('risk_level') or None,
            'opened': opened, 'first_inspection': hist[-1][0]['date'] if hist else None,
            'last_inspection': last_row['date'] if last_row else ((l or {}).get('last_inspection') or None),
            'last_result': last_row['result'] if last_row else None, 'last_result_level': last_row['result_level'] if last_row else None,
            'last_high_priority': last_row['high_priority'] if last_row else None,
            'last_routine_date': routine[0]['date'] if routine else None, 'last_routine_violations': routine[0]['total_violations'] if routine else None,
            'last_routine_high_priority': routine[0]['high_priority'] if routine else None,
            'inspections': len(hist), 'inspections_last_year': len(recent), 'high_priority_last_year': sum(x['high_priority'] for x in recent),
            'closures': len(closures), 'last_closure': closures[0]['date'] if closures else None,
            # the result level of the last six visits, newest first, for the track-record strip on the site and apps
            'recent_results': ' '.join(x['result_level'] for x, raw in hist[:6]) or None,
            'page_url': restaurant_slug(rest_case(name), key),
            # the latest emergency closure: when it reopened (the first passing reopening visit after it) and what was found
            'last_closure_reopened': min((x['date'] for x, raw in hist if closures and x['disposition'] == 'Emergency Order Callback Complied'
                                          and x['date'] >= closures[0]['date']), default=None),
            'last_closure_high_priority': closures[0]['high_priority'] if closures else None,
            'last_closure_items': closures[0]['violation_items'] if closures else None,
            # the plain paragraph at the top of the restaurant's page, written once here so the site and both apps say the same
            'summary': restaurant_summary(rest_case(name), [x for x, raw in hist], today),
            'source_url': lic_file if l else DBPR_PAGE})
    out_r.sort(key=lambda r: (r['business_name'] or '').lower())
    _RC['rest'] = (out_r, out_i)
    return _RC['rest']


_RC = {}


def _fmt_day(d):
    import datetime as dt
    return dt.date.fromisoformat(d).strftime('%b %-d, %Y')


def _rest_visit(x):
    t = x['inspection_type'].replace(' - Food', '').replace('Food-Licensing Inspection', 'Licensing inspection').replace('Complaint Full', 'Complaint').replace('Complaint Partial', 'Complaint (partial)')
    return 'Follow-up visit' if x['visit_number'] > 1 else t


def restaurant_summary(name, hist, today):
    """One plain paragraph about a restaurant's record (hist: its inspections, newest first). Shown at the top of its
    page on the site and on the apps' restaurant screen (the summary column of the restaurants dataset)."""
    import datetime as dt
    plural = lambda n, w: f'{n:,} {w}{"" if n == 1 else "s"}'
    times = lambda n: 'once' if n == 1 else 'twice' if n == 2 else f'{n} times'
    year_ago = (today - dt.timedelta(days=365)).isoformat()
    if not hist:
        return f'{name} has no inspections on file since 2016 yet. New licenses are inspected soon after they open.'
    last = hist[0]
    first = next((x for x in hist if x['visit_number'] == 1), last)
    res = last['result']
    res = res[0].lower() + res[1:] if res[0].isupper() and res[1:2].islower() else res
    out = [f'Last inspected {_fmt_day(last["date"])}: {res}.']
    if last is not first and first['result_level'] != 'ok':
        out.append(f'That was a follow-up to a {_rest_visit(first).lower()} on {_fmt_day(first["date"])} that found {plural(first["high_priority"], "high-priority violation")}.')
    elif last['visit_number'] == 1 and last['total_violations']:
        out.append(f'The inspector found {plural(last["high_priority"], "high-priority violation")}, {last["intermediate"]} intermediate and {last["basic"]} basic.')
    clo = [x for x in hist if x['result_level'] == 'closed' and x['disposition'] == 'Emergency order recommended']
    clo_year = [x for x in clo if x['date'] >= year_ago]
    if clo_year:
        out.append(f'The state closed it {times(len(clo_year))} in the last 12 months (most recently {_fmt_day(clo_year[0]["date"])}).')
    elif clo:
        out.append(f'It was last closed by the state on {_fmt_day(clo[0]["date"])}.')
    else:
        out.append('It has never been closed by the state since 2016.')
    out.append(f'{plural(len(hist), "inspection")} since {hist[-1]["date"][:4]}.')
    return ' '.join(out)


def restaurants():
    return _restaurant_rows()[0]


def restaurant_inspections():
    return _restaurant_rows()[1]


def restaurant_weeks():
    """Inspections countywide in 7-day weeks counted back from the newest inspection (so the first row is the latest
    full week of data), since 2016: inspections, places, follow-ups set, emergency closures and how many first routine
    inspections met standards. The site's and apps' "this week" line and the 12-month figures (the last 52 rows)."""
    import datetime as dt
    from place import PLACE_ID
    I = restaurant_inspections()
    if not I:
        return []
    end = dt.date.fromisoformat(max(x['date'] for x in I))
    first = dt.date(cutoff.FIRST_YEAR, 1, 1)
    by = {}
    for x in I:
        k = (end - dt.date.fromisoformat(x['date'])).days // 7
        by.setdefault(k, []).append(x)
    out, k = [], 0
    while end - dt.timedelta(days=7 * k) >= first:
        we = end - dt.timedelta(days=7 * k)
        ws = max(we - dt.timedelta(days=6), first)
        v = by.get(k, [])
        routine = [x for x in v if x['inspection_type'].startswith('Routine') and x['visit_number'] == 1]
        out.append({'place_id': PLACE_ID, 'week_start': ws.isoformat(), 'week_end': we.isoformat(), 'weeks_ago': k,
                    'inspections': len(v), 'places': len({x['license_number'] for x in v}),
                    'follow_ups': sum(1 for x in v if x['result_level'] in ('warning', 'fine')),
                    'closures': sum(1 for x in v if x['disposition'] == 'Emergency order recommended'),
                    'routine_inspections': len(routine), 'routine_met': sum(1 for x in routine if x['result_level'] == 'ok'),
                    'source_url': DBPR_PAGE})
        k += 1
    return out


def restaurant_problems():
    """How often each violation item was cited in the last 52 weeks (restaurant_weeks), first visits only (not
    follow-ups), most cited first: the "Common problems" list on the site and in the apps."""
    from collections import Counter
    from place import PLACE_ID
    W = restaurant_weeks()[:52]
    if not W:
        return []
    start, end = W[-1]['week_start'], W[0]['week_end']
    firsts = [x for x in restaurant_inspections() if start <= x['date'] <= end and x['visit_number'] == 1]
    n = Counter(p.split(':')[0] for x in firsts for p in (x.get('violation_codes') or '').split('; ') if ':' in p)
    return [{'place_id': PLACE_ID, 'rank': i + 1, 'violation_code': c, 'violation': VIOLATION.get(c, 'Item ' + c),
             'fire_safety': VIOLATION.get(c, '').endswith('(reported to fire officials)'),
             'inspections_cited': k, 'first_visits': len(firsts), 'share': round(k / len(firsts) * 100, 1),
             'period_start': start, 'period_end': end, 'source_url': DBPR_PAGE}
            for i, (c, k) in enumerate(sorted(n.items(), key=lambda t: (-t[1], t[0])))]


FILING_TYPE = {'FLAL': 'Florida LLC', 'DOMP': 'Florida corporation', 'DOMNP': 'Florida nonprofit corporation', 'DOMLP': 'Florida limited partnership',
               'FORL': 'Out-of-state LLC', 'FORP': 'Out-of-state corporation', 'FORNP': 'Out-of-state nonprofit', 'FORLP': 'Out-of-state limited partnership'}


def _clean_city(raw, c):
    """One spelling per city: 'Pcb', 'P C Beach' and 'Panama City Bch, Fl' all become Panama City Beach."""
    import difflib
    t = re.sub(r'[^A-Z ]', ' ', (raw or '').upper())
    t = re.sub(r'\b(FL|FLA|FLORIDA)\b', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    if not t:
        return None
    if t in ('PCB', 'PC BEACH', 'P C BEACH') or (re.match(r'^(PA|PC|P C)', t) and re.search(r'\b(BEACH|BCH|BEECH|BACH|BREACH)\b', t)):
        return 'Panama City Beach'
    names = {'PANAMA', 'PC', 'PANAMA CITY', 'PANAMA CTY'}
    if t in names:
        return 'Panama City'
    fixed = {'LYNNHAVEN': 'LYNN HAVEN', 'SOUTH PORT': 'SOUTHPORT', 'TYNDALL AFB': 'TYNDALL AFB', 'TYNDALL': 'TYNDALL AFB'}
    t = fixed.get(t, t)
    known = sorted(c['cities'] - {'PCB', 'PC'})
    if t not in known:
        m = difflib.get_close_matches(t, known, n=1, cutoff=0.8)
        t = m[0] if m else t
    return 'Tyndall AFB' if t == 'TYNDALL AFB' else t.title()


def new_businesses():
    """Every business filed with the state since 2016 whose main (principal) address is in the county, from the
    Division of Corporations quarterly file (data/sunbiz/<county>/entities.csv.gz). Out-of-state companies count from
    the day they registered to do business in Florida. Only the city and ZIP are published: many small companies list
    a home as their address. People (officers and agents) are on each company's state record, linked by source_url."""
    import csv, gzip, ids
    from place import PLACE_ID
    from entity_graph import build
    sys.path.insert(0, os.path.join(HERE, '..', 'data', 'sunbiz'))
    from counties import county
    key = PLACE_ID.split('-', 1)[-1]
    p = os.path.join(HERE, '..', 'data', 'sunbiz', key, 'entities.csv.gz')
    if not os.path.exists(p):
        return []
    c = county(key)
    G = build()
    rest = {}
    for r in restaurants():
        if r.get('licensee_entity_id') and r['licensed_now']:
            rest.setdefault(r['licensee_entity_id'], []).append(r['business_name'])
    out = []
    for r in csv.DictReader(gzip.open(p, 'rt', encoding='utf-8', errors='replace')):
        d = r.get('file_date') or ''
        if len(d) != 8 or d[4:] < str(cutoff.FIRST_YEAR):
            continue
        z = (r.get('zip') or '')[:5]
        if z not in c['zips'] or (z in c.get('shared_zips', ()) and (r.get('city') or '').upper() not in c['cities']):
            continue
        city = _clean_city(r.get('city'), c)
        if city and city.upper() in c.get('outside_places', ()):
            continue
        doc = r['doc_number'].strip()
        bid = 'business:' + doc.lower()
        np = _np_by_doc().get(doc.lower())
        eid = np if np and np in G.ents else G.alias[bid][0] if bid in G.alias else bid
        last = r.get('last_txn_date') or ''
        out.append({'place_id': PLACE_ID, 'doc_number': doc, 'name': ids.biz_case(r['name'].strip()), 'filing_type': FILING_TYPE.get(r['filing_type'], r['filing_type']),
                    'filed_date': f'{d[4:]}-{d[:2]}-{d[2:4]}', 'filed_month': f'{d[4:]}-{d[:2]}',
                    'status': 'Active' if r.get('status') == 'A' else 'Inactive', 'city': city, 'zip': z,
                    'last_filing_date': f'{last[4:]}-{last[:2]}-{last[2:4]}' if len(last) == 8 else None,
                    'latest_annual_report': int(r['report_year_1']) if (r.get('report_year_1') or '').isdigit() else None,
                    'entity_id': eid, 'restaurants': '; '.join(sorted(set(rest.get(eid, [])))) or None,
                    'source_url': ids.sunbiz_url(r['name'].strip(), doc)})
    out.sort(key=lambda r: (r['filed_date'], r['doc_number']), reverse=True)
    return out


def weekly_roundup():
    from weekly import weekly_roundup as rows
    return rows()


# --- Military and the bases (/military) -----------------------------------------------------------------------------------

def _military_files():
    """data/military/<county>/installations.json (hand-checked), news.json (fetch_news.py) and federal_contracts.json
    (fetch_contracts.py). Empty when the place has no military data."""
    import json
    from place import PLACE_ID
    d = os.path.join(HERE, '..', 'data', 'military', PLACE_ID.split('-', 1)[-1])
    load = lambda f, empty: json.load(open(os.path.join(d, f))) if os.path.exists(os.path.join(d, f)) else empty
    return PLACE_ID, load('installations.json', {'installations': [], 'news_units': []}), load('news.json', {'stories': []}), \
        load('federal_contracts.json', {'awards': [], 'transactions': []})


DEFENSE = 'Department of Defense'
FED_AGENCY_SHORT = {'Department of the Navy': 'U.S. Navy', 'Department of the Air Force': 'U.S. Air Force', 'Department of the Army': 'U.S. Army',
                    'U.S. Coast Guard': 'U.S. Coast Guard', 'Defense Logistics Agency': 'Defense Logistics Agency'}


def fed_agency_id(agency, sub_agency):
    """Entity id for the federal agency that signed a contract: the military branch or sub-agency (Navy, Air Force, Coast
    Guard, VA ...), so a company's profile says who in Washington paid it. Ids start with us- so they never meet a local
    government key."""
    import re
    name = sub_agency or agency
    return 'gov:us-' + re.sub(r'[^a-z0-9]+', '-', (name or '').lower()).strip('-')[:60] if name else None


def fed_recipient_id(name, _c={}):
    """One entity id per federal contractor, shared with the rest of the site: the company's vendor id when local
    governments also paid it, its Sunbiz filing when it also gave to a campaign (business-donor-sunbiz), else a business
    id from its name as registered in SAM.gov."""
    import re
    import ids
    if 'doc' not in _c:
        norm = lambda s: ' '.join(w for w in re.sub(r"[.,'&]", '', (s or '').lower()).split() if w not in ('inc', 'llc', 'co', 'corp', 'company', 'the', 'pa', 'pllc'))
        _c['norm'] = norm
        _c['doc'], _c['dv'] = {}, {}
        for r in business_donor_sunbiz():
            if r.get('sunbiz_doc_number'):
                _c['doc'][norm(r['contributor'])] = r['sunbiz_doc_number'].lower()
                if r.get('vendor_id'):
                    _c['dv'][r['sunbiz_doc_number'].lower()] = r['vendor_id']
    vid = ids.vendor_id(name)
    if vid:
        return 'vendor:' + vid, 'same name as a company local governments paid'
    doc = _c['doc'].get(_c['norm'](name))
    if doc:
        return ('vendor:' + _c['dv'][doc], 'same Sunbiz filing as a local vendor') if doc in _c['dv'] else ('business:' + doc, 'same name as a business campaign donor (Sunbiz)')
    hit = _sunbiz_names().get(_org_norm(name))
    if hit:
        doc = hit[0].lower()
        if doc in _c['dv']:
            return 'vendor:' + _c['dv'][doc], 'same Sunbiz filing as a local vendor'
        np = _np_by_doc().get(doc)
        return (np, 'same Sunbiz filing as a local nonprofit') if np else ('business:' + doc, 'one active Bay County Sunbiz filing with the same name')
    return 'business:' + re.sub(r'[^a-z0-9]+', '-', (name or '').lower()).strip('-')[:80], None


def _profile_url(eid):
    from entity_graph import page_url
    return page_url(eid) if eid else None


def military_installations():
    place, I, N, _ = _military_files()
    out = []
    for b in I['installations']:
        st = [s for s in N['stories'] if s['installation_id'] == b['installation_id']]
        out.append({'place_id': place, **{k: b.get(k) for k in ('installation_id', 'name', 'short_name', 'branch', 'host_unit', 'commander', 'commander_title',
                    'commander_since', 'commander_source_url', 'location', 'opened', 'acres', 'personnel', 'mission', 'storm', 'tenants', 'website', 'dvids_url')},
                    'news_units': '; '.join(u['unit'] for u in I['news_units'] if u['installation_id'] == b['installation_id']),
                    'stories': len(st), 'latest_story': max((s['published'] or '' for s in st), default=None) or None,
                    'as_of': I.get('as_of'), 'source_url': b.get('source_url')})
    return out


def military_news():
    place, I, N, _ = _military_files()
    name = {b['installation_id']: b['short_name'] for b in I['installations']}
    return [{'place_id': place, 'news_id': s['news_id'], 'installation_id': s['installation_id'], 'installation': name.get(s['installation_id']),
             'unit': s['unit'], 'unit_id': s['unit_id'], 'title': s['title'], 'summary': s.get('summary'), 'published': s.get('published'),
             'author': s.get('author'), 'url': s['url'], 'image_url': s.get('image_url'), 'source_url': s.get('source_url')}
            for s in N['stories'] if (s.get('published') or cutoff.FIRST_DATE) >= cutoff.FIRST_DATE]


def _fed_person(name):
    """True for a recipient that is a person's name ('SMITH, DERON', 'WINNIE FEHNRICH'), not a company or a dba."""
    if _is_org(name) or re.search(r'(?i)\b(incorporated|fund|fss|fsrl|department|resort|services?|camp|ground|music|navy|army|air force|electric|electrical|construction|roofing|plumbing|marine|supply|systems|solutions|technolog\w*|consulting|engineering|enterprises?|industries|group|associates|contracting|design|repair|builders|landscap\w*|lawn|pest|cleaning|janitorial|tech|aviation|equipment|machine|tool|works|shop|center|academy|realty|properties|holdings|partners|ventures|global|international|america|american|florida|gulf|coast|bay|panama|emerald|usa|us)\b|\d', name or ''):
        return False
    return 2 <= len(re.sub(r'[^A-Za-z ]', ' ', name).split()) <= 4


def _fed_rows():
    if '_fed' in _MC:
        return _MC['_fed']
    from collections import defaultdict
    place, _, _, F = _military_files()
    tx = [t for t in F['transactions'] if (t.get('date') or '') >= cutoff.FIRST_DATE]
    by_award = defaultdict(list)
    for t in tx:
        by_award[t['award_key']].append(t)
    meta = {a['award_key']: a for a in F['awards']}
    awards, years = [], defaultdict(lambda: {'obligated': 0.0, 'actions': 0, 'awards': set()})
    for k, ts in by_award.items():
        a = meta.get(k) or {}
        if (a.get('end_date') or cutoff.FIRST_DATE) < cutoff.FIRST_DATE:
            continue  # close-out entries on a contract that ended before 2016
        name = a.get('recipient') or ts[-1]['recipient']
        eid, match = fed_recipient_id(name)
        if not match and _fed_person(name):  # a private person is named only when they run a registered business (Jeremy, 2026-10-28)
            name, eid = 'Individual contractor (name withheld)', None
        agency, sub = a.get('agency') or ts[-1]['agency'], a.get('sub_agency') or ts[-1]['sub_agency']
        dates = sorted(t['date'] for t in ts)
        awards.append({'place_id': place, 'award_key': k, 'award_id': a.get('award_id') or ts[-1]['award_id'], 'recipient': name,
                       'recipient_uei': a.get('uei') or ts[-1].get('uei'), 'recipient_city': a.get('recipient_city'),
                       'recipient_entity_id': eid, 'recipient_url': _profile_url(eid), 'recipient_match': match,
                       'agency': agency, 'sub_agency': sub, 'agency_entity_id': fed_agency_id(agency, sub), 'defense': agency == DEFENSE,
                       'award_type': a.get('award_type'), 'description': a.get('description'), 'naics': a.get('naics'),
                       'naics_description': a.get('naics_description'), 'psc': a.get('psc'), 'psc_description': a.get('psc_description'),
                       'start_date': a.get('start_date'), 'end_date': a.get('end_date'), 'first_action_date': dates[0], 'last_action_date': dates[-1],
                       'actions': len(ts), 'obligated': round(sum(t['amount'] or 0 for t in ts), 2), 'award_amount': a.get('award_amount'),
                       'performance_city': a.get('performance_city'), 'performance_county': a.get('performance_county'),
                       'performance_state': a.get('performance_state'), 'source_url': f'https://www.usaspending.gov/award/{k}'})
        for t in ts:
            y = years[(int(t['date'][:4]), eid, name, agency, sub)]
            y['obligated'] += t['amount'] or 0
            y['actions'] += 1
            y['awards'].add(k)
    awards.sort(key=lambda r: (-r['obligated'], r['award_key']))
    yrows = [{'place_id': place, 'year': y, 'recipient': n, 'recipient_entity_id': eid, 'recipient_url': _profile_url(eid), 'agency': ag, 'sub_agency': sub,
              'agency_entity_id': fed_agency_id(ag, sub), 'defense': ag == DEFENSE, 'obligated': round(v['obligated'], 2), 'actions': v['actions'],
              'awards': len(v['awards']), 'source_url': 'https://www.usaspending.gov/search'}
             for (y, eid, n, ag, sub), v in years.items()]
    yrows.sort(key=lambda r: (r['year'], -r['obligated'], r['recipient']))
    _MC['_fed'] = awards, yrows
    return _MC['_fed']


_MC = {}


def federal_contracts():
    return _fed_rows()[0]


def federal_contract_years():
    return _fed_rows()[1]


def tax_districts():
    """Which taxing authorities levy in each tax district (My Address, tax calculator); rates are in property-tax-rates."""
    from addr_page import address_data
    a = address_data()
    codes = {}
    for code, name in a['taxdist'].items():
        codes.setdefault(name, set()).add(code.lstrip('0') or '0')
    return [{'district': k, 'label': d['label'], 'authority_ids': d['stack'], 'total_millage': d['total'],
             'tax_district_codes': sorted(codes.get(k, ()), key=int) or None}
            for k, d in a['districts'].items()]


# --- Elections hub, public notices, job openings (/elections/results, /elections/voting, /notices, /jobs) ---------------

def elections():
    from civic_data import elections as f
    return f()


def election_results():
    from civic_data import election_results as f
    return f()


def election_dates():
    from civic_data import election_dates as f
    return f()


def voting_locations():
    from civic_data import voting_locations as f
    return f()


def public_notices():
    from civic_data import public_notices as f
    return f()


def job_openings():
    from civic_data import job_openings as f
    return f()


def job_boards():
    from civic_data import job_boards as f
    return f()


# --- Utilities and trash pickup (/utilities) ---------------------------------------------------------------------------

SERVICE_LABEL = {'water': 'Water', 'sewer': 'Sewer', 'electric': 'Electricity', 'gas': 'Natural gas', 'internet': 'Internet',
                 'garbage': 'Garbage', 'yard_waste': 'Yard waste and bulk trash', 'bulk': 'Bulk pickup', 'recycling': 'Recycling',
                 'stormwater': 'Stormwater', 'bill': 'Whole bill'}


def utilities_file():
    """data/utilities/<county>/utilities.json: providers, pickup routes, holiday rules and extra rates, copied by hand."""
    import json
    from place import PLACE_ID
    f = os.path.join(HERE, '..', 'data', 'utilities', PLACE_ID.split('-', 1)[-1], 'utilities.json')
    return json.load(open(f)) if os.path.exists(f) else None


def _area(U, area):
    return {'area': area, 'area_name': 'All of ' + _place_name() if area == 'all' else U['areas'].get(area, area),
            'gov_id': None if area == 'all' else area}


def _place_name():
    from place import PLACE
    return PLACE.get('name', '')


def utility_providers():
    U = utilities_file()
    if not U:
        return []
    return [{'place_id': U['place_id'], **_area(U, p['area']), 'service': p['service'], 'service_label': SERVICE_LABEL[p['service']],
             'provider': p['provider'], 'entity_id': p.get('entity_id'), 'entity_name': p.get('entity_name'), 'provider_kind': p.get('provider_kind'), 'coverage': p.get('coverage'),
             'phone': p.get('phone'), 'website': p.get('website'), 'outage_url': p.get('outage_url'), 'notes': p.get('notes'),
             'as_of': U['as_of'], 'source_url': p.get('source_url')} for p in U['providers']]


def trash_pickup():
    """One row per pickup route (or the rule where there is no route map). lookup_layer, zone_field and day_field tell
    /api/v1/utilities where to read an address's route and day live; zone and pickup_days are the route's usual days."""
    U = utilities_file()
    if not U:
        return []
    out = []
    for t in U['trash']:
        for z in t['zones']:
            out.append({'place_id': U['place_id'], **_area(U, t['area']), 'service': t['service'], 'service_label': SERVICE_LABEL[t['service']],
                        'provider': t['provider'], 'zone': z[0] or None, 'pickup_days': z[1] or None, 'zone_area': z[2] if len(z) > 2 else None,
                        'rule': t.get('rule'), 'lookup_layer': t.get('lookup_layer'), 'zone_field': t.get('zone_field'), 'day_field': t.get('day_field'),
                        'notes': t.get('notes'), 'as_of': U['as_of'], 'source_url': t.get('source_url')})
    return out


def trash_holidays():
    U = utilities_file()
    if not U:
        return []
    return [{'place_id': U['place_id'], **_area(U, h['area']), 'provider': h['provider'], 'holiday': h['holiday'], 'when_observed': h['when'],
             'garbage': h['garbage'], 'yard_waste': h['yard_waste'], 'as_of': U['as_of'], 'source_url': U['holiday_sources'].get(h['area'])}
            for h in U['holidays']]


# data/fees/fees_pay_officials.json utility_rates: provider name -> area, and each rate key -> (charge, unit, applies_to)
FEES_AREA = [('Bay County Utility', 'county'), ('Panama City Beach', 'pcb'), ('Panama City', 'pc'), ('Lynn Haven', 'lh'), ('Callaway', 'cw'),
             ('Springfield', 'sp'), ('Mexico Beach', 'mb'), ('Parker', 'parker')]
RATE_KEY = {
    'base_monthly': ('Base charge', 'per month', 'Inside the city'), 'base_monthly_3_4in': ('Base charge', 'per month', '3/4-inch meter'),
    'base_monthly_1in': ('Base charge', 'per month', '1-inch meter'), 'base_monthly_5_8_or_3_4in': ('Base charge (includes 6,000 gallons)', 'per month', '5/8 or 3/4-inch meter'),
    'base_monthly_residential': ('Base charge (includes 6,000 gallons)', 'per month', 'Residential'), 'base_monthly_0_4000gal': ('Base charge (first 4,000 gallons)', 'per month', 'Residential'),
    'per_1000_gal': ('Usage', 'per 1,000 gallons', 'Inside the city'), 'per_1000_gal_above_6000': ('Usage above 6,000 gallons', 'per 1,000 gallons', 'Inside the city'),
    'per_1000_gal_over_4000': ('Usage above 4,000 gallons', 'per 1,000 gallons', 'Residential'),
    'outside_city_base': ('Base charge', 'per month', 'Outside the city'), 'outside_base': ('Base charge', 'per month', 'Outside the city'),
    'outside_per_1000': ('Usage', 'per 1,000 gallons', 'Outside the city'), 'senior_base': ('Base charge', 'per month', 'Seniors 65 and older'),
    'senior_per_1000': ('Usage', 'per 1,000 gallons', 'Seniors 65 and older'), 'sewer_only_flat': ('Sewer-only flat charge', 'per month', 'Sewer customers without county water'),
    'availability_flat': ('Availability charge (not connected)', 'per month', 'Lots where sewer is available'),
}


def utility_rates():
    """Monthly rates set by each public utility: water, sewer and garbage from the Fees & bills research
    (data/fees/fees_pay_officials.json utility_rates), plus extra rows in data/utilities (Parker water, landfill fees)."""
    import json
    U = utilities_file()
    if not U:
        return []
    F = json.load(open(os.path.join(HERE, '..', 'data', 'fees', 'fees_pay_officials.json')))
    out = []

    def add(area, provider, service, charge, amount, unit, applies, effective, src, note=None):
        out.append({'place_id': U['place_id'], **_area(U, area), 'provider': provider, 'service': service, 'service_label': SERVICE_LABEL.get(service, service.title()),
                    'charge': charge, 'amount': amount, 'unit': unit, 'applies_to': applies, 'effective': effective, 'notes': note, 'source_url': src})

    for r in F.get('utility_rates', []):
        area = next((a for k, a in FEES_AREA if k in r['provider']), None)
        if not area:
            continue
        prov, eff, src = r['provider'], r.get('effective'), r.get('source_url')
        for svc in ('water', 'sewer'):
            d = r.get(svc) or {}
            for k, v in d.items():
                if k in RATE_KEY and isinstance(v, (int, float)):
                    charge, unit, applies = RATE_KEY[k]
                    add(area, prov, svc, charge, v, unit, applies, eff, src)
                elif k == 'tiers_per_1000_gal':
                    for t in v:
                        add(area, prov, svc, f"Usage, {t['range']} gallons", t['rate'], 'per 1,000 gallons', 'Residential', eff, src)
                elif isinstance(v, str) and k in ('city_water_franchise_fee', 'utility_tax'):
                    add(area, prov, svc, 'Franchise fee' if 'franchise' in k else 'Utility tax', None, v, 'Added to the water bill', eff, src)
        if isinstance(r.get('garbage'), (int, float)):
            add(area, prov, 'garbage', 'Garbage' if area != 'cw' else 'Solid waste (city trash and yard pickup)', r['garbage'], 'per month', 'Residential', eff, src, r.get('garbage_note'))
        if isinstance(r.get('garbage_senior'), (int, float)):
            add(area, prov, 'garbage', 'Garbage', r['garbage_senior'], 'per month', 'Seniors 65 and older', eff, src)
        if isinstance(r.get('stormwater'), (int, float)):
            add(area, prov, 'stormwater', 'Stormwater', r['stormwater'], 'per month', 'Residential', eff, src)
        if r.get('bill_5000gal'):
            add(area, prov, 'bill', 'Typical monthly bill at 5,000 gallons', r['bill_5000gal'], 'per month', 'Residential, all city charges on the bill', eff, src,
                ' '.join(x for x in [r.get('calc'), r.get('calc_caveat')] if x))
            bp = r.get('bill_parts') or {}  # the same bill split into the parts the Fees & bills page compares
            for k, label in (('water_sewer', 'water and sewer'), ('garbage', 'garbage'), ('other', 'other charges')):
                if bp.get(k):
                    add(area, prov, 'bill', f'Typical monthly bill at 5,000 gallons: {label}', bp[k], 'per month', 'Residential', eff, src, bp.get('other_note') if k == 'other' else None)
    for x in U.get('rates', []):
        add(x['area'], x['provider'], x['service'], x['charge'], x['amount'], x['unit'], x['applies_to'], x['effective'], x['source_url'])
    return out


# --- Savings ideas (government pages) --------------------------------------------------------------------------------

def savings_opportunities():
    from savings_page import opportunity_rows
    return opportunity_rows()


def savings_evidence():
    from savings_page import evidence_rows
    return evidence_rows()


# --- Government profile pages (/governments/<slug>): the top cards, one row per government per fiscal year ----------

def _fy(text):
    """'FY2025', 'FY2025 (2024-25)', 'FY2025-26' -> the year the fiscal year ends in."""
    import re
    m = re.search(r'FY\s?(\d{4})(?:\s?-\s?(\d{2,4}))?', str(text or ''))
    if not m:
        return None
    y = int(m.group(1))
    if m.group(2):
        e = int(m.group(2))
        e = e + 2000 if e < 100 else e
        if e == y + 1:  # 'FY2025-26' names both calendar years
            y = e
    return y


def _budget_status(text):
    s = str(text or '').strip().lower()
    for pre, lbl in (('adopted', 'adopted'), ('final approved', 'adopted'), ('final hearing', 'final hearing held'), ('amended', 'amended'),
                     ('tentative', 'tentative'), ('total is the tentative', 'tentative'), ('draft', 'draft'), ('approximate', 'approximate'),
                     ('county-funded', 'county-funded share')):
        if s.startswith(pre):
            return lbl
    return 'adopted' if 'adopted' in s and 'not' not in s else ('on file' if s else 'adopted')


def government_years():
    """Budget, tax rate, audited actuals, residents, debt and staff for each government in each fiscal year on record.

    One row per government per fiscal year. A blank value means no record for that year (never carried over from
    another year). fiscal_year is the year the fiscal year ends in (FY2026 = Oct 2025 to Sep 2026; schools Jul to Jun).
    """
    import glob, json
    from govs import GOVS
    D = os.path.join(HERE, '..', 'data')
    J = lambda *p: json.load(open(os.path.join(D, *p)))
    bud = {g['id']: g for g in J('tax', 'budgets.json')['governments']}
    fin = {g['id']: g for g in J('tax', 'finances.json')['governments']}
    mil = {a['id']: a for a in J('tax', 'millage.json')['authorities']}
    da = J('debt_audit', 'debt_audit.json')
    fees = {g['name']: g for g in J('fees', 'fees_pay_officials.json')['governments']}
    pop = J('civic', 'population.json')
    files = {}
    for fp in sorted(glob.glob(os.path.join(D, 'budgets', '*.json'))):
        f = json.load(open(fp))
        files[f['gov']] = f['years']
    from place import NAME as PLACE_NAME
    out = []
    for g in GOVS:
        rows = {}
        row = lambda y: rows.setdefault(y, {})
        b = bud.get(g['tax']) or {}
        # budgets: the yearly budget file (data/budgets/<gov>.json), then history, FY2026 and FY2027, which win where both have a year
        entries = [(f"FY{y['fiscal_year']}", {'total_budget': y.get('total'), 'general_fund': y.get('general_fund'), 'source_url': y.get('source_url')}, y.get('status'))
                   for y in files.get(g['key'], [])]
        entries += [(h.get('fy'), h, h.get('note') or 'adopted') for h in b.get('history') or []]
        entries += [('FY2026', b.get('fy2026') or {}, (b.get('fy2026') or {}).get('status')), ('FY2027', b.get('fy2027') or {}, (b.get('fy2027') or {}).get('status'))]
        for fy, x, st in entries:
            y = _fy(fy)
            tot = x.get('total_budget') or x.get('total_budget_less_transfers') or x.get('total_budget_less_interfund_transfers')
            if not y or not (tot or x.get('general_fund')):
                continue
            r = row(y)
            r.update({'budget_total': round(tot) if tot else None, 'general_fund': round(x['general_fund']) if x.get('general_fund') else None,
                      'budget_status': _budget_status(st), 'budget_note': str(st or '')[:300] or None,
                      'budget_excludes_transfers': bool(not x.get('total_budget') and tot),
                      'budget_source_url': x.get('source_url')})
            if isinstance(x.get('millage'), (int, float)):  # the budget's own rate; replaced below by the state's figure where there is one
                r.update({'millage': x['millage'], 'millage_source_url': x.get('source_url')})
            if x.get('employees_fte'):
                r.update({'employees_fte': x['employees_fte'], 'employees_note': x.get('employees_fte_note'), 'employees_source_url': x.get('source_url')})
            elif (x.get('employees_positions') or {}).get('total'):
                r.update({'employees_fte': x['employees_positions']['total'], 'employees_note': x['employees_positions'].get('note'), 'employees_source_url': x.get('source_url')})
        # property tax rate (tax year T pays for FY T+1)
        for t in (mil.get(g['auth']) or {}).get('years') or [] if g.get('auth') else []:
            y = _fy(t.get('fiscal_year')) or (t['tax_year'] + 1)
            if t.get('millage') is None:
                continue
            row(y).update({'tax_year': t['tax_year'], 'millage': t['millage'], 'rolled_back_rate': t.get('rolled_back'), 'property_tax_levy': t.get('levy'),
                           'millage_source_url': t.get('source_url')})
        # audited actuals (state Local Government Financial Reports) and residents that year
        for a in (fin.get(g['tax']) or {}).get('years') or []:
            y = _fy(a['fy'])
            r = row(y)
            r.update({'actual_revenue': round(a['revenue_total']) if a.get('revenue_total') else None,
                      'actual_spending': round(a['expenditure_total_excl_transfers']) if a.get('expenditure_total_excl_transfers') else None,
                      'actuals_source_url': a.get('expenditure_source_url') or a.get('revenue_source_url') or a.get('source_url')})
            if a.get('population'):
                r.update({'population': a['population'], 'population_year': y, 'population_source': 'State population used in the audited financial report'})
        # residents: the April 1, 2025 state estimate counts for FY2025 on; earlier years only from the yearly reports above
        nm = PLACE_NAME if g['kind'] in ('county', 'schools') else g['short']
        est = ((pop.get('places') or {}).get(nm) or {}).get('est')
        if est:
            for y in [y for y in rows if y >= 2025]:
                if not rows[y].get('population'):
                    rows[y].update({'population': est, 'population_year': 2025, 'population_source': pop.get('source_url')})
        # debt: audited total for the fiscal year the audit covers
        d = next((x for x in da['debt'] if g.get('debt') and x['government'].startswith(g['debt'])), None)
        if d and d.get('total_debt') and _fy(d.get('fy')):
            row(_fy(d['fy'])).update({'debt_total': d['total_debt'], 'debt_source_url': d.get('source_url')})
        # staff count from the officials file, in the year its source names
        ft = (fees.get(g.get('fees')) or {}).get('ftes')
        if isinstance(ft, dict) and ft.get('value') and _fy(ft.get('detail')):
            r = row(_fy(ft['detail']))
            if not r.get('employees_fte'):
                r.update({'employees_fte': ft['value'], 'employees_note': ft.get('detail'), 'employees_source_url': ft.get('source_url')})
        start = 7 if g['kind'] == 'schools' else 10
        for y in sorted(rows):
            r = rows[y]
            per = round(r['budget_total'] / r['population']) if r.get('budget_total') and r.get('population') and g['kind'] != 'schools' else None
            out.append({'gov_id': g['key'], 'government': g['name'], 'fiscal_year': y, 'fy': f'FY{y}',
                        'period': f"{['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][start]} {y - 1} to {['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][start - 1]} {y}",
                        **{k: r.get(k) for k in ('budget_total', 'general_fund', 'budget_status', 'budget_note', 'budget_excludes_transfers', 'budget_source_url',
                                                 'tax_year', 'millage', 'rolled_back_rate', 'property_tax_levy', 'millage_source_url',
                                                 'actual_revenue', 'actual_spending', 'actuals_source_url', 'population', 'population_year', 'population_source',
                                                 'debt_total', 'debt_source_url', 'employees_fte', 'employees_note', 'employees_source_url')},
                        'budget_per_resident': per, 'source_url': r.get('budget_source_url') or r.get('actuals_source_url') or r.get('millage_source_url')})
    return out


# --- Budgets by year (/public-money/budget-compare) -------------------------------------------------------------------

_LINE_ALIAS = {'comprehensive planning': 'planning', 'protective inspection': 'building', 'law enforcement': 'police',
               'community redevelopment': 'cra', 'community redevelopment agency': 'cra'}


def _line_key(section, name, code=None):
    """One key per budget line, so the same fund or department lines up across years even when a document words it
    differently ("Legislative - Commission" and "Legislative (commission)", "Community Redevelopment Fund (CRA)" and
    "CRA Fund"). A department or fund number wins when the source gives one."""
    import re
    if code:
        return f'{section[0]}{code}'
    n = re.sub(r'\(.*?\)', '', str(name or '').lower())
    n = re.split(r'\s+[-–]\s+|/', n)[0]
    n = re.sub(r'^\d+\s+', '', n).replace('&', 'and')
    n = re.sub(r'\b(fund|department|dept\.?)\b', '', n)
    n = re.sub(r'[^a-z0-9 ]', '', n)
    n = re.sub(r'\s+', ' ', n).strip()
    return f'{section[0]}:' + _LINE_ALIAS.get(n, n)


def budget_years():
    """Every budget line we have for each government and fiscal year, for comparing one year with another.

    basis 'adopted': the adopted budget's total and General Fund (same figures as government-years), its funds and its
    General Fund departments. Department and fund lines come from data/budgets/<gov>.json (one file per government,
    every year of its budget documents) where there is one, else data/civic/budgets_detail.json (FY2026) and the
    FY2027 lines in data/tax/budgets.json.
    basis 'actual': audited revenue by source and spending by function from the state's Local Government Financial
    Reports (data/tax/finances.json). in_total is false for transfers and borrowing, which the totals leave out.
    """
    import glob, json
    from govs import GOVS
    from money_pages import service_of, SVC_NAME
    D = os.path.join(HERE, '..', 'data')
    J = lambda *p: json.load(open(os.path.join(D, *p)))
    bud = {g['id']: g for g in J('tax', 'budgets.json')['governments']}
    det = {g['gov']: g for g in J('civic', 'budgets_detail.json')['governments']}
    fin = {g['id']: g for g in J('tax', 'finances.json')['governments']}
    files = {}
    for fp in sorted(glob.glob(os.path.join(D, 'budgets', '*.json'))):
        f = json.load(open(fp))
        files[f['gov']] = {y['fiscal_year']: y for y in f['years']}
    gy = {(r['gov_id'], r['fiscal_year']): r for r in government_years()}
    SVC_OTHER = {None: 'Transfers, reserves, debt & disaster', 'other': 'Other services'}
    out = []

    def add(g, y, basis, section, name, amount, **kw):
        if amount is None:
            return
        key = kw.pop('key', None) or _line_key(section, name, kw.pop('code', None))
        svc = service_of(name) if section == 'department' else None
        if svc == 'other':  # a renamed line ("Protective inspection") takes its usual name's service ("building")
            svc = service_of(key.split(':', 1)[-1])
        out.append({'gov_id': g['key'], 'government': g['name'], 'fiscal_year': y, 'fy': f'FY{y}', 'basis': basis, 'section': section,
                    'line_key': key, 'name': name,
                    'service': (SVC_NAME.get(svc) or SVC_OTHER.get(svc)) if section == 'department' else None,
                    'fund_type': kw.pop('fund_type', None), 'amount': round(amount), 'in_total': kw.pop('in_total', True),
                    'status': kw.pop('status', None), 'source_url': kw.pop('source_url', None)})

    for g in GOVS:
        k, b = g['key'], bud.get(g['tax']) or {}
        # totals: the same figures as government-years
        for (gk, y), r in sorted(gy.items()):
            if gk != k:
                continue
            st = r.get('budget_status')
            add(g, y, 'adopted', 'total', 'Total budget' + (' (without transfers between funds)' if r.get('budget_excludes_transfers') else ''), r.get('budget_total'),
                key='total', status=st, source_url=r.get('budget_source_url'))
            add(g, y, 'adopted', 'total', 'General Fund', r.get('general_fund'), key='general_fund', status=st, source_url=r.get('budget_source_url'))
            add(g, y, 'actual', 'total', 'Revenue (audited)', r.get('actual_revenue'), key='revenue_total', status='audited', source_url=r.get('actuals_source_url'))
            add(g, y, 'actual', 'total', 'Spending (audited, without transfers)', r.get('actual_spending'), key='spending_total', status='audited', source_url=r.get('actuals_source_url'))
        # funds and General Fund departments, by year
        years = dict(files.get(k, {}))
        d = det.get(k)
        if d and _fy(d.get('fiscal_year')) not in years:
            years[_fy(d['fiscal_year'])] = {'status': d.get('status'), 'source_url': d.get('source_url'), 'total': d.get('total'), 'funds': d.get('funds') or [],
                                            'general_fund_departments': d.get('general_fund_departments') or []}
        x27 = b.get('fy2027') or {}
        if 2027 not in years and (x27.get('fund_totals') or (x27.get('gf_expenditures') and 'Other departments' not in x27['gf_expenditures'])):
            years[2027] = {'status': _budget_status(x27.get('status')), 'source_url': x27.get('source_url'),
                           'funds': [{'name': n, 'amount': a} for n, a in (x27.get('fund_totals') or {}).items()],
                           'general_fund_departments': [{'name': n, 'amount': a} for n, a in (x27.get('gf_expenditures') or {}).items()]}
        for y, x in sorted(years.items()):
            st = _budget_status(x.get('status'))
            if x.get('total') and not (gy.get((k, y)) or {}).get('budget_total'):  # a total the yearly file doesn't carry
                add(g, y, 'adopted', 'total', 'Total budget', x['total'], key='total', status=st, source_url=x.get('source_url'))
            for f in x.get('funds') or []:
                add(g, y, 'adopted', 'fund', f['name'], f.get('amount'), code=f.get('code'), fund_type=f.get('type'), status=st, source_url=x.get('source_url'))
            for dp in x.get('general_fund_departments') or []:
                add(g, y, 'adopted', 'department', dp['name'], dp.get('amount'), code=dp.get('code'), status=st, source_url=x.get('source_url'))
        # audited actuals
        for a in (fin.get(g['tax']) or {}).get('years') or []:
            y = _fy(a['fy'])
            for n, v in (a.get('revenues') or {}).items():
                add(g, y, 'actual', 'revenue', n, v, in_total='not revenue' not in n, status='audited', source_url=a.get('revenue_source_url') or a.get('source_url'))
            for n, v in (a.get('expenditures') or {}).items():
                add(g, y, 'actual', 'spending', n, v, in_total=n != 'Transfers & other', status='audited', source_url=a.get('expenditure_source_url') or a.get('source_url'))
    return out


# --- Business donors matched to the state corporate registry (data/sunbiz) ----------------------------------------

def business_donor_sunbiz():
    """Business campaign contributors matched to Sunbiz entities, every county with a build. Business-level only:
    no officer, owner or agent names and no addresses (those stay in the private registry schema)."""
    import glob, json
    rows = []
    for fp in sorted(glob.glob(os.path.join(HERE, '..', 'data', 'sunbiz', '*', 'business_donor_sunbiz.json'))):
        rows += json.load(open(fp))['rows']
    return rows


_OFFICER_TITLE = {'RA': 'Registered agent', 'MGR': 'Manager', 'MANA': 'Manager', 'AMBR': 'Authorized member', 'MGRM': 'Managing member',
                  'CEO': 'Chief executive', 'CFO': 'Chief financial officer', 'COO': 'Chief operating officer', 'AP': 'Authorized person',
                  'AUTH': 'Authorized person', 'AR': 'Authorized representative', 'MBR': 'Member', 'MEMB': 'Member', 'OWNE': 'Owner',
                  'G': 'General partner', 'GP': 'General partner', 'PRES': 'President', 'SECR': 'Secretary', 'SEC': 'Secretary', 'TREA': 'Treasurer',
                  'DIR': 'Director', 'DIRE': 'Director', 'CHAI': 'Chair', 'CHAIR': 'Chair', 'VP': 'Vice president', 'VC': 'Vice chair',
                  'ASST': 'Assistant officer', 'SVP': 'Senior vice president', 'EVP': 'Executive vice president', 'GM': 'General manager',
                  # short forms Sunbiz filers type by hand
                  **{k: 'Manager' for k in ('MGMR', 'MNGR', 'MANG', 'MANE', 'MRG', 'MRGR', 'MGRE', 'MGRS', 'MGT', 'MGRF', 'MGMT')},
                  **{k: 'Managing member' for k in ('MMGR', 'MGMB', 'MNGM', 'MRGM', 'MGM', 'MBMG', 'MBG', 'MM', 'MEMP')},
                  **{k: 'Member' for k in ('MMBR', 'MEM')}, **{k: 'Officer' for k in ('OFFI', 'OFF', 'OFC', 'O', 'OTHE')},
                  **{k: 'Treasurer' for k in ('TRES', 'TRE', 'TRS', 'TR')}, **{k: 'Trustee' for k in ('TRUS', 'TRTE')},
                  **{k: 'Owner' for k in ('OWNR', 'OWN')}, **{k: 'Partner' for k in ('PART', 'PTNR')},
                  'AMGR': 'Authorized manager', 'AREP': 'Authorized representative', 'ASSI': 'Assistant officer', 'AS': 'Assistant secretary',
                  'AT': 'Assistant treasurer', 'VPRE': 'Vice president', 'VICE': 'Vice president', 'VPA': 'Vice president',
                  'BOAR': 'Board member', 'EXEC': 'Executive', 'CHMN': 'Chair', 'CIO': 'Chief information officer', 'CTO': 'Chief technology officer',
                  'CAO': 'Chief administrative officer', 'CSEC': 'Corporate secretary', 'SCTY': 'Secretary', 'REGI': 'Registered agent',
                  'COOW': 'Co-owner', 'GMGR': 'General manager', 'FNDR': 'Founder', 'PRIN': 'Principal'}
_OFFICER_LETTER = {'P': 'President', 'V': 'Vice president', 'S': 'Secretary', 'T': 'Treasurer', 'D': 'Director', 'C': 'Chair'}


def officer_title(code):
    """Sunbiz title codes as words: 'PSTD' -> 'President, Secretary, Treasurer, Director'."""
    c = re.sub(r'[^A-Z]', '', (code or '').upper())
    if not c:
        return 'Officer'
    if c in _OFFICER_TITLE:
        return _OFFICER_TITLE[c]
    if set(c) <= set(_OFFICER_LETTER):
        c = c.replace('VP', 'V')
        return ', '.join(dict.fromkeys(_OFFICER_LETTER[x] for x in c))
    return 'Officer'  # an unreadable hand-typed code ('Mrs.', 'Cpsf'); the Sunbiz link shows what was filed


def business_officers():
    """Officers, managers and registered agent of each registered business with a profile on the site, as filed with
    the Florida Division of Corporations (Sunbiz). Names and titles only, never addresses. An officer who is also on a
    profile for that business (a board member, or a business owner who gave to a campaign) carries that profile's id."""
    import ids
    from entity_graph import build
    sys.path.insert(0, os.path.join(HERE, '..', 'data', 'sunbiz'))
    import build_sunbiz as B
    from place import PLACE_ID
    G = build()
    want = {}  # doc (upper) -> the profile that shows it
    for eid in list(G.ents) + list(G.alias):
        if eid.startswith('business:') and re.match(r'^[a-z0-9]+$', eid[9:]):
            want[eid[9:].upper()] = G.alias[eid][0] if eid in G.alias else eid
    for r in restaurants():
        lid = r.get('licensee_entity_id') or ''
        if lid.startswith('business:'):
            want.setdefault(lid[9:].upper(), lid)
    try:
        ents, roles = B.load_registry('bay')
    except FileNotFoundError:
        return []
    who = {}  # (profile id, person key) -> member:/owner: id already linked to that business
    for x in G.links.values():
        if x['relation'] in ('runs', 'board') and x['from_id'].split(':')[0] in ('member', 'owner', 'person'):
            k = ids.person_key(G.ents[x['from_id']]['name'])
            if k:
                who.setdefault((x['to_id'], k), x['from_id'])
    out, seen = [], set()
    for r in roles:
        doc = r['doc_number']
        eid = want.get(doc)
        if not eid or not r['raw_name']:
            continue
        name = ids.sunbiz_person(r['raw_name']) if r['is_person'] else ids.biz_case(r['raw_name'])
        title = officer_title(r['title'])
        k = (doc, name.lower(), title)
        if k in seen:
            continue
        seen.add(k)
        e = ents.get(doc) or {}
        out.append({'place_id': PLACE_ID, 'entity_id': eid, 'sunbiz_doc_number': doc, 'business': ids.biz_case(e.get('name') or ''),
                    'business_status': 'Active' if e.get('status') == 'A' else 'Inactive', 'officer': name, 'title': title,
                    'officer_kind': 'person' if r['is_person'] else 'organization',
                    'officer_entity_id': who.get((eid, ids.person_key(name))) if r['is_person'] else None,
                    'source_url': ids.sunbiz_url(e.get('name') or '', doc)})
    out.sort(key=lambda r: (r['entity_id'], r['title'] == 'Registered agent', r['officer']))
    return out


def owner_gifts():
    """Personal campaign gifts from people who run a registered business (data/campaign/owner_gifts.py), one row per
    person and campaign. The person is named, with the businesses they run; no addresses or occupations."""
    import json
    sys.path.insert(0, os.path.join(HERE, '..', 'data', 'entities'))
    import ids
    fp = os.path.join(HERE, '..', 'data', 'campaign', 'owner_gifts.json')
    if not os.path.exists(fp):
        return []
    import cutoff
    d = json.load(open(fp))
    agg = {}
    for g in d['gifts']:
        if not cutoff.keep(g.get('date')):
            continue  # 2016 is the first year shown (some 2016 campaigns took gifts in 2015)
        r = agg.setdefault((g['owner_id'], g['cand_id']), {'n': 0, 'amt': 0.0, 'dates': []})
        r['n'] += 1
        r['amt'] += g['amount']
        if g.get('date'):
            r['dates'].append(g['date'])
    rows = []
    for (pk, cid), r in agg.items():
        o, c = d['owners'][pk], d['campaigns'][cid]
        biz = o['businesses']
        rows.append({'donor_id': 'owner:' + pk, 'donor': o['name'], 'businesses': '; '.join(ids.biz_case(b['name']) for b in biz),
                     'business_doc_numbers': '; '.join(b['doc_number'] for b in biz), 'active_businesses': sum(1 for b in biz if b['status'] == 'active'),
                     'candidate': c['candidate'], 'candidate_id': ids.person_id(c['candidate']), 'office': c['office'], 'election': c['election'],
                     'gifts': r['n'], 'amount': round(r['amt'], 2), 'first_date': min(r['dates']) if r['dates'] else None,
                     'last_date': max(r['dates']) if r['dates'] else None, 'match': 'same name and street address as a Sunbiz officer, manager or registered agent',
                     'source_url': c['report_url']})
    rows.sort(key=lambda r: (-r['amount'], r['donor'], r['candidate']))
    return rows


# Shared-owner groups: rows are written to the database by registry.publish_group() when an admin confirms a group
# (migration 0032), not by the site build, so the published file is empty and the columns are listed here.
SHARED_OWNER_COLUMNS = ['group_id', 'candidate', 'office', 'election', 'business', 'sunbiz_doc_number', 'business_status', 'business_amount',
                        'business_dates', 'group_businesses', 'group_checks', 'group_total', 'all_checks_1000', 'same_day', 'shared_people',
                        'county', 'source_url', 'campaign_report_url', 'gov_id', 'business_last_filed']
_NUM = {'business_amount', 'group_businesses', 'group_checks', 'group_total', 'shared_people', 'business_last_filed'}
DB_ONLY_COLUMNS = {'shared-owner-groups': {c: ('number' if c in _NUM else 'boolean' if c in ('all_checks_1000', 'same_day') else 'string')
                                           for c in SHARED_OWNER_COLUMNS}}


def shared_owner_groups():
    return []


# School grades and spending come from fldoe.org files read by hand (data/schools/fetch_fldoe.py); until a file is on
# hand the datasets are empty, so their columns are listed here to keep the table and the API stable.
_GRADE_NUM = ['year', 'grade3_ela_achievement', 'ela_achievement', 'ela_gains', 'ela_gains_low25', 'math_achievement', 'math_gains', 'math_gains_low25', 'science_achievement',
              'social_studies_achievement', 'middle_acceleration', 'graduation_rate', 'college_career_acceleration', 'total_points',
              'percent_of_points', 'percent_tested', 'pct_economically_disadvantaged']
DB_ONLY_COLUMNS['school-grades'] = {**{c: 'string' for c in ('place_id', 'school_id', 'school', 'school_year', 'grade', 'school_type')}, 'informational_baseline': 'boolean',
                                    **{c: 'number' for c in _GRADE_NUM}, 'source_url': 'string', 'gov_id': 'string'}
DB_ONLY_COLUMNS['school-grade-state'] = {**{c: 'string' for c in ('state', 'school_year', 'school_type')}, 'year': 'number', 'schools_graded': 'number',
                                         **{f'grade_{c}': 'number' for c in 'abcdfi'},
                                         **{c: 'number' for c in _GRADE_NUM if c not in ('year', 'total_points')}, 'source_url': 'string', 'gov_id': 'string'}
DB_ONLY_COLUMNS['school-spending'] = {**{c: 'string' for c in ('place_id', 'school_id', 'school')}, 'year': 'number', 'school_year': 'string',
                                      **{c: 'number' for c in ('federal_per_student', 'state_local_per_student', 'total_per_student', 'enrollment', 'estimated_total')},
                                      'source_url': 'string', 'gov_id': 'string'}


# Gifts over the per-election limit: rows are written by registry.publish_limit_case() when an admin confirms or
# resolves a case (migration 0038), not by the site build.
OVER_LIMIT_COLUMNS = ['case_id', 'candidate', 'office', 'election', 'election_phase', 'contributor', 'contributor_type', 'gifts', 'gross_amount',
                      'refunds', 'net_amount', 'over_by', 'gift_list', 'first_date', 'last_date', 'possible_double_entry', 'status', 'resolution',
                      'resolution_note', 'resolution_url', 'reviewed_on', 'county', 'source_url', 'gov_id']
DB_ONLY_COLUMNS['over-limit-gifts'] = {c: ('number' if c in ('gifts', 'gross_amount', 'refunds', 'net_amount', 'over_by') else
                                           'boolean' if c == 'possible_double_entry' else 'string') for c in OVER_LIMIT_COLUMNS}


def over_limit_gifts():
    return []


# --- Open books (/public-money/checkbook, /public-money/budget-tracker) ------------------------------------------------
# Each government's own accounting: rows are written to the database when an admin publishes a finance file
# (api/_finance/publish.js, migration 0047), not by the site build, so the build's files hold only the columns.
CHECKBOOK_COLUMNS = ['government', 'fiscal_year', 'paid_on', 'payee', 'payee_kind', 'payee_entity_id', 'amount', 'method', 'doc_no', 'invoice_no',
                     'fund', 'account', 'description', 'source_file', 'upload_id', 'published_at', 'source_url', 'gov_id']
DB_ONLY_COLUMNS['checkbook-payments'] = {c: ('number' if c in ('fiscal_year', 'amount', 'upload_id') else 'string') for c in CHECKBOOK_COLUMNS}
BUDGET_ACTUAL_COLUMNS = ['government', 'fiscal_year', 'as_of', 'line_type', 'fund', 'department', 'account', 'description', 'original_budget',
                         'amended_budget', 'actual_ytd', 'encumbered', 'source_file', 'upload_id', 'published_at', 'source_url', 'gov_id']
DB_ONLY_COLUMNS['budget-actuals'] = {c: ('number' if c in ('fiscal_year', 'original_budget', 'amended_budget', 'actual_ytd', 'encumbered', 'upload_id') else 'string')
                                     for c in BUDGET_ACTUAL_COLUMNS}


def checkbook_payments():
    return []


# Records each government sends from the government workspace (Send records, migration 0092): written to the database
# when staff publish, never by the site build.
BOARD_APPOINTMENT_COLUMNS = ['government', 'board', 'seat', 'person', 'appointed_by', 'term_start', 'term_end', 'notes', 'source_url', 'source_title', 'gov_id']
DB_ONLY_COLUMNS['board-appointments'] = {c: 'string' for c in BOARD_APPOINTMENT_COLUMNS}
FEE_CHANGE_COLUMNS = ['government', 'fee', 'category', 'old_amount', 'new_amount', 'unit', 'effective_date', 'adopted_by', 'source_url', 'source_title', 'gov_id']
DB_ONLY_COLUMNS['fee-changes'] = {c: ('number' if c in ('old_amount', 'new_amount') else 'string') for c in FEE_CHANGE_COLUMNS}


def board_appointments():
    return []


def fee_changes():
    return []


def budget_actuals():
    return []


# --- Nonprofits (data/nonprofits): organizations, money and board members (public IRS and state filings) ----------

def _nonprofit_files(part):
    import glob, json
    rows = []
    for fp in sorted(glob.glob(os.path.join(HERE, '..', 'data', 'nonprofits', '*', 'nonprofits.json'))):
        rows += json.load(open(fp)).get(part, [])
    return rows


def nonprofits():
    return _nonprofit_files('nonprofits')


def nonprofit_payments():
    return _nonprofit_files('payments')


def nonprofit_grants():
    return _nonprofit_files('grants')


def nonprofit_board_members():
    return _nonprofit_files('board_members')


def nonprofit_board_businesses():
    return _nonprofit_files('board_businesses')


# Florida charitable solicitation registrations (FDACS Check-A-Charity, data/nonprofits/fetch_fdacs.py). Column types
# are listed so the table and catalog stay right in a county with no registrations fetched yet.
CHARITY_REGISTRATION_COLUMNS = {c: 'string' for c in (
    'registration_number', 'nonprofit_id', 'name', 'dba', 'fein', 'matched_by', 'status', 'status_detail', 'registration_date', 'expiration_date',
    'city', 'zip', 'website', 'fiscal_year_end')}
CHARITY_REGISTRATION_COLUMNS.update({c: 'number' for c in (
    'total_revenue', 'contributions', 'government_grants', 'program_expenses', 'fundraising_expenses', 'management_expenses', 'total_expenses',
    'program_percent', 'fundraising_percent')})
CHARITY_REGISTRATION_COLUMNS.update({'fundraising_consultants': 'string', 'officers_listed': 'number', 'other_registrations': 'string', 'county': 'string',
                                     'source_url': 'string'})
DB_ONLY_COLUMNS['charity-registrations'] = CHARITY_REGISTRATION_COLUMNS


def charity_registrations():
    return _nonprofit_files('charity_registrations')


# Officials on nonprofit boards: written by registry.publish_board_officials() when an admin confirms a name match
# (migration 0034), not by the site build.
NONPROFIT_OFFICIAL_COLUMNS = ['official_id', 'person_id', 'official', 'official_roles', 'nonprofit_id', 'nonprofit', 'ein', 'titles', 'first_year', 'last_year',
                              'current', 'sources', 'county', 'source_url', 'gov_id']
DB_ONLY_COLUMNS['nonprofit-officials'] = {c: ('number' if c in ('first_year', 'last_year') else 'boolean' if c == 'current' else 'string')
                                          for c in NONPROFIT_OFFICIAL_COLUMNS}


def nonprofit_officials():
    return []


# Officials' business ties: rows are written by careers.publish() when an admin confirms a match (migration 0033).
OFFICIAL_BUSINESS_COLUMNS = {'person_id': 'string', 'official': 'string', 'official_role': 'string', 'business': 'string', 'sunbiz_doc_number': 'string',
                             'titles': 'string', 'role_kind': 'string', 'business_status': 'string', 'filing_type': 'string', 'nonprofit': 'boolean',
                             'principal_city': 'string', 'filed_date': 'string', 'closed_year': 'number', 'role_first_seen': 'string',
                             'county': 'string', 'source_url': 'string', 'gov_id': 'string'}
OFFICIAL_LINK_COLUMNS = {'link_type': 'string', 'person_id': 'string', 'official': 'string', 'other_person_id': 'string', 'other_official': 'string',
                         'candidate': 'string', 'office': 'string', 'business': 'string', 'sunbiz_doc_number': 'string', 'related_business': 'string',
                         'related_doc_number': 'string', 'shared_people': 'number', 'payer': 'string', 'own_government': 'boolean', 'self_gift': 'boolean',
                         'amount': 'number', 'items': 'number', 'first_date': 'string', 'last_date': 'string', 'detail': 'string', 'county': 'string',
                         'source_url': 'string', 'report_url': 'string', 'gov_id': 'string'}
DB_ONLY_COLUMNS['official-businesses'] = OFFICIAL_BUSINESS_COLUMNS
DB_ONLY_COLUMNS['official-business-links'] = OFFICIAL_LINK_COLUMNS


def official_businesses():
    return []


def official_business_links():
    return []


# --- Entity profiles (site/entity_graph.py): every named entity and every documented connection -----------------------

def entity_profiles():
    from entity_graph import profile_rows
    return profile_rows()


def entity_connections():
    from entity_graph import connection_rows
    return connection_rows()


def officeholder_terms():
    """Who held each elected seat, one row per term, from data/civic/officeholders.json
    (data/civic/scripts/officeholders.py). person_name null is a known vacancy (vacant true) or a stretch nobody could
    confirm (confirmed false). start_date null = in office before 2016, the site's first year; end_date null = in office now."""
    import json
    d = json.load(open(os.path.join(HERE, '..', 'data', 'civic', 'officeholders.json')))
    sys.path.insert(0, os.path.join(HERE, '..', 'data', 'entities'))
    import ids
    rows = []
    for g in d['governments']:
        for s in g['seats']:
            for i, t in enumerate(s['terms']):
                src = d['sources'].get(t.get('src')) or {}
                name = t.get('name')
                rows.append({'place_id': d['place_id'], 'gov_id': g['gov_id'], 'government': g['government'], 'body': g['body'],
                             'seat': s['seat'], 'seat_order': s['order'], 'appointed': bool(s.get('appointed')), 'term_order': i, 'person_name': name,
                             'person_id': ids.person_id(name) if name else None,
                             'start_date': t.get('start'), 'end_date': t.get('end'),
                             'start_approx': bool(t.get('start_approx')), 'end_approx': bool(t.get('end_approx')),
                             'how': t.get('how'), 'vacant': bool(t.get('vacant')), 'confirmed': not t.get('gap') or bool(t.get('vacant')), 'note': t.get('note'),
                             'source_title': src.get('title'), 'source_url': src.get('url'),
                             'date_start': t.get('start'), 'date_end': t.get('end'), 'date_precision': 'day'})
    return rows


def official_photos():
    """Official headshots of current officials and department leaders, one row per person, from
    data/civic/official_photos.json (data/civic/scripts/official_photos.py). Only photos the government publishes."""
    import json
    d = json.load(open(os.path.join(HERE, '..', 'data', 'civic', 'official_photos.json')))
    return [{'place_id': d['place_id'], 'person_id': r['person_id'], 'entity_id': 'person:' + r['person_id'], 'name': r['name'],
             'photo_url': 'https://baycounty.me' + r['photo_path'], 'photo_path': r['photo_path'], 'width': r['width'],
             'height': r['height'], 'credit': r['credit'], 'source_url': r['source_url'],
             'image_source_url': r['image_source_url'], 'fetched_on': r['fetched_on']} for r in d['photos']]


def person_photos():
    """Every person photo on the site, one row per profile (site/person_photos.py): government headshots, then chamber
    board and staff headshots. The one lookup every page and app uses to show a face instead of initials."""
    from person_photos import rows
    from place import PLACE_ID
    return [{'place_id': PLACE_ID, 'entity_id': r['entity_id'], 'person_id': r['person_id'], 'name': r['name'],
             'photo_url': r['photo_url'], 'photo_path': r['photo_path'], 'published_by': r['published_by'], 'credit': r['credit'],
             'source_url': r['source_url'], 'image_source_url': r['image_source_url'], 'fetched_on': r['fetched_on']} for r in rows()]


def data_completeness():
    import completeness
    return completeness.rows()


def site_menu():
    from site_menu import site_menu_rows
    return site_menu_rows()


def data_sources():
    from data_sources import rows
    return rows()


def data_source_sites():
    from data_sources import site_rows
    return site_rows()


# --- Emergency and alerts hub (/emergency) ------------------------------------------------------------------------------

def _emergency_file(name, default=None):
    """data/emergency/<county>/<name>: zones.json and resources.json are copied by hand; shelters.json, zones_geo.json and
    notices.json are written by data/emergency/fetch_emergency.js (daily). Live notices are /api/v1/emergency."""
    import json
    from place import PLACE_ID
    f = os.path.join(HERE, '..', 'data', 'emergency', PLACE_ID.split('-', 1)[-1], name)
    return json.load(open(f)) if os.path.exists(f) else default


def evacuation_zones():
    import json
    from place import PLACE_ID
    Z = _emergency_file('zones.json')
    if not Z:
        return []
    G = {g['zone']: g for g in (_emergency_file('zones_geo.json', {}) or {}).get('zones', [])}
    return [{'place_id': PLACE_ID, 'zone': z['zone'], 'sort_order': z['order'], 'color': z['color'], 'where_it_is': z['who'],
             'when_ordered': z['when'], 'plain': z['plain'], 'zone_edited': (G.get(z['zone']) or {}).get('edited'),
             'geometry': json.dumps((G.get(z['zone']) or {}).get('geometry'), separators=(',', ':')) if G.get(z['zone']) else None,
             'map_url': Z['map_url'], 'layer_url': Z['layer_url'], 'as_of': Z['as_of'], 'source_url': Z['source_url']} for z in Z['zones']]


def emergency_shelters():
    from place import PLACE_ID
    S = _emergency_file('shelters.json')
    if not S:
        return []
    cols = ('shelter_id', 'name', 'address', 'shelter_type', 'group_name', 'group_about', 'note', 'status', 'status_as_of', 'lat', 'lng',
            'evacuation_zone', 'operator', 'source_url')
    return [{'place_id': PLACE_ID, **{k: r.get(k) for k in cols}, 'checked': S.get('checked')} for r in S['shelters']]


def emergency_resources():
    from place import PLACE_ID
    R = _emergency_file('resources.json')
    if not R:
        return []
    return [{'place_id': PLACE_ID, 'sort_order': i + 1, **{k: r.get(k) for k in ('resource_id', 'group', 'name', 'org', 'phone', 'url', 'about', 'gov_id')},
             'as_of': R['as_of'], 'source_url': r.get('url')} for i, r in enumerate(R['resources'])]


EMERGENCY_NOTICE_COLS = ('notice_id', 'place_id', 'kind', 'source', 'source_type', 'gov_id', 'title', 'summary', 'instruction', 'severity', 'event',
                         'area', 'zones', 'issued', 'starts', 'ends', 'updated', 'status', 'full_closure', 'roadway', 'first_seen', 'last_seen',
                         'url', 'source_url', 'same_as', 'first_posted')


def emergency_notices():
    """Every notice on file. A notice posted twice (the same alert re-posted with an update) keeps both rows: the older
    one has same_as (the newest version's notice_id) and pages leave it out; the newest has first_posted (data/dupes.py)."""
    N = _emergency_file('notices.json')
    if not N:
        return []
    rows = [{k: n.get(k) for k in EMERGENCY_NOTICE_COLS} for n in N['notices'] if str(n.get('issued') or n.get('first_seen') or '')[:4] >= str(cutoff.FIRST_YEAR)]
    return dupes.mark(rows, dupes.notice_groups(rows, dupes.load_decisions(), feed='alerts'), 'notice_id', 'issued')


def hurricane_prep():
    from place import PLACE_ID
    P = _emergency_file('prep.json')
    if not P:
        return []
    return [{'place_id': PLACE_ID, 'sort_order': i + 1, 'topic': x['topic'], 'step': x['step'], 'text': x['text'], 'source': x['source'],
             'as_of': P['as_of'], 'source_url': x['source_url']} for i, x in enumerate(P['steps'])]


def disaster_declarations():
    from place import PLACE_ID
    R = _emergency_file('rebuild.json')
    if not R:
        return []
    return [{'place_id': PLACE_ID, **d} for d in R['declarations'] if str(d['declared'])[:4] >= str(cutoff.FIRST_YEAR)]


def rebuild_money():
    from place import PLACE_ID
    R = _emergency_file('rebuild.json')
    if not R:
        return []
    cols = ('zip', 'area_name', 'program', 'disaster_number', 'event', 'year', 'count', 'count_label', 'approved', 'amount_paid', 'repair_amount',
            'rental_amount', 'inspected_damage', 'source_url')
    return [{'place_id': PLACE_ID, **{k: r.get(k) for k in cols}} for r in R['by_zip'] if (r.get('year') or 0) >= cutoff.FIRST_YEAR]


DATASETS = [
    ('connections-payees', 'Connections: payees', 'Every payee in the payment records of every local government and agency (contracts, change orders, emergency purchases, check registers, tourism agency payments and the CRA ledger) as one entity, with who paid it and whether it gave to a campaign. dollars_in_records adds every record, and an award and the payments on it can both be records, so it is not a deduplicated total. Unnamed grant recipients are grouped.', connections_payees),
    ('connections-payments', 'Connections: payment records', 'One row per payment record behind the Connections network: which government or agency paid which payee, the record type, amount, date and source. CRA ledger items that are only proposed or planned are not included.', connections_payments),
    ('connections-links', 'Connections: documented links', 'Documented links between payees that are not payments (shared project, address or subcontract), each with its source.', connections_links),
    ('connections-gifts', 'Connections: business gifts to officials', 'Gifts from businesses, PACs and committees to current officeholders and 2026 candidates, one row per donor and official, with the payee id when the donor was also paid by a local government. Individual donors are never included.', connections_gifts),
    ('money-map-gifts', 'Money map: gifts to officials', 'Gifts from businesses and committees to each current officeholder, and whether the donor holds contracts with that official\'s government. Individuals appear only as totals.', money_map_gifts),
    ('money-map-contracts', 'Money map: donor contracts', 'Contracts, awards and payments held by campaign donors, per donor and government.', money_map_contracts),
    ('money-map-votes', 'Money map: votes on donors\' contracts', 'Recorded votes by an official on a contract with one of their own donors, with the gift dates and whether the gifts came before the vote, after it, or both (column gift_before_or_after_vote: before, after, before and after).', money_map_votes),
    ('donor-contracts', 'Donors with government contracts', 'Each business donor matched to a local government contract, award or payment, with the match method and confidence.', donor_contracts),
    ('vendors-directory', 'Companies', 'Every company in BayCounty.me records, with its other spellings, the governments it works with and how many records name it.', vendors_directory),
    ('people-directory', 'People', 'Elected officials, department leaders and 2026 candidates named in BayCounty.me records, with their roles. sort_order is the People page\'s order: by the government they are listed under (primary_gov_id), then title (title_rank 0 mayor, chair or elected officer to 8 past candidate, named in title_group), then last name. status is current (in office, on staff or on the 2026 ballot) or past (former officials and past candidates).', people_directory),
    ('glossary-terms', 'Glossary', 'Plain-English definitions of the government and tax terms used on the site.', glossary_terms),
    ('site-updates', 'What\'s new', 'Each change to the site\'s data and pages, newest first.', site_updates),
    ('savings-opportunities', 'Savings finder: opportunities', 'Places Bay County governments could spend less: the spending each touches, a low and high estimate with its stated assumption, the next step and the records still needed. Every figure is computed from the Accountability projects and the CRA ledger.', savings_opportunities),
    ('savings-evidence', 'Savings finder: evidence', 'The records behind each savings opportunity, one row per project or CRA ledger record: the figure, what it is compared with, the gap or share, cost per unit where one applies, and the source.', savings_evidence),
    ('government-years', 'Governments by year', 'One row per government per fiscal year: adopted budget and its status, general fund, property tax rate and levy, audited actual revenue and spending, residents, audited debt and staff count. A blank means no record for that year. fiscal_year is the year the fiscal year ends (FY2026 = Oct 2025 to Sep 2026; schools Jul to Jun).', government_years),
    ('budget-years', 'Budgets by year, line by line', "Every budget line on record for each government and fiscal year, to compare one year with another. basis adopted: the adopted budget's total and General Fund, each fund and each General Fund department. basis actual: audited revenue by source and spending by function from the state's Local Government Financial Reports (in_total is false for transfers and borrowing, which the audited totals leave out). line_key lines the same fund or department up across years; service groups departments into common services. fiscal_year is the year the fiscal year ends (FY2026 = Oct 2025 to Sep 2026; schools Jul to Jun).", budget_years),
    ('business-donor-sunbiz', 'Business donors in the state corporate registry', 'Each business that gave to a current officeholder or 2026 local candidate, matched to its Florida Division of Corporations (Sunbiz) record: document number, registered name, status and principal city, with the match method. Business-level only; no owner or officer names.', business_donor_sunbiz),
    ('shared-owner-groups', 'Shared-owner campaign gifts', 'Businesses that share an officer, manager or registered agent (state corporate records) and gave to the same local candidate, one row per business. Only groups checked by hand are listed. People are not named. Each company is its own contributor under Florida law, so a group is legal when each company is a real contributor.', shared_owner_groups),
    ('over-limit-gifts', 'Gifts over the contribution limit', "Organizations that gave one local candidate more than Florida's $1,000-per-election limit, as the campaign reported it (s. 106.08, F.S.), net of reported refunds. The primary and general are separate elections. Each case was checked by hand. status is Open (over the limit as reported, no explanation found) or Resolved (resolution says why: a reporting error, an amended report, a refund, a check designated for the general election, or a Florida Elections Commission ruling). A reported overage is not a finding of wrongdoing. Individual donors are not listed.", over_limit_gifts),
    ('nonprofits', 'Nonprofits', 'Every nonprofit in the county: organizations recognized by the IRS with a local address, and active Florida nonprofit corporations (Sunbiz) based here. Type, IRS subsection, latest 990 revenue, expenses and assets, how many board members its filings list, how many of those sit on another local board, government payment records and grants. Board members are in nonprofit-board-members.', nonprofits),
    ('nonprofit-payments', 'Nonprofits: government payment records', 'Payment records on the site (contracts, check registers, tourism agency payments, CRA ledger) whose payee is a local nonprofit, matched by name.', nonprofit_payments),
    ('nonprofit-grants', 'Nonprofits: grants they gave', 'Grants to organizations reported on Schedule I of local nonprofits\' 990 returns, with the recipient linked when it is also a local nonprofit.', nonprofit_grants),
    ('nonprofit-board-members', 'Nonprofits: board members', 'Officers, directors, trustees and key employees of local nonprofits as listed on their IRS returns (2019 on), 990-N postcards and state corporate filings: one row per person per nonprofit with titles, years on file, reported pay and hours, and how many other current local boards the same name sits on (homeowner associations aside). person_id groups the same name across boards; two people with a common name can share one.', nonprofit_board_members),
    ('nonprofit-board-businesses', "Nonprofits: board members' businesses", 'Businesses that local nonprofit board members run, from Florida corporate filings (Sunbiz officers and registered agents), with each business\'s gifts to local campaigns. match is "Name and address" when the person on the nonprofit\'s own state filing is the same Sunbiz person, or "Name" when only one Sunbiz person in the county has that name. person_id matches nonprofit-board-members.', nonprofit_board_businesses),
    ('charity-registrations', 'Nonprofits: Florida charity registrations', 'Charities with a county address registered with the Florida Department of Agriculture and Consumer Services to ask the public for donations (Check-A-Charity): registration status and dates, the revenue and the program, fundraising and management spending each reported to the state, and the professional fundraising firms it uses. nonprofit_id links to the nonprofits dataset (joined by FEIN, then by exact name); the officers and directors each registration lists are in nonprofit-board-members.', charity_registrations),
    ('nonprofit-officials', 'Officials on nonprofit boards', 'Elected officials, department leaders and candidates listed as an officer or director of a local nonprofit in its IRS returns or state corporate filings. Only matches checked by hand are listed.', nonprofit_officials),
    ('official-businesses', "Officials' businesses", 'Registered businesses (Florida Division of Corporations) that list an elected official, department leader or local candidate as an officer, manager or registered agent, with the filing date and status. Each official-to-record match was checked by hand. Only officials and candidates are named.', official_businesses),
    ('official-business-links', "Officials' business ties", "How officials' and candidates' registered businesses connect to public life: two officials on the same business, an official's business giving to a campaign, a donor business that shares an officer with a candidate's business (the shared person is counted, not named), and an official's business paid by a local government. Published only for hand-checked matches.", official_business_links),
    ('business-officers', 'Business officers', "Officers, managers, members and the registered agent of each registered business that has a profile on BayCounty.me (a company paid by a local government, a campaign donor, a federal contractor, a restaurant license holder and others), as filed with the Florida Division of Corporations (Sunbiz). One row per person or company and title; names and titles only, never addresses. officer_entity_id links an officer who already has a profile tied to that business (a nonprofit board member or a business owner who gave to a campaign); entity_id is the business's profile.", business_officers),
    ('owner-gifts', 'Campaign gifts from business owners', "Personal gifts to local campaigns from people who run a registered Florida business, one row per person and campaign. A contributor filed as an individual is listed when the name and street address on the Supervisor of Elections filing are the same as an officer, manager or registered agent of a for-profit business on Sunbiz that was active around the gift; middle initials and Jr/Sr must agree, and protected voters are never matched. Other individual donors are never named. No addresses or occupations.", owner_gifts),
    ('entity-profiles', 'Profiles: people, companies and organizations', 'Every company, elected official, candidate, nonprofit, nonprofit board member, registered business, committee and government named in BayCounty.me records, one row each, with its profile page and how many documented connections it has. entity_id (kind:key) joins entity-connections. Board members are named as their nonprofits\' public filings list them; individual campaign donors are included only when they run a registered business (owner-gifts).', entity_profiles),
    ('entity-connections', 'Connections between people, companies and organizations', "Every documented connection between two entities in entity-profiles, totalled per pair and kind: a government paid a payee, an organization gave to an official's or candidate's campaign, an official voted on a company's contracts, a person sits on a nonprofit's board or runs a business, a nonprofit gave a grant, two payees share a project. Each row has its source. Individual campaign donors are included only when they run a registered business (owner-gifts); officials' board seats and businesses are added by the API once checked by hand.", entity_connections),
    ('officeholder-terms', 'Officeholders by year', "Who held each elected seat, and each government's appointed manager, on every local government since 2016: one row per person per seat, with start_date and end_date, so the officials in office on any date or in any fiscal year can be picked out. person_name is blank for a known vacancy (vacant true) and for a stretch nobody could confirm from the records found (confirmed false); the note says which. start_date blank = in office before 2016; end_date blank = in office now. start_approx / end_approx mark dates known only to the month or year. appointed is true for the government's appointed manager or administrator (the county manager, city managers, Mexico Beach's administrator) and false for elected seats. how is elected, special election, appointed, interim or commission (chosen by the commission). Each term names its source: election results, minutes, budget books, city sites or news. place_id is the place (fl-bay = Bay County).", officeholder_terms),
    ('data-sources', 'Where the data comes from', "Every source BayCounty.me takes records from, one row per source: the topic, the government it covers (or state and federal databases), the link, how we get it (automatic fetch, downloaded and read by hand, a state or federal bulk file, or a live lookup), how often, what we take from it, how we process it and the checks we run.", data_sources),
    ('official-photos', 'Official photos', "Official headshots of current elected officials and department leaders, one row per person: the photo on BayCounty.me (photo_url, a 320px square WebP), who published it (credit) and the government page it came from (source_url), and when it was copied. Only photos a government publishes on its own website; never campaign, news or social media photos. person_id joins officeholder-terms and entity_id joins entity-profiles. Anyone not listed has no published photo and is shown with initials.", official_photos),
    ('person-photos', 'Person photos', "Every photo of a person on BayCounty.me, one row per profile: officials' headshots their government publishes (published_by government, same as official-photos) and chamber of commerce board and staff headshots the chamber publishes on its own site (published_by chamber). entity_id is the profile (person: for officials, member: for board members) and joins entity-profiles and chamber-leaders; person_id is set for officials. photo_url is the 320px square WebP BayCounty.me serves, credit who published it and source_url the page it came from. A government photo wins over a chamber photo for the same person. Anyone not listed is shown with initials.", person_photos),
    ('data-completeness', 'How complete each government\'s data is', "For each government and each portion of its records (adopted budgets, audited spending, tax rates, debt, audit findings, officials by year): the years since 2016 we expect (period, expected), how many we have on file (have), the percent loaded (pct) and a status: complete (100%), partial (50-99%) or missing (under 50%). missing lists the fiscal years not on file. For officials, have and expected are seat-years and pct is the share where the officeholder is confirmed. Votes read from minutes change every few hours and are in /api/v1/import-progress instead.", data_completeness),
    ('data-source-sites', 'Websites our records cite', "Every website cited by the records behind BayCounty.me, per topic, with how many distinct documents and pages from it the data links to. Counted from the data files at each build.", data_source_sites),
    ('site-menu', 'Site menu', "Every link in the site's main menu, one row per link, in English and Spanish: the section and the question it answers, the link's place in the section, and the section's start-here page. place_id is the place the menu belongs to (fl-bay = Bay County), so a menu for another place sits beside it.", site_menu),
    ('checkbook-payments', 'Checkbook: every payment', "Every payment in each government's own check register (checks, ACH, wires and cards), as published from the files the government sends: date, payee, amount, check number, invoice, fund, account and description. fiscal_year is the year the fiscal year ends. Voided checks are left out. Payments to private individuals (refunds, reimbursements) are listed as \"Individual (name withheld)\" with payee_kind individual and a category instead of the description. payee_entity_id links a payee to its profile (entity-profiles) when the site knows it. Bank statements and reconciliations are never published.", checkbook_payments),
    ('board-appointments', 'Board appointments', "Who sits on each advisory board, committee and authority a Bay County government appoints, as the government sends it from its BayCounty.me workspace: the board, the seat, the member's name, who appointed them, and the term (term_start, term_end; blank term_end = no end date given). Appointees are named because a public appointment is public record; no addresses, phone numbers or emails. source_title says which government sent it and when.", board_appointments),
    ('fee-changes', 'Fee and rate changes', "New and changed fees and utility rates, as each government sends them from its BayCounty.me workspace: the fee, a category (utility, trash, permit, parks, impact, license, other), old_amount (blank for a new fee), new_amount, the unit (per month, per 1,000 gallons, each), effective_date and the ordinance or resolution that adopted it. source_title says which government sent it and when.", fee_changes),
    ('budget-actuals', 'Budget vs. actual, month by month', "Each government's budget-vs-actual report as of each month end (as_of), line by line: fund, department, account, the original and amended budget, actual_ytd (spending, or revenue collected, to date) and encumbered (open purchase orders). line_type is expense or revenue. One report per month end, so a fiscal year has a row per line per report. fiscal_year is the year the fiscal year ends (FY2026 = Oct 2025 to Sep 2026).", budget_actuals),
    ('cra-agencies', 'CRAs: tax increment by agency', "One row per Community Redevelopment Agency that collects tax increment in Bay County: when it was created, its base year, the FY2025 increment and how much of it Bay County and the city paid, the total on record, its sunset date and what that date rests on, and the increment still to come under a 3%, 6% or 9% growth scenario. sunset_assumed is true where the CRA's plan was not found.", cra_agencies),
    ('cra-tax-increment', 'CRAs: tax increment by year', "Property tax paid to each CRA by fiscal year, split between Bay County and the city by millage. scenario history: basis reported (from CRA reports, audits and budgets) or filled gap (between two reported years). scenario low, mid, high: FY2026 to the CRA's sunset, from adopted budgets where they exist, then 3%, 6% or 9% growth a year (Front Beach Road capped at $30M). Schools and the water management district are exempt and pay nothing.", cra_tax_increment),
    ('cra-increment-checks', 'CRAs: estimate checked against official figures', "Official county figures for CRA payments next to this estimate for the same year, with the difference in percent.", cra_increment_checks),
    ('chambers', 'Chambers of commerce', "One row per chamber of commerce: what it is and who it serves, its board meetings, its latest IRS Form 990 (revenue, expenses, assets, employees), public money paid to it by local governments and tourism agencies (from nonprofit-payments), its foundation, and links to its member directory, events and join page. entity_id is its profile (entity-profiles). Chambers are private, member-owned nonprofits, not government agencies.", chambers),
    ('chamber-leaders', 'Chambers of commerce: boards and staff', "Each chamber's board (executive committee, directors, ex officio and honorary members), staff and past chairs since 2016, as listed on the chamber's own website on as_of: name, title and the organization each board member represents. No phone numbers, emails or addresses. person_entity_id and organization_entity_id link to profiles; person_match and organization_match say how each link was made (blank = no match, shown as plain text).", chamber_leaders),
    ('chamber-events', 'Chambers of commerce: events and programs', "Upcoming events from each chamber's public calendar (kind event: title, start and end in local time, venue and city, category, the event's own link) and each chamber's yearly and monthly signature programs (kind program: schedule and what it is). chamber_event is false for community events a chamber lists on its calendar. Refreshed daily where the calendar has a public feed.", chamber_events),
    ('community-events', 'Community events', "What's happening around the county in the next two months, from public calendars: the county and city calendars, the library system, visitor bureaus and the Panama City Beach Chamber. One row per event date: title, start and end in local time, town, venue name, category (Community, Public meeting, Library, Chamber), recurring for programs listed on two or more dates, and the event's own link. Refreshed daily. same_as is set on a row that repeats another (the same post listed twice; it names the row kept for it) and first_posted on a kept row that was posted more than once; pages and apps show the kept rows only.", community_events),
    ('beach-access', 'Beach access points', "Every public beach access on the Gulf in the county from the county's GIS: name and number, street address, area (Panama City Beach, Mexico Beach or unincorporated), map point, whether cars can drive on, and whether it is wheelchair accessible (from Panama City Beach's GIS). Parking, restrooms, showers, lifeguards and boardwalks come from the Florida DEP coastal access survey where its site is within about 200 feet (state_site_id); blank means not surveyed.", beach_access),
    ('beach-parking', 'Beach parking lots', "County-run beach parking lots: number of spaces, type of parking, map point and the nearest beach access.", beach_parking),
    ('beach-water-sites', 'Beach water quality: sampling sites', "Each Florida Healthy Beaches Program sampling site in the county (Florida Department of Health), with its latest rated sample, the number of Good, Moderate and Poor samples since first_date, and how many came with a health advisory. Ratings: Good 0-35, Moderate 35.5-70, Poor 70.5 or more enterococci per 100 mL of water.", beach_water_sites),
    ('beach-water-samples', 'Beach water quality: samples', "Every published Healthy Beaches sample at each site: date, enterococcus count per 100 mL, the state's rating and whether a health advisory was issued. The state's lookup shows the latest 50 samples per site; samples are kept here as they come in, so history grows from 2026 on.", beach_water_samples),
    ('beach-conditions', 'Beach conditions and flags', "From the National Weather Service Tallahassee surf zone forecast for the county's coast: kind forecast is one row per forecast period (rip current risk, surf height, UV index, water temperature, weather, winds, sunrise and sunset), the first carrying the beach flag color the beach officials reported to the weather service; kind alert is an active beach or coastal alert; kind flag is the flag color reported each day since we began recording; kind legend is what each flag color means. Refreshed daily.", beach_conditions),
    ('parks', 'Parks', "Every public park in the county from the county's parks inventory (all governments): who runs it, acres, its main use, and yes/no for restrooms, pavilions, picnic tables, playgrounds, sports fields and courts, trails, beach access, boat ramps and docks and fishing piers. facilities and photo_url come from the county's park guide where it lists the park.", parks),
    ('boat-ramps', 'Boat ramps and launches', "Public boat ramps and small-craft launches: park, who runs it, fresh or salt water, waterbody, ramp surface, restroom, dock and fishing pier, and map point.", boat_ramps),
    ('recreation-departments', 'Parks and recreation departments', "Each local government's parks and recreation pages (and the state parks and forest in the county), for program and league sign-ups and facility rentals, checked by hand on as_of.", recreation_departments),
    ('trails', 'Trails', "Named trails from the county's and Panama City Beach's trail maps, with segments added up: miles, surface, allowed uses, skill level and a map point at one end.", trails),
    ('development-projects', 'Development projects', "Development projects on each local government's public planning map: Bay County's development orders for the unincorporated county (site plans for commercial buildings, subdivisions, apartments and other projects, from application to approval) and Panama City Beach's development map. One row per project: name, what it is, size, address, status and the application, approval, building permit and occupancy dates on record. Projects with no date, or nothing since 2016, are left out. Owners and developers are not listed on the maps.", development_projects),
    ('housing-permits', 'New homes permitted', "New privately owned homes authorized by building permits, per year, for the whole county, each city and the unincorporated area, from the U.S. Census Bureau's Building Permits Survey: single-family homes, homes in 2 to 4 unit buildings and in buildings with 5 or more units, with the construction value the permits list and a one-line summary. year_to_date rows cover this year so far (period). estimated is true when the government sent the Census Bureau no monthly reports that year and the figures are the Bureau's estimate.", housing_permits),
    ('road-contracts', 'State road contracts', "Every Florida Department of Transportation construction and maintenance contract in the county that was under way in 2016 or later: what and where, the contractor, the current contract amount, letting, start, estimated finish and final acceptance dates, and status. status is Under way when FDOT's map shows the contract active. vendor_id links a contractor that local governments also paid. project_id is FDOT's item and segment number, which joins road-work-program.", road_contracts),
    ('road-work-program', 'State road work program', "Projects in the Florida Department of Transportation's current adopted five-year work program in the county, one row per project and phase (planning, project development and environment study, design, right of way, construction, construction inspection): what and where, the kind of work, the fiscal years the phase is funded in (July to June, named for the year it ends) and the project's status. FDOT's map layers don't carry dollar amounts; contract amounts are in road-contracts.", road_work_program),
    ('schools', 'Public schools', "One row per public school in the district, open now or closed since 2016: state school number (school_id, district-school), federal id, level, grades taught, district or charter, address and phone of the school building, enrollment and teachers for the latest federal school directory year, students per teacher, share of students eligible for free or reduced-price lunch, latest state school grade and the one before it, latest per-student spending, and which attendance zone levels feed it. operator_entity_id is the nonprofit that runs a charter school (entity-profiles).", schools),
    ('school-grades', 'School grades', "Every Florida school grade (A to F, or I for incomplete) on record for each school since 2016, from the Florida Department of Education's school grades file, one row per school and year. year is the school year's end (2025 = 2024-25). school_type is Elementary, Middle, High or Combination. Components (percent of students: third-grade reading (grade3_ela_achievement), English and math achievement and learning gains, science, social studies, acceleration, graduation rate; total points and percent of points) are filled in for each year whose state file was read (the latest two). No grades were given for 2019-20 (testing was canceled); 2020-21 grades were only given to schools that asked; 2022-23 grades were an informational baseline (informational_baseline true).", school_grades),
    ('school-grade-state', 'School grades statewide', "Florida-wide school grade results by school type (Elementary, Middle, High, Combination, and All), one row per school type and year, worked out from the Florida Department of Education's statewide school grades file: how many schools got each grade (grade_a to grade_i) and the average of each grade component across the state's schools (simple average of schools, not weighted by students). Used to compare a school with the state.", school_grade_state),
    ('school-bell-times', 'School start and end times', "When each public school's day starts and ends this school year (24-hour HH:MM), from the district's published start and end times chart, typed in by hand. Some schools have more than one row: different grade bands (part), a zero period, or a shorter Friday (note). Rows with kind 'early release' give the dismissal time by school level on early release days. school_id is empty for programs that aren't in the federal school directory.", school_bell_times),
    ('school-spending', 'Spending per school', "Per-student spending at each school from the Florida Department of Education's yearly Every Student Succeeds Act (ESSA) per-pupil expenditure reports: federal, state and local, and total, one row per school and year (year = the school year's end). estimated_total multiplies the per-student figure by that year's enrollment from the federal school directory, so it is an estimate, not a reported total.", school_spending),
    ('school-enrollment', 'School enrollment by year', "Students enrolled at each public school each school year since 2015-16 (year = the school year's end), from the U.S. Department of Education's Common Core of Data school directory.", school_enrollment),
    ('school-calendar', 'School district calendar', "The school district's calendar as posted on its website: first and last day, holidays and breaks, no-school days, early release days, end of each grading period, graduations and School Board meetings. kind is first-day, last-day, no-school, break, early-release, grading, graduation, board-meeting or other. starts and ends are local dates (all_day) or local date and time. Refreshed daily; past events of the school year stay on file.", school_calendar),
    ('school-zones', 'School attendance zones', "The school district's attendance zones (which elementary, middle and high school serves each part of the county), from the county GIS server, one row per zone with the school it feeds (school_id), area in square miles, the county's last edit date and the zone's shape as GeoJSON (geometry, longitude/latitude, simplified to about 40 meters). mou_area marks zones the county map labels MOU (covered by a separate agreement). Choice, magnet and charter schools take students from outside their zone.", school_zones),
    ('evacuation-zones', 'Hurricane evacuation zones', "Bay County's hurricane evacuation zones A to D, in the order they are usually called: where each zone is, when it is ordered and what to do, with each zone's shape (geometry, GeoJSON in WGS84, simplified to about 300 m; the county map is the authority). Look up the zone for an address at /api/v1/evacuation-zone.", evacuation_zones),
    ('emergency-shelters', 'Emergency shelters', "Every disaster shelter Bay County Emergency Services lists: special needs, general population, mass care support, recovery and extreme-weather shelters, with the address, the group's open or closed status as the county last posted it (status_as_of), the map point and the evacuation zone the shelter sits in. Not every shelter opens for every storm. The live status is in /api/v1/emergency.", emergency_shelters),
    ('emergency-resources', 'Emergency phone numbers and sign-ups', "The numbers, sign-ups, maps and outage pages people need before and during an emergency, from each organization's own site: 911, the county Emergency Operations Center, AlertBay, the special needs registry, weather offices, FL511 and power outage maps.", emergency_resources),
    ('emergency-notices', 'Emergency notices archive', "Every emergency notice BayCounty.me has recorded for the county, newest first: National Weather Service watches, warnings and advisories, boil-water notices, road closures, water and sewer outages, evacuation orders, shelter openings and storm updates from each government's alert center and news feed, and FL511 state road closures. kind is the topic, status active (live at the last check), ended or lifted. first_seen and last_seen are when BayCounty.me saw it. The live list is /api/v1/emergency. same_as is set on a row that repeats another (the same post listed twice; it names the row kept for it) and first_posted on a kept row that was posted more than once; pages and apps show the kept rows only.", emergency_notices),
    ('hurricane-prep', 'Hurricane prep steps', "Plain-English steps for hurricane season, sandbags, generator safety, an approaching storm and the days after, each with the agency it comes from (Bay County, Ready.gov, CDC, National Weather Service, FEMA, the Army Corps of Engineers).", hurricane_prep),
    ('disaster-declarations', 'Disaster declarations', "Every federal major disaster, emergency and fire management declaration that included the county since 2016, from OpenFEMA: the storm or event, the dates, and which FEMA programs were opened (individual aid to households, public aid to governments, hazard mitigation).", disaster_declarations),
    ('rebuild-money', 'Rebuild money by ZIP code', "Money that reached each ZIP code after storms since 2016, from OpenFEMA: FEMA housing aid to owners and renters (Individuals and Households Program: households that applied, approved, dollars, of which repair and rental help, and FEMA-inspected damage for owners) and flood insurance claims paid (NFIP, building, contents and compliance payments added). One row per ZIP, program and storm. Totals only; FEMA does not publish who received aid and neither does BayCounty.me.", rebuild_money),
    ('elections', 'Elections since 2016', "Every election the Bay County Supervisor of Elections has held since 2016, one row each: the date, name and kind (primary, general, municipal, runoff, referendum, recall, presidential preference primary), registered voters, ballots cast, turnout and precincts reporting. status is final (completely reported), counting (results still coming in) or canceled. A city's own view of a municipal election day and the 2018 recounts are folded into the countywide election. Contest results are in election-results.", elections),
    ('election-results', 'Election results since 2016', "Official results of every contest on a Bay County ballot since 2016, one row per choice: votes on Election Day, in early voting and by mail, the total and percent, and rank in the contest. level is Federal, State, Court, County, School district, City, Special district or Party; gov_id is the local government a contest elects or decides. measure is true for a yes-or-no ballot question. party_primary is REP or DEM for a closed party primary, or Universal primary when every voter could vote. recount is true where the 2018 recount figures replace the first count. person_entity_id links a local candidate to their profile. A blank vote count is 1 to 29 votes, which the law keeps from being reported for privacy. From the Supervisor of Elections' election results site.", election_results),
    ('election-dates', 'Election dates', "Key dates for Bay County elections: registration deadlines, early voting, vote-by-mail request and return deadlines and election days (kept by hand from the Supervisor of Elections' voter guide), plus the upcoming events on the Supervisor of Elections' calendar (canvassing board meetings, tests of the voting equipment), read daily. kind says which; starts_at is the start time when one is given.", election_dates),
    ('voting-locations', 'Where to vote', "Every early voting site for the next countywide election (kind early_voting: any registered Bay County voter can vote at any of them, with the dates and hours) and the Election Day polling place for each of the county's precincts (kind polling_place: on Election Day you vote only at your own precinct's polling place). lat and lon place each on a map, from Bay County's address points. From the Supervisor of Elections.", voting_locations),
    ('public-notices', 'Public notices', "Legal notices published by local governments and public agencies on the county's public notice website: bid and proposal requests, public hearings and ordinances, public meetings and other notices, with the government that posted it (gov_id, blank for agencies that are not one of the county's local governments), the date it was published, the first date it mentions after that (the meeting, hearing or bid due date) and the full text. Court, foreclosure, tax deed, probate and other private notices on the same site are left out. The site keeps 30 days; notices already on file stay as an archive. same_as is set on a row that repeats another (the same post listed twice; it names the row kept for it) and first_posted on a kept row that was posted more than once; pages and apps show the kept rows only. The text has a blank line between paragraphs. reference is the bid, RFQ, ordinance or resolution number found in it; emails, phones and links list every email address, phone number and web address in it, separated by semicolons.", public_notices),
    ('job-openings', 'Government job openings', "Open jobs posted by Bay County, Bay District Schools, the cities and the airport on their own job boards, read daily: title, department, job type, pay where posted, posting and closing dates and the link to apply. Jobs whose closing date has passed are left out. first_seen is the first day the job was on file. same_as is set on a row that repeats another (the same post listed twice; it names the row kept for it) and first_posted on a kept row that was posted more than once; pages and apps show the kept rows only.", job_openings),
    ('job-boards', 'Government job boards', "Each local government's job board and whether its openings are read automatically: openings is how many are open now, blank where the board cannot be read (note says why and where to look).", job_boards),
    ('utility-providers', 'Utilities: who provides each service', "Who provides water, sewer, electricity, natural gas, garbage, yard waste, recycling and internet in each part of the county (area: a city, unincorporated, or all for countywide providers): the provider, what kind of provider it is, whether it covers all, most or some of the area, its phone number, website and outage page, and notes on how the service works. entity_id is the provider's profile (entity-profiles) where there is one. /api/v1/utilities?lat=&lon= picks the rows for one address.", utility_providers),
    ('utility-rates', 'Utilities: rates', "Monthly charges set by each public utility, one row per charge: water and sewer base and usage charges (inside and outside the city, senior rates, meter sizes), garbage and stormwater on the city bill, franchise fees and utility taxes, landfill fees, and a typical monthly bill at 5,000 gallons with its arithmetic in notes, plus the same bill split into water and sewer, garbage and other charges. effective says which rate schedule the row comes from.", utility_rates),
    ('trash-pickup', 'Trash pickup: routes and days', "Garbage, yard waste and bulk pickup in each city: one row per route with its usual pickup days, or the rule where a city has no route map (for example a private hauler sets the day). lookup_layer is the public map layer that holds the routes, zone_field the route field and day_field the day field; /api/v1/utilities?lat=&lon= reads them at an address. zone_area describes a route in words where there is no map.", trash_pickup),
    ('trash-holidays', 'Trash pickup: holiday changes', "How each city's garbage and yard waste pickup changes on holidays, as the city or its hauler publishes it: the holiday, when it falls, and what happens to garbage and yard waste pickup.", trash_holidays),
    ('restaurants', 'Restaurants and food service', "One row per restaurant, food truck, caterer or other food service license in the county: today's state license list plus every license inspected since 2016 that is no longer listed (licensed_now false). Name, kind, license holder (licensee, linked to its profile through licensee_entity_id when it matches a company or Sunbiz filing; a person is named only when their name and the license address match an officer, manager or registered agent of a registered business), location (city and ZIP only for food trucks, caterers and event vendors, whose license address can be a home), seats, when it opened (its first licensing inspection), and its inspection record: the latest result, the latest routine inspection, inspections and high-priority violations in the last 12 months, emergency closures, the results of the last six inspections (recent_results, newest first), the latest emergency closure's reopening date (last_closure_reopened, blank while it has no passing reopening visit), high-priority count and violation items, a plain-language summary of its record (summary, the same words its page and the apps show) and its page on the site (page_url). From the Florida DBPR Division of Hotels and Restaurants.", restaurants),
    ('restaurant-inspections', 'Restaurant inspections', "Every state food safety inspection of a restaurant, food truck, caterer or other food service license in the county since 2016, one row per visit: date, type (routine, complaint, licensing, or a follow-up visit when visit_number is over 1), the state's disposition and what it means in plain words (result, result_level ok, warning, fine or closed), violation counts by priority (high priority violations are the ones most likely to make someone sick), and the violation items cited. From the Florida DBPR Division of Hotels and Restaurants public records, refreshed daily.", restaurant_inspections),
    ('restaurant-weeks', 'Restaurant inspections by week', "Food safety inspections in the county in 7-day weeks counted back from the newest inspection on file (weeks_ago 0 is the latest week), since 2016: inspections, places inspected, follow-ups set (a warning or a recommended fine), emergency closures, and first routine inspections and how many met standards. The last 52 rows are the last 12 months. From the Florida DBPR Division of Hotels and Restaurants.", restaurant_weeks),
    ('restaurant-problems', 'Most common restaurant violations', "How often each food safety violation item was cited in the county in the last 52 weeks of inspections (period_start to period_end), counting first visits only, not follow-ups: inspections that cited it, all first visits, and the share. Fire safety items (fire_safety) are reported to fire officials. From the Florida DBPR Division of Hotels and Restaurants.", restaurant_problems),
    ('new-businesses', 'New businesses', "Every company, nonprofit and partnership filed with the Florida Division of Corporations (Sunbiz) since 2016 whose main address is in the county, newest first: name, type, filing date, whether it is still active, city and ZIP (street addresses are left out because many small companies list a home), its latest annual report, its profile id, any restaurant it holds a license for, and a link to its state record, which names its officers and registered agent. Out-of-state companies count from the day they registered to do business in Florida. Updated when the state publishes its quarterly corporate file.", new_businesses),
    ('weekly-roundup', 'This week in Bay County', "This week's edition of the weekly email and the /this-week page, one row per item: events happening this week (one-off events first; repeating programs and meetings left out), public meetings this week, and votes, contracts and change orders that first appeared on BayCounty.me last week (first_seen; minutes come out weeks after a meeting, so date can be earlier). section is event, meeting, vote, contract or change_order; featured marks what the email shows. people lists who voted no, with profile links. Rebuilt every morning.", weekly_roundup),
    ('military-installations', 'Military installations', "One row per military base in the county: branch, host unit, commander (with the change-of-command story that names them), mission, main tenant commands, size and history, its website and DVIDS page, and how many news stories are on file. Hand-checked from the units' own stories and public base histories; commanders change every two to three years.", military_installations),
    ('military-news', 'Military news from the bases', "News stories published by the public affairs offices of the units at Tyndall Air Force Base and Naval Support Activity Panama City (325th Fighter Wing, 601st Air and Space Operations Center, NSA Panama City, Naval Surface Warfare Center Panama City Division, Navy Experimental Diving Unit), read daily from each unit's DVIDS feed: title, summary, date (Central time), author and the story's own link. Story text and photos stay on DVIDS. 2016 and later.", military_news),
    ('federal-contracts', 'Federal contracts to local companies', "Every federal contract with money obligated since 2016 to a company whose business address is in the county, from USAspending.gov: recipient (as registered in SAM.gov, with its city, never its street address), the agency and branch that signed it, what it buys (description, industry and product codes), start and end dates, and obligated, the money obligated from 2016 on (modifications and cuts included, so it can be negative). award_amount is USAspending's lifetime total, which can include earlier years. defense is true for Department of Defense contracts. recipient_entity_id links to the company's profile; recipient_match says how it was joined to other records (blank: by its own name only).", federal_contracts),
    ('federal-contract-years', 'Federal contracts to local companies by year', "Money obligated each calendar year since 2016 on federal contracts to companies based in the county, per company and signing agency, from USAspending.gov contract transactions: obligated dollars, number of contract actions and number of contracts.", federal_contract_years),
    ('tax-districts', 'Tax districts', 'Which taxing authorities levy property tax in each tax district, and the combined millage. Rates by year are in property-tax-rates (authority_id).', tax_districts),
]

from safety_data import DATASETS as _SAFETY  # noqa: E402  /public-safety (site/safety_data.py)
DATASETS += _SAFETY
from freshness import DATASETS as _FRESH  # noqa: E402  how current each figure is (/data-sources#current)
DATASETS += _FRESH
from volunteer_data import DATASETS as _VOLUNTEER  # noqa: E402  /volunteer (site/volunteer_data.py)
DATASETS += _VOLUNTEER
from correlations import DATASETS as _OVERLAPS, COLUMNS as _OVERLAP_COLUMNS  # noqa: E402  /connections/overlaps (site/correlations.py)
DATASETS += _OVERLAPS
DB_ONLY_COLUMNS.update(_OVERLAP_COLUMNS)
from vote_dollars import DATASETS as _VOTE_DOLLARS  # noqa: E402  contract dollars behind officials' votes (site/vote_dollars.py)
DATASETS += _VOTE_DOLLARS
from contract_coverage import DATASETS as _CONTRACT_CHECK  # noqa: E402  contract votes in the minutes vs the contract list (site/contract_coverage.py)
DATASETS += _CONTRACT_CHECK
from award_followup import DATASETS as _AWARD_FOLLOWUP  # noqa: E402  awards in the minutes with no later record (site/award_followup.py)
DATASETS += _AWARD_FOLLOWUP
from special_events import DATASETS as _SPECIAL  # noqa: E402  special event road closures and guides (site/special_events.py)
DATASETS += _SPECIAL
from site_photos import DATASETS as _SITE_PHOTOS  # noqa: E402  photos of places on the site's own pages (site/site_photos.py)
DATASETS += _SITE_PHOTOS
from planning_boards import DATASETS as _PLANNING  # noqa: E402  planning and zoning boards and members (site/planning_boards.py)
DATASETS += _PLANNING
from amendment3_data import DATASETS as _AMENDMENT3  # noqa: E402  Amendment 3 (2026) schedule, budget estimate, timeline (site/amendment3_data.py)
DATASETS += _AMENDMENT3
from places_page import DATASETS as _PLACES  # noqa: E402  federated /state/county/city places directory (site/places_page.py)
DATASETS += _PLACES
