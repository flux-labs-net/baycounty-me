"""The site menu: one list that the header, the page picker on the corrections form, link previews and the
site-menu dataset (database + /api/v1/datasets/site-menu) all read.

Five sections named for what people come for (Living here, Your money, Your government, Elections in season, Get
involved), each with a 'start here' page, plus 'About & data' for the footer. Government names come from place.json, so another place gets its own menu
from its own config.
"""
import os
from datetime import date, timedelta
from place import PLACE, OFFICIALS, governments

ROOT = os.path.dirname(os.path.abspath(__file__))
# Checkbook and budget tracker: hidden until a government sends its registers (Jeremy, 2026-10-25). The pages aren't
# built or linked, but the datasets, /api/v1/checkbook, /api/v1/budget-actual and publishing from /finance keep working.
OPEN_BOOKS_PUBLIC = False
ELECTIONS_READY = os.path.exists(os.path.join(ROOT, '..', 'data', 'elections', 'candidates_2026.json'))


def _i(label, href, desc=''):
    return {'label': label, 'href': href, 'desc': desc}


# Elections get their own menu section from summer to the end of the month after the general election; the rest of the
# year the election pages sit in "Your government" (Jeremy picked menu option A, 2026-10-28).
ELECTION_DAY = date(2026, 11, 3)


def election_season(today=None):
    today = today or date.today()
    return ELECTION_DAY - timedelta(days=150) <= today <= ELECTION_DAY + timedelta(days=27)


def menu(today=None):
    """Five sections named for what people come for, plus 'About & data' (footer, search dialog and the end of the
    phone menu; never a header drop-down)."""
    govs = governments()
    elections = [
        *([_i('2026 Elections', '/elections', "Who's running, their platforms and money")] if ELECTIONS_READY else []),
        _i('Where and when to vote', '/elections/voting', 'Dates, polling places and your ballot'),
        *([_i('Election night results', '/elections/live', 'The live count, every race')] if ELECTION_DAY <= date.today() <= ELECTION_DAY + timedelta(days=17) else []),
        _i('Election results', '/elections/results', 'Every contest since 2016'),
        _i('Past elections', '/elections/past', 'Every local race since 2016 and its money'),
    ]
    season = election_season(today)
    sections = [
        {'label': 'Living here', 'question': 'Day-to-day in the county',
         'start': _i('My address', '/my-address', 'Your tax bill, schools, flood & evac zones, trash day and who represents you'),
         'groups': [
             {'group': 'Safety & essentials', 'items': [
                 _i('Emergencies & alerts', '/emergency', 'Warnings, evacuation zones, shelters, boil-water notices'),
                 _i('Public schools', '/schools', 'Your zoned schools, calendar, grades and spending'),
                 _i('Police, fire & Sheriff', '/public-safety', 'Who covers your town, crimes reported, budgets'),
                 _i('Hurricane prep', '/hurricane-prep', 'Sandbags, generators, disaster help'),
                 _i('Utilities & trash day', '/utilities', 'Who provides what, and your pickup day'),
             ]},
             {'group': 'Growth & economy', 'items': [
                 _i('Building & development', '/development', 'New homes permitted and projects in review'),
                 _i('Road projects', '/roads', 'State road work, costs and the five-year plan'),
                 _i('New businesses', '/new-businesses', 'Companies filed in Bay County, month by month'),
                 _i('Government jobs', '/jobs', 'Open jobs at every local government'),
                 _i('Military and the bases', '/military', 'Base news and federal contracts to local firms'),
             ]},
             {'group': 'Community & outdoors', 'items': [
                 _i('Events', '/events', "What's happening around the county"),
                 _i('Restaurant inspections', '/restaurants', 'Every inspection, warning and closure'),
                 _i('Beaches', '/beaches', "Today's flag, rip currents, water quality, access"),
                 _i('Parks', '/parks', 'Parks, boat ramps, trails and sign-ups'),
             ]},
         ]},
        {'label': 'Your money', 'question': 'What you pay, where it goes',
         'start': _i('Your tax bill', '/public-money/tax-dollars', 'Who gets each dollar of your property tax, for any area'),
         'groups': [
             {'group': 'Taxes & benchmarks', 'items': [
                 _i('Compare governments', '/compare', 'Budgets, taxes, debt and audits per resident'),
                 _i('Exemptions', '/public-money/exemptions', 'Homestead, veterans, seniors and more'),
                 _i('Fees & bills', '/public-money/fees-and-bills', 'Tax-bill fees, water and garbage'),
                 _i('Tourist tax', '/public-money/tourist-tax', 'The 5% bed tax visitors pay'),
                 _i('Amendment 3', '/public-money/amendment-3', 'The new homestead exemption, and when it starts'),
             ]},
             {'group': 'Contracts & votes', 'items': [
                 _i('Contracts', '/public-money/contracts', 'Who wins them, and how'),
                 _i('Vendors', '/public-money/vendors', 'Every company paid, with contracts and votes'),
                 _i('How they voted', '/public-money/votes', 'Every recorded vote on money decisions'),
                 _i('Accountability console', '/public-money/accountability', 'Big projects from approval to close'),
             ]},
             {'group': 'Budgets & funds', 'items': [
                 _i('Budgets by year', '/public-money/budget-compare', 'Compare any two years, line by line'),
                 *([_i('Budget tracker', '/public-money/budget-tracker', 'Spending against the budget, month by month'),
                    _i('Checkbook', '/public-money/checkbook', 'Every payment, from the government\'s own books')] if OPEN_BOOKS_PUBLIC else []),
                 _i('Sales tax projects', '/public-money/sales-tax-projects', 'Half-cent projects: promised vs built'),
                 _i('CRA spending', '/public-money/cra-spending', 'What redevelopment agencies paid for'),
                 _i('CRA tax increment', '/public-money/cra-tax-increment', 'Property tax paid to the CRAs, by year'),
                 _i('Hurricane Michael', '/public-money/hurricane-michael', 'FEMA, HUD and state recovery money'),
             ]},
         ]},
        {'label': 'Your government', 'question': 'Who runs things, and their ties',
         'start': _i(OFFICIALS['label'], OFFICIALS['href'], OFFICIALS['desc']),
         'groups': [
             {'group': 'Governments', 'items': [
                 _i('All governments', '/governments', 'Every local government at a glance'),
                 *[_i(g['short'], f"/governments/{g['slug']}") for g in govs],
             ]},
             {'group': 'Money & influence', 'items': [
                 _i('Connections network', '/connections', 'Who governments paid, and who gave to officials'),
                 _i('Campaign gifts', '/connections/campaign-gifts', 'Who funds campaigns, and donors with contracts'),
                 _i('Where records overlap', '/connections/overlaps', 'Votes naming donors, agendas, bids and more'),
                 _i('Business ties', '/connections/business-ties', "Officials' and candidates' businesses"),
                 _i('Shared owners', '/connections/shared-owners', 'Companies with a shared owner giving to one candidate'),
                 _i('Nonprofits', '/connections/nonprofits', 'Public money, and officials on their boards'),
                 _i('Chambers of commerce', '/chambers', 'Boards, events and public money'),
             ]},
             *([] if season else [{'group': 'Elections', 'items': elections}]),
         ]},
        *([{'label': 'Elections', 'question': f"{ELECTION_DAY.strftime('%b')} {ELECTION_DAY.day}: who's running and where to vote", 'season': True,
            'start': elections[0], 'groups': [{'group': 'Elections', 'items': elections[1:]}]}] if season else []),
        {'label': 'Get involved', 'question': 'Show up, ask, help',
         'start': _i('Meetings', '/meetings', 'When every board meets, with agendas'),
         'groups': [
             {'group': 'Stay informed', 'items': [
                 _i('Email alerts', '/alerts', 'Weekly updates for your government'),
                 _i('This week', '/this-week', 'The weekly email: events, votes, contracts'),
                 _i('Public notices', '/notices', 'Bids, hearings and meetings'),
             ]},
             {'group': 'Take action', 'items': [
                 _i('Request a record', '/records-request', 'Write a public records request'),
                 _i('Letters to officials', '/correspondence', 'What we asked, and what they said'),
                 _i('Volunteer', '/volunteer', 'Open needs from local nonprofits'),
             ]},
         ]},
        {'label': 'About & data', 'question': 'Sources, downloads and help', 'footer': True,
         'groups': [{'group': 'About & data', 'items': [
             _i('Glossary', '/glossary', 'Government money, explained simply'),
             _i('Open data', '/open-data', 'Download every dataset'),
             _i('API', '/developers', 'Connect apps and AI assistants'),
             _i('Realtor console', '/realtor', 'Branded address reports for agents'),
             _i("What's new", '/updates', 'New pages, data and corrections'),
             _i('Data sources', '/data-sources', 'Every source, link and process'),
             _i('About', '/about', 'Sources, method and corrections'),
         ]}]},
    ]
    return sections


def links(m):
    """Every link in one section: its start page first, then its groups."""
    return ([m['start']] if m.get('start') else []) + [i for g in m.get('groups', []) for i in g['items']]


def site_menu_rows():
    """Rows for the site-menu dataset: one per menu link, English and Spanish, keyed by place."""
    from es_pages import ES_MENU
    rows = []
    for lang, sections in (('en', menu()), ('es', ES_MENU)):
        for si, m in enumerate(sections, 1):
            if m.get('href'):
                rows.append({'place_id': PLACE['id'], 'lang': lang, 'section': m['label'], 'section_order': si, 'question': None,
                             'item_group': None, 'item_order': 0, 'label': m['label'], 'href': m['href'], 'description': None, 'start_here': False})
                continue
            n = 0
            if m.get('start'):
                s = m['start']
                rows.append({'place_id': PLACE['id'], 'lang': lang, 'section': m['label'], 'section_order': si, 'question': m.get('question'),
                             'item_group': None, 'item_order': n, 'label': s['label'], 'href': s['href'], 'description': s['desc'] or None, 'start_here': True})
            for g in m['groups']:
                for i in g['items']:
                    n += 1
                    rows.append({'place_id': PLACE['id'], 'lang': lang, 'section': m['label'], 'section_order': si, 'question': m.get('question'),
                                 'item_group': g['group'], 'item_order': n, 'label': i['label'], 'href': i['href'], 'description': i.get('desc') or None, 'start_here': False})
    return rows
