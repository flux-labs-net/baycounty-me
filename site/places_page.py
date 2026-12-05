"""Multi-tier places directory, statewide landing page (/fl), and zoomed city GIS + tax-stack panels.

Publishes the `places-directory` dataset (one row per indexed state, county and city with its canonical
/state/county/city scope path, millage range, budget, debt and audit totals), renders /fl using the Civic Atlas
layout, and builds the zoomed city boundary map + overlapping tax-bill breakdown for city government pages.
"""
import glob
import html
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
e = lambda s: html.escape(str(s if s is not None else ''))

STATE_SOURCES = [
    ('FL Dept. of Revenue (TACD)', 'Property tax millage rates, levies and the FloridaGIO statewide parcel layer across all 67 counties.', 'https://floridarevenue.com/property/Pages/DataPortal.aspx'),
    ('FL EDR Audited Actuals', 'Audited local government revenue, spending and debt per resident for every county and municipality.', 'https://edr.state.fl.us/Content/local-government/data/data-a-to-z/index.cfm'),
    ('FL Auditor General Reports', 'Official financial and operational audit reports with repeat-finding tracking statewide.', 'https://flauditor.gov/pages/reports.htm'),
    ('FEMA Public Assistance', 'Federal disaster recovery obligations and rebuilding projects by local jurisdiction.', 'https://www.fema.gov/openfema-data-page/public-assistance-funded-projects-details-v1'),
]


NATIONAL_SOURCES = [
    ('U.S. Census TIGER/Line GIS', 'Official state, county, municipal and school district boundary polygons for every U.S. jurisdiction.', 'https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html'),
    ('OpenFEMA Disaster & Grant Data', 'Federal disaster declarations, Public Assistance projects and household aid nationwide.', 'https://www.fema.gov/about/openfema/data-sets'),
    ('USASpending.gov Federal Contracts', 'Every federal prime contract award, recipient and obligated dollar by county and city.', 'https://www.usaspending.gov/'),
    ('IRS Exempt Organizations (Form 990)', 'Public revenue, board leadership and grant records for local nonprofits and chambers.', 'https://www.irs.gov/charities-non-profits/form-990-series-downloads'),
]


def _money_short(n, d=1):
    if not n:
        return '—'
    return f'${n/1e9:,.2f}B' if n >= 1e9 else f'${n/1e6:,.{d}f}M' if n >= 1e6 else f'${n:,.0f}'


def _dp_simplify(ring, eps=1.2):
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


def places_directory_rows():
    """Flat rows for the places-directory dataset: national, state, county and city tiers discovered from places/*/place.json."""
    from place import PLACE_ID, DOMAIN, PLATFORM, all_places
    from home import bill_data, budget_data, stats
    from page_datasets import government_years
    from govs import profile

    bd = budget_data()
    st = stats()
    bill = bill_data()
    places = all_places()
    area_mill = {a['id']: a['t'] for a in bill['areas']}
    y27 = {r['gov_id']: r.get('budget_total') for r in government_years() if r['fiscal_year'] == 2027}
    all_mills = [a['t'] for a in bill['areas'] if a.get('t')]
    active_m_min = round(min(all_mills), 4) if all_mills else None
    active_m_max = round(max(all_mills), 4) if all_mills else None

    total_govs = sum(len(p.get('governments') or []) for p in places)
    rows = [
        {
            'place_id': 'us',
            'tier': 'national',
            'state_code': 'US',
            'state_name': 'United States',
            'state_slug': 'us',
            'county_slug': None,
            'city_slug': None,
            'name': 'United States',
            'short_name': 'United States',
            'scope_path': '/us',
            'local_href': '/us',
            'status': 'live',
            'governments_count': total_govs,
            'millage_min': active_m_min,
            'millage_max': active_m_max,
            'budget_total': round(bd['total27'], 2) if bd.get('total27') else None,
            'debt_total': round(st['debt'], 2) if st.get('debt') else None,
            'audit_findings': st.get('findings'),
            'source_url': f'{DOMAIN}/us',
        }
    ]

    # Group configured places by state so adding a county or new state lights up automatically
    by_state = {}
    for p in places:
        by_state.setdefault(p['_state_slug'], []).append(p)

    for st_slug, st_places in by_state.items():
        first = st_places[0]
        has_active = any(p['_active'] for p in st_places)
        st_govs = sum(len(p.get('governments') or []) for p in st_places)
        rows.append({
            'place_id': st_slug,
            'tier': 'state',
            'state_code': first.get('state', st_slug.upper()),
            'state_name': first.get('state_name', st_slug.upper()),
            'state_slug': st_slug,
            'county_slug': None,
            'city_slug': None,
            'name': first.get('state_name', st_slug.upper()),
            'short_name': first.get('state_name', st_slug.upper()),
            'scope_path': f'/{st_slug}',
            'local_href': f'/{st_slug}' if has_active else f'{PLATFORM.get("domain", DOMAIN)}/{st_slug}',
            'status': 'live' if has_active else 'configured',
            'governments_count': st_govs,
            'millage_min': active_m_min if has_active else None,
            'millage_max': active_m_max if has_active else None,
            'budget_total': round(bd['total27'], 2) if (has_active and bd.get('total27')) else None,
            'debt_total': round(st['debt'], 2) if (has_active and st.get('debt')) else None,
            'audit_findings': st.get('findings') if has_active else None,
            'source_url': f'{DOMAIN}/{st_slug}',
        })

        for p in st_places:
            pid = p.get('id') or f'{st_slug}-{p["_county_slug"]}'
            is_act = p['_active']
            govs = p.get('governments') or []
            cities = [g for g in govs if g.get('kind') == 'city']
            scope = p['_scope_path']
            p_dom = p.get('domain') or DOMAIN
            rows.append({
                'place_id': pid,
                'tier': 'county',
                'state_code': p.get('state', st_slug.upper()),
                'state_name': p.get('state_name', st_slug.upper()),
                'state_slug': st_slug,
                'county_slug': p['_county_slug'],
                'city_slug': None,
                'name': f'{p["name"]}, {p.get("state_name", "")}'.strip(', '),
                'short_name': p['name'],
                'scope_path': scope,
                'local_href': '/' if is_act else scope,
                'status': 'live' if is_act else 'configured',
                'governments_count': len(govs),
                'millage_min': active_m_min if is_act else None,
                'millage_max': active_m_max if is_act else None,
                'budget_total': round(bd['total27'], 2) if (is_act and bd.get('total27')) else None,
                'debt_total': round(st['debt'], 2) if (is_act and st.get('debt')) else None,
                'audit_findings': st.get('findings') if is_act else None,
                'source_url': p_dom,
            })

            for c in cities:
                c_scope = f'{scope}/{c["slug"]}'
                if is_act:
                    prof = profile(c['key'])
                    cm = area_mill.get(c['short'])
                    b_tot = y27.get(c['key']) or (prof.get('budget') or {}).get('total')
                    d_tot = (prof.get('debt') or {}).get('total')
                    auds = prof.get('audits') or []
                    f_cnt = len(auds[0].get('findings') or []) if auds else 0
                else:
                    cm = b_tot = d_tot = f_cnt = None
                rows.append({
                    'place_id': f'{pid}-{c["slug"]}',
                    'tier': 'city',
                    'state_code': p.get('state', st_slug.upper()),
                    'state_name': p.get('state_name', st_slug.upper()),
                    'state_slug': st_slug,
                    'county_slug': p['_county_slug'],
                    'city_slug': c['slug'],
                    'name': c['name'],
                    'short_name': c['short'],
                    'scope_path': c_scope,
                    'local_href': f'/governments/{c["slug"]}' if is_act else c_scope,
                    'status': 'live' if is_act else 'configured',
                    'governments_count': 1,
                    'millage_min': round(cm, 4) if cm is not None else None,
                    'millage_max': round(cm, 4) if cm is not None else None,
                    'budget_total': round(b_tot, 2) if b_tot else None,
                    'debt_total': round(d_tot, 2) if d_tot else None,
                    'audit_findings': f_cnt,
                    'source_url': f'{p_dom}/governments/{c["slug"]}',
                })
    return rows


DATASETS = [
    ('places-directory', 'Places directory',
     'Indexed national, state, county and municipal places in the federated /state/county/city hierarchy, with canonical scope paths, local URLs, millage ranges, adopted budgets, debt and latest audit finding counts.',
     places_directory_rows),
]


def _us_map_svg(live_state_href='/fl', live_state_name='Florida'):
    """Clean cartographic continental U.S. SVG highlighting live indexed states (Florida -> /fl)."""
    us_body = (
        'M34,62 L78,52 L144,54 L212,56 L264,62 L292,76 L320,66 L354,58 L368,78 '
        'L352,102 L344,126 L332,148 L314,174 L298,194 L274,196 L254,204 L224,208 '
        'L204,228 L184,234 L168,214 L148,198 L120,196 L90,188 L56,166 L34,122 Z'
    )
    fl_poly = 'M280,194 L302,194 L314,218 L322,246 L312,250 L300,226 L292,208 L276,204 Z'
    return (
        f'<svg class="at-map-svg" viewBox="0 0 390 275" role="img" aria-label="United States map highlighting {e(live_state_name)}">'
        f'<rect class="at-water" width="390" height="275" rx="10"/>'
        f'<g class="at-grid" aria-hidden="true">'
        f'<line x1="0" y1="70" x2="390" y2="70"/><line x1="0" y1="140" x2="390" y2="140"/><line x1="0" y1="210" x2="390" y2="210"/>'
        f'<line x1="98" y1="0" x2="98" y2="275"/><line x1="195" y1="0" x2="195" y2="275"/><line x1="292" y1="0" x2="292" y2="275"/>'
        f'</g>'
        f'<path class="at-county" d="{us_body}"/>'
        f'<g class="at-fl-lines" aria-hidden="true">'
        f'<line x1="92" y1="54" x2="88" y2="186"/><line x1="148" y1="55" x2="146" y2="198"/>'
        f'<line x1="204" y1="56" x2="204" y2="226"/><line x1="258" y1="62" x2="256" y2="202"/>'
        f'<line x1="308" y1="70" x2="302" y2="192"/><line x1="42" y1="112" x2="346" y2="112"/>'
        f'<line x1="58" y1="158" x2="322" y2="158"/>'
        f'</g>'
        f'<a href="{e(live_state_href)}" aria-label="Open {e(live_state_name)}">'
        f'<path class="at-city is-sel" d="{fl_poly}"/>'
        f'<g class="at-clbl is-sel"><circle cx="304" cy="214" r="4.2"/><text x="304" y="264" text-anchor="middle">{e(live_state_name)} (/fl · Live)</text></g>'
        f'</a>'
        f'<text class="at-sea" x="195" y="138" text-anchor="middle">UNITED STATES · /STATE/COUNTY/CITY</text>'
        f'</svg>'
    )


def national_page():
    """National tier landing page (/us): shows every indexed state and county across the CivicLedger network."""
    from place import PLATFORM, STATE, STATE_SLUG, NAME, SCOPE_PATH
    rows = places_directory_rows()
    nat = next(r for r in rows if r['tier'] == 'national')
    states = [r for r in rows if r['tier'] == 'state']
    counties = [r for r in rows if r['tier'] == 'county']
    cities = [r for r in rows if r['tier'] == 'city']
    plat = PLATFORM.get('name', 'CivicLedger')

    state_chips = ''.join(
        f'<a class="h-at-chip{" is-primary" if s["status"] == "live" else ""}" href="{e(s["local_href"])}">{e(s["name"])} ({e(s["scope_path"])})</a>'
        for s in states
    )
    county_chips = ''.join(
        f'<a class="h-at-chip" href="{e(c["local_href"])}">{e(c["short_name"])} ({e(c["scope_path"])})</a>'
        for c in counties
    )
    def _state_row(s):
        n_co = sum(1 for c in counties if c['state_slug'] == s['state_slug'])
        sub = f'{n_co} indexed {"county" if n_co == 1 else "counties"} · {s["governments_count"]} local governments'
        if s.get('budget_total'):
            sub += f' · {_money_short(s["budget_total"])} budgets'
        return (
            f'<a class="h-at-lrow{" is-alert" if s["status"] == "live" else ""}" href="{e(s["local_href"])}">'
            f'<span><small>State tier · {e(s["scope_path"])}</small><strong>{e(s["name"])}</strong>'
            f'<span>{sub}</span></span>'
            f'<b>{s["status"].title()} →<i>{e(s["scope_path"])}</i></b></a>'
        )

    def _county_row(c):
        sub = f'{c["governments_count"]} local governments'
        if c.get('budget_total'):
            sub += f' · {_money_short(c["budget_total"])} budgets'
        if c.get('debt_total'):
            sub += f' · {_money_short(c["debt_total"])} debt'
        if c.get('audit_findings') is not None:
            sub += f' · {c["audit_findings"]} audit findings'
        return (
            f'<a class="h-at-lrow" href="{e(c["local_href"])}">'
            f'<span><small>County tier · {e(c["scope_path"])}</small><strong>{e(c["name"])}</strong>'
            f'<span>{sub}</span></span>'
            f'<b>Open →<i>{e(c["scope_path"])}</i></b></a>'
        )

    state_rows = ''.join(_state_row(s) for s in states)
    county_rows = ''.join(_county_row(c) for c in counties)
    src_rows = ''.join(
        f'<a class="h-at-lrow" href="{e(url)}" target="_blank" rel="noopener">'
        f'<span><small>Nationwide primary source</small><strong>{e(title)}</strong><span>{e(desc)}</span></span>'
        f'<b>US<i>Source ↗</i></b></a>'
        for title, desc, url in NATIONAL_SOURCES
    )

    return f'''<div class="page home h-home h-atlas st-page">
  <section class="h-at-hero" aria-labelledby="h1">
    <div class="h-at-hleft">
      <p class="h-at-kick">National Public Record · /us · {e(plat)}</p>
      <h1 id="h1">Public records across America, <em class="hl">in plain view.</em></h1>
      <p class="h-at-sub">One open civic ledger organized by <code>/state/county/city</code>. Look up an address or jump into any indexed state, county or municipality with primary sources on every figure.</p>
      <form class="h-addr" action="/my-address/" method="get" role="search">
        <label class="sr" for="usq">Look up an address</label>
        <input id="usq" name="q" type="search" placeholder="Enter an address in {e(NAME)}, {e(STATE)}..." autocomplete="street-address">
        <button type="submit">Look up</button>
      </form>
      <p class="h-addr-note">Adding a new county is one config file in <code>places/&lt;state&gt;-&lt;county&gt;/place.json</code>. Every tier updates automatically.</p>
      <div class="h-at-cities" aria-label="Indexed states and counties">
        <span class="h-at-clabel">States:</span>{state_chips}
        <span class="h-at-clabel">Counties:</span>{county_chips}
      </div>
    </div>

    <div class="h-at-map">
      <div class="h-at-mhd">
        <div>
          <span class="h-at-mkick">National Map · Federated Network</span>
          <strong class="h-at-mtitle">United States</strong>
        </div>
        <div class="h-at-mrate">
          <b>{len(states)} {"state" if len(states) == 1 else "states"} live</b>
          <span>{len(counties)} {"county" if len(counties) == 1 else "counties"} · {len(cities)} cities</span>
        </div>
      </div>
      <div class="h-at-mwrap">{_us_map_svg(f"/{STATE_SLUG}", STATE)}</div>
      <div class="h-at-mft">
        <span class="h-at-mhint">Flagship county: <strong>{e(NAME)}</strong> ({e(SCOPE_PATH)})</span>
        <a href="/{e(STATE_SLUG)}">Open /{e(STATE_SLUG)} →</a>
      </div>
    </div>
  </section>

  <section class="h-at-today" aria-label="National overview">
    <div class="h-today">
      <a class="h-td" href="/{e(STATE_SLUG)}"><span><b>{len(states)} {"state" if len(states) == 1 else "states"} live</b><span>Starting with {e(STATE)} (/{e(STATE_SLUG)})</span></span></a>
      <a class="h-td" href="/"><span><b>{len(counties)} {"county" if len(counties) == 1 else "counties"} · {len(cities)} cities</b><span>{nat["governments_count"]} local governments fully indexed</span></span></a>
      <a class="h-td" href="/compare#services"><span><b>{_money_short(nat["budget_total"])} tracked</b><span>Adopted FY2027 budgets across live governments</span></span></a>
      <a class="h-td" href="/developers"><span><b>Open API &amp; MCP</b><span>Standardized CSV, JSON, SQL schema &amp; /api/v1</span></span></a>
    </div>
  </section>

  <section class="h-at-dirweek st-cols" aria-labelledby="usPlaces">
    <div>
      <div class="h-at-sechd">
        <h2 id="usPlaces">Indexed states &amp; counties</h2>
        <span>Auto-loaded from <code>places/*/place.json</code></span>
      </div>
      <div class="h-at-ledger st-list">
        {state_rows}
        {county_rows}
      </div>
    </div>

    <div>
      <div class="h-at-sechd">
        <h2>National public sources</h2>
        <span>Shared across all 50 states</span>
      </div>
      <div class="h-at-ledger st-list">
        {src_rows}
        <a class="h-at-lfoot" href="/downloads/places-directory.json">
          <span>Download the places directory dataset (JSON / CSV)</span>
          <b>Open data →</b>
        </a>
      </div>
    </div>
  </section>
</div>'''


def _florida_svg(county_name, county_href):
    """Crisp cartographic Florida state SVG highlighting Bay County in the Panhandle."""
    fl_path = (
        'M36,42 L138,42 L162,48 L212,48 L224,38 L244,44 L252,70 L268,94 L292,138 '
        'L314,174 L334,218 L342,262 L338,298 L322,318 L302,324 L292,314 L276,288 '
        'L266,262 L248,236 L236,204 L224,186 L216,158 L206,126 L192,102 L164,86 '
        'L132,90 L108,82 L82,76 L56,74 L34,68 Z'
    )
    return (
        f'<svg class="at-map-svg" viewBox="0 0 380 355" role="img" aria-label="Map of Florida highlighting {e(county_name)}">'
        f'<rect class="at-water" width="380" height="355" rx="10"/>'
        f'<g class="at-grid" aria-hidden="true">'
        f'<line x1="0" y1="90" x2="380" y2="90"/><line x1="0" y1="180" x2="380" y2="180"/><line x1="0" y1="270" x2="380" y2="270"/>'
        f'<line x1="95" y1="0" x2="95" y2="355"/><line x1="190" y1="0" x2="190" y2="355"/><line x1="285" y1="0" x2="285" y2="355"/>'
        f'</g>'
        f'<path class="at-county" d="{fl_path}"/>'
        f'<g class="at-fl-lines" aria-hidden="true">'
        f'<line x1="78" y1="42" x2="78" y2="75"/><line x1="108" y1="42" x2="108" y2="82"/><line x1="142" y1="44" x2="142" y2="88"/>'
        f'<line x1="184" y1="48" x2="184" y2="96"/><line x1="218" y1="48" x2="218" y2="160"/>'
        f'<line x1="208" y1="122" x2="284" y2="122"/><line x1="224" y1="172" x2="314" y2="172"/>'
        f'<line x1="242" y1="222" x2="336" y2="222"/><line x1="268" y1="268" x2="340" y2="268"/>'
        f'<line x1="258" y1="84" x2="276" y2="292"/>'
        f'</g>'
        f'<a href="{e(county_href)}" aria-label="Open {e(county_name)}">'
        f'<path class="at-city is-sel" d="M96,48 L120,48 L122,74 L106,82 L94,74 Z"/>'
        f'<g class="at-clbl is-sel"><circle cx="109" cy="64" r="4.5"/><text x="109" y="34" text-anchor="middle">{e(county_name)} (Live)</text></g>'
        f'</a>'
        f'<text class="at-sea" x="118" y="232">GULF OF MEXICO</text>'
        f'<text class="at-sea" x="308" y="116" transform="rotate(66 308 116)">ATLANTIC OCEAN</text>'
        f'</svg>'
    )


def state_page():
    """Statewide landing page (/fl): shows indexed counties, live municipalities and statewide source feeds."""
    from place import STATE, STATE_SLUG, NAME, SCOPE_PATH, PLATFORM
    rows = places_directory_rows()
    county = next(r for r in rows if r['tier'] == 'county')
    cities = [r for r in rows if r['tier'] == 'city']
    plat = PLATFORM.get('name', 'CivicLedger')

    city_chips = ''.join(
        f'<a class="h-at-chip" href="{e(c["local_href"])}">{e(c["short_name"])}</a>'
        for c in cities
    )
    def _city_row(c):
        parts = [f'Budget {_money_short(c["budget_total"])}' if c.get('budget_total') else 'Municipal profile']
        if c.get('debt_total'):
            parts.append(f'Debt {_money_short(c["debt_total"])}')
        if c.get('audit_findings') is not None:
            af = c['audit_findings']
            parts.append(f'{af} audit finding{"s" if af != 1 else ""}')
        mm = c.get('millage_min')
        right_top = f'${round(mm * 200):,}' if mm else 'Open →'
        right_sub = f'{mm:.2f} mills' if mm else ''
        return (
            f'<a class="h-at-lrow" href="{e(c["local_href"])}">'
            f'<span><small>{e(c["scope_path"])}</small><strong>{e(c["name"])}</strong>'
            f'<span>{" · ".join(parts)}</span></span>'
            f'<b>{right_top}<i>{right_sub}</i></b></a>'
        )

    city_rows = ''.join(_city_row(c) for c in cities)
    src_rows = ''.join(
        f'<a class="h-at-lrow" href="{e(url)}" target="_blank" rel="noopener">'
        f'<span><small>67 of 67 Florida counties</small><strong>{e(title)}</strong><span>{e(desc)}</span></span>'
        f'<b>67/67<i>Source ↗</i></b></a>'
        for title, desc, url in STATE_SOURCES
    )

    return f'''<div class="page home h-home h-atlas st-page">
  <section class="h-at-hero" aria-labelledby="h1">
    <div class="h-at-hleft">
      <p class="h-at-kick">Statewide Public Record · /{e(STATE_SLUG)} · {e(plat)}</p>
      <h1 id="h1">{e(STATE)} public records, <em class="hl">county by county.</em></h1>
      <p class="h-at-sub">Enter an address in an indexed county to inspect property taxes, budgets, schools and board votes, or drill into every local government under <code>/{e(STATE_SLUG)}</code>.</p>
      <form class="h-addr" action="/my-address/" method="get" role="search">
        <label class="sr" for="stq">Look up an address</label>
        <input id="stq" name="q" type="search" placeholder="Enter a {e(NAME)} address..." autocomplete="street-address">
        <button type="submit">Look up</button>
      </form>
      <p class="h-addr-note">Live county coverage starts with <a href="/">{e(NAME)} ({e(SCOPE_PATH)})</a> and expands county by county using shared statewide datasets.</p>
      <div class="h-at-cities" aria-label="Live places in {e(STATE)}">
        <span class="h-at-clabel">Live places:</span>
        <a class="h-at-chip is-primary" href="/">{e(NAME)} ({e(SCOPE_PATH)})</a>
        {city_chips}
      </div>
    </div>

    <div class="h-at-map">
      <div class="h-at-mhd">
        <div>
          <span class="h-at-mkick">State Map · 67 Counties</span>
          <strong class="h-at-mtitle">{e(STATE)}</strong>
        </div>
        <div class="h-at-mrate">
          <b>1 county live</b>
          <span>{county["governments_count"]} local governments</span>
        </div>
      </div>
      <div class="h-at-mwrap">{_florida_svg(NAME, "/")}</div>
      <div class="h-at-mft">
        <span class="h-at-mhint">Active: <strong>{e(NAME)}</strong> ({e(SCOPE_PATH)})</span>
        <a href="/">Open {e(SCOPE_PATH)} →</a>
      </div>
    </div>
  </section>

  <section class="h-at-today" aria-label="{e(STATE)} overview">
    <div class="h-today">
      <a class="h-td" href="/"><span><b>1 county live</b><span>{e(NAME)} ({e(SCOPE_PATH)}) · {county["governments_count"]} governments</span></span></a>
      <a class="h-td" href="/compare#services"><span><b>{_money_short(county["budget_total"])} budgets</b><span>Adopted FY2027 totals in indexed {e(STATE)} governments</span></span></a>
      <a class="h-td" href="/public-money/tax-dollars"><span><b>{county["millage_min"]:.2f}–{county["millage_max"]:.2f} mills</b><span>2026 combined tax rate range across {e(NAME)}</span></span></a>
      <a class="h-td" href="/open-data"><span><b>4 statewide feeds</b><span>DOR, EDR, Auditor General &amp; FEMA cover all 67 counties</span></span></a>
    </div>
  </section>

  <section class="h-at-dirweek st-cols" aria-labelledby="stCounties">
    <div>
      <div class="h-at-sechd">
        <h2 id="stCounties">Indexed counties &amp; cities</h2>
        <span>Canonical <code>/state/county/city</code> paths</span>
      </div>
      <div class="h-at-ledger st-list">
        <a class="h-at-lrow is-alert" href="/">
          <span><small>County tier · {e(SCOPE_PATH)}</small><strong>{e(NAME)}, {e(STATE)}</strong>
          <span>Full coverage · {county["governments_count"]} governments · {_money_short(county["budget_total"])} budgets · {_money_short(county["debt_total"])} debt · {county["audit_findings"]} audit findings</span></span>
          <b>Open →<i>{e(SCOPE_PATH)}</i></b>
        </a>
        {city_rows}
      </div>
    </div>

    <div>
      <div class="h-at-sechd">
        <h2>Statewide public sources</h2>
        <span>One fetcher covers all 67 counties</span>
      </div>
      <div class="h-at-ledger st-list">
        {src_rows}
        <a class="h-at-lfoot" href="/downloads/places-directory.json">
          <span>Download the places directory dataset (JSON / CSV)</span>
          <b>Open data →</b>
        </a>
      </div>
    </div>
  </section>
</div>'''


def _city_zoom_svg(city_name):
    """Auto-generated zoomed GIS boundary SVG for one city from geo/basemap.json."""
    bm_path = os.path.join(ROOT, 'geo', 'basemap.json')
    if not os.path.exists(bm_path):
        return ''
    bm = json.load(open(bm_path))
    city_geom = (bm.get('cities') or {}).get(city_name)
    if not city_geom:
        return ''
    pts = []
    def collect(obj):
        if isinstance(obj, list) and obj and isinstance(obj[0], (int, float)):
            pts.append(obj)
        elif isinstance(obj, list):
            for x in obj:
                collect(x)
    collect(city_geom)
    if not pts:
        return ''
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    pad_x = max((max(xs) - min(xs)) * 0.42, 0.025)
    pad_y = max((max(ys) - min(ys)) * 0.42, 0.022)
    minx, maxx = min(xs) - pad_x, max(xs) + pad_x
    miny, maxy = min(ys) - pad_y, max(ys) + pad_y
    coslat = math.cos(math.radians((miny + maxy) / 2))
    W, H = 360.0, 230.0
    scale = min(W / ((maxx - minx) * coslat), H / (maxy - miny)) * 0.94
    ox = (W - (maxx - minx) * coslat * scale) / 2
    oy = (H - (maxy - miny) * scale) / 2

    def proj(p):
        return (round(ox + (p[0] - minx) * coslat * scale, 1), round(oy + (maxy - p[1]) * scale, 1))

    def to_path(geom, eps=1.4, min_box=6.0):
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

    county_d = to_path(bm.get('county', []), eps=1.8, min_box=4.0)
    siblings = []
    for other, ogeom in (bm.get('cities') or {}).items():
        if other == city_name:
            continue
        od = to_path(ogeom, eps=2.0, min_box=12.0)
        if od:
            siblings.append(f'<path class="at-sib" d="{od}"/>')
    city_d = to_path(city_geom, eps=1.2, min_box=4.0)
    return (
        f'<svg class="at-map-svg" viewBox="0 0 {int(W)} {int(H)}" role="img" aria-label="Municipal boundary map of {e(city_name)}">'
        f'<rect class="at-water" width="{int(W)}" height="{int(H)}" rx="10"/>'
        f'<path class="at-county" d="{county_d}" fill-rule="evenodd"/>'
        f'{"".join(siblings)}'
        f'<path class="at-city is-sel" d="{city_d}"/>'
        f'</svg>'
    )


def city_tier_card(gov):
    """Zoomed municipal GIS map + overlapping property tax-bill breakdown for a city government page."""
    if gov.get('kind') != 'city':
        return ''
    from place import NAME, SCOPE_PATH, city_scope_path
    from tax_page import build_data
    td = build_data()
    yr = td['years'][-1]
    idx = len(td['years']) - 1
    dist = next((d for d in td['districts'] if d['id'] == gov['short']), None)
    if not dist:
        return ''
    val = 200000
    total_m = dist['total'][idx]
    total_tax = total_m * val / 1000
    # Group overlapping taxing authorities into clear tiers: School, County, City, Regional
    slices = []
    for aid in dist['stack']:
        a = td['auth'].get(aid)
        if not a:
            continue
        m = a['m'][idx]
        if not m:
            continue
        g = a.get('g') or 'other'
        tier_lbl = 'City' if g == 'city' else 'Countywide' if g in ('county', 'school') else 'Regional'
        tone = 'city' if g == 'city' else 'school' if g == 'school' else 'county' if g == 'county' else 'other'
        slices.append({'name': a['n'], 'tier': tier_lbl, 'tone': tone, 'mills': m, 'amt': m * val / 1000, 'pct': (m / total_m * 100) if total_m else 0})
    slices.sort(key=lambda x: -x['mills'])

    seg_bar = ''.join(
        f'<span class="ct-seg is-{s["tone"]}" style="width:{s["pct"]:.2f}%" title="{e(s["name"])}: ${round(s["amt"]):,} ({s["pct"]:.0f}%)"></span>'
        for s in slices
    )
    rows_html = ''.join(
        f'<div class="ct-row{" is-city" if s["tone"] == "city" else ""}">'
        f'<span class="ct-dot is-{s["tone"]}" aria-hidden="true"></span>'
        f'<span class="ct-name"><b>{e(s["name"])}</b> <small>({e(s["tier"])})</small></span>'
        f'<span class="ct-amt">${round(s["amt"]):,} <small>({s["pct"]:.0f}%)</small></span></div>'
        for s in slices
    )
    zmap = _city_zoom_svg(gov['short'])
    route = city_scope_path(gov['slug'])
    return f'''<section class="ct-band" aria-labelledby="ctStackH">
  <div class="ct-stack">
    <div class="ct-hd">
      <div><span class="h-at-mkick">Tax Year {yr} · Overlapping Jurisdictions</span>
      <h2 id="ctStackH">Who gets a ${round(total_tax):,} tax bill in {e(gov["short"])}</h2></div>
      <span class="ct-mills">{total_m:.4f} mills · $200k home</span>
    </div>
    <p class="ct-lede">Every overlapping tier on one bill before exemptions: what goes to <b>{e(gov["short"])}</b> vs. {e(NAME)} and schools. <a href="/public-money/tax-dollars?area={e(gov["short"])}">Customize on tax calculator →</a></p>
    <div class="ct-bar" role="img" aria-label="Tax share breakdown">{seg_bar}</div>
    <div class="ct-rows">{rows_html}</div>
  </div>
  <div class="ct-map">
    <div class="ct-mhd"><span class="h-at-mkick">Municipal Boundary · GIS Layer</span><code>{e(route)}</code></div>
    <div class="h-at-mwrap">{zmap}</div>
    <div class="ct-mft"><span>Inside <a href="/">{e(NAME)} ({e(SCOPE_PATH)})</a></span><a href="/my-address">Look up an address →</a></div>
  </div>
</section>'''
