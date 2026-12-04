"""Amendment 3 (2026, HJR 1F) as data: the homestead exemption by tax year, the state's estimate of what each Bay County
government will collect less, and when each change starts. Voters approved it on Nov 3, 2026.

Used by the /public-money/amendment-3 page (site/amend_page.py) and published as datasets (page_datasets.py), so the
API, the Ask assistant and the apps read the same rows.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')

TAXWATCH = 'https://floridataxwatch.org/the-florida-taxpayers-guide-for-the-2026-constitutional-amendments/'
HJR = 'https://flsenate.gov/Session/Bill/2026F/1F/BillText/Filed/PDF'
REC = 'https://edr.state.fl.us/Content/conferences/revenueimpact/archives/2026F/_pdf/impact0710.pdf'
DOR_CPI = 'https://www.floridarevenue.com/property/Documents/cpi_homestead_exemption.pdf'
RESULT_URL = 'https://www.wusf.org/politics-issues/2026-11-03/florida-2026-election-results-voters-approve-amendment-3-property-tax-reduction'
WIKI = 'https://en.wikipedia.org/wiki/2026_Florida_Amendment_3'
NO_SESSION = 'https://news.wfsu.org/state-news/2026-12-02/desantis-says-he-wont-call-a-special-session-to-implement-floridas-property-tax-cut'
SENATE = 'https://www.flsenate.gov/PublishedContent/Offices/President/6_2_26_Senate_Passes_Historic_Property_Tax_Cut_for_Florida_Homeowners.pdf'
REWRITE = 'https://www.wctv.tv/2026/08/14/voters-see-new-modified-ballot-language-amendment-3-ahead-general-election/'

# Statewide result (Florida Division of Elections, unofficial election-night totals as reported)
STATE = {'yes': 4922977, 'no': 3020085, 'yes_pct': 61.98, 'needed_pct': 60}
BAY_CONTEST = 60470  # Supervisor of Elections contest id, Nov 3, 2026 general


def bay_result():
    """Bay County's own count of Amendment 3, from the election-results data (Supervisor of Elections)."""
    r = json.load(open(os.path.join(DATA, 'elections', 'results.json')))
    for e in r['elections']:
        for c in e.get('contests') or []:
            if c.get('contest_id') == BAY_CONTEST:
                ch = {x['choice']: x for x in c['choices']}
                return {'yes': ch['Yes']['votes'], 'no': ch['No']['votes'], 'yes_pct': ch['Yes']['pct'], 'source_url': e.get('source_url')}
    return None


def exemption_schedule():
    """The homestead exemption and assessment caps by tax year. A tax year's bills are mailed that November."""
    from tax_page import SECOND_HX
    old = 'Before Amendment 3: $25,000 off all taxes, plus a second amount off non-school taxes on value above $50,000'
    rows = []
    for y in (2025, 2026):
        rows.append({'tax_year': y, 'bills_mailed': f'November {y}', 'fiscal_year': f'FY{y + 1}', 'rules': 'Before Amendment 3',
                     'school_exempt': 25000, 'non_school_exempt': 25000 + SECOND_HX[y], 'new_resident_non_school_exempt': 25000 + SECOND_HX[y],
                     'non_homestead_cap_pct': 10, 'homestead_cap_pct': 3, 'estimate': False,
                     'note': f'{old} (${SECOND_HX[y]:,} in {y}, adjusted for inflation by the state).', 'source_url': DOR_CPI})
    rows.append({'tax_year': 2027, 'bills_mailed': 'November 2027', 'fiscal_year': 'FY2028', 'rules': 'Amendment 3',
                 'school_exempt': 25000, 'non_school_exempt': 150000, 'new_resident_non_school_exempt': 50000,
                 'non_homestead_cap_pct': 5, 'homestead_cap_pct': 3, 'estimate': False,
                 'note': 'First year of Amendment 3. Homeowners who were not Florida residents on Dec 31, 2026 get $50,000 off non-school taxes until their fifth year with the exemption. The 5% cap applies to non-school taxes only.',
                 'source_url': TAXWATCH})
    rows.append({'tax_year': 2028, 'bills_mailed': 'November 2028', 'fiscal_year': 'FY2029', 'rules': 'Amendment 3',
                 'school_exempt': 25000, 'non_school_exempt': 250000, 'new_resident_non_school_exempt': 51220,
                 'non_homestead_cap_pct': 5, 'homestead_cap_pct': 3, 'estimate': True,
                 'note': "The $50,000 for newer residents rises with inflation from 2028; $51,220 is the state's estimate, and the state sets the real amount early in 2028.",
                 'source_url': REC})
    rows.append({'tax_year': 2029, 'bills_mailed': 'November 2029', 'fiscal_year': 'FY2030', 'rules': 'Amendment 3',
                 'school_exempt': 25000, 'non_school_exempt': None, 'new_resident_non_school_exempt': None,
                 'non_homestead_cap_pct': 5, 'homestead_cap_pct': 3, 'estimate': True,
                 'note': '$250,000 plus inflation from 2029 on (only when prices rise). The state publishes the amount each year.',
                 'source_url': TAXWATCH})
    return rows


# REC row name -> government id (None: the special districts, which have no government page)
REC_GOV = {'Bay County': 'county', 'Panama City': 'pc', 'Lynn Haven': 'lh', 'Callaway': 'cw', 'Springfield': 'sp',
           'Mexico Beach': 'mb', 'Parker': 'parker', 'Panama City Beach': 'pcb', 'All ISDs in Bay': None}


def budget_impact():
    """The state's estimate of property tax each Bay County government will collect less, by fiscal year."""
    from amend_page import amend_data, REC_MAP
    a = amend_data()
    levy = {g['n']: g['levy'] for g in a['govs']}
    rec = json.load(open(os.path.join(DATA, 'amendment3', 'rec_bay.json')))
    rows = []
    for r in rec['bay']:
        name = REC_MAP[r['name']][0]
        for fy, v in r['impact'].items():
            if fy == 'FY2027':
                continue  # no effect: Amendment 3 starts with the 2027 tax roll (FY2028)
            rows.append({'government': name, 'gov_id': REC_GOV[r['name']], 'fiscal_year': fy, 'tax_roll_year': int(fy[2:]) - 1,
                         'revenue_change': v, 'fy2026_levy': levy.get(name) or 0,
                         'share_of_fy2026_levy': round(-v / levy[name], 4) if levy.get(name) else None,
                         'estimate_by': 'Florida Revenue Estimating Conference (July 10, 2026), at today\'s tax rates', 'source_url': rec['source_url']})
    for fy, v in rec['statewide'].items():
        rows.append({'government': 'All local governments in Florida', 'gov_id': None, 'fiscal_year': fy, 'tax_roll_year': int(fy[2:]) - 1,
                     'revenue_change': v, 'fy2026_levy': None, 'share_of_fy2026_levy': None,
                     'estimate_by': 'Florida Revenue Estimating Conference (July 10, 2026), at today\'s tax rates', 'source_url': rec['source_url']})
    return rows


def timeline():
    """When each part of Amendment 3 happened or starts. status: done or upcoming (as of the build date)."""
    import datetime
    bay = bay_result() or {}
    today = datetime.date.today().isoformat()
    T = [
        ('2026-06-02', 'June 2, 2026', 'The Legislature puts it on the ballot',
         'Lawmakers passed HJR 1F in a special session (June 1 to 3), sending the property tax amendment to the November ballot.', SENATE),
        ('2026-07-10', 'July 10, 2026', 'The state estimates the cost',
         "The state's Revenue Estimating Conference estimated local governments statewide will collect $4.9 billion less in FY2028 and $8.7 billion less in FY2029.", REC),
        ('2026-08-14', 'August 2026', 'Ballot wording rewritten',
         'A Leon County judge ruled the first ballot summary misleading; voters saw revised wording.', REWRITE),
        ('2026-11-03', 'November 3, 2026', 'Voters approve it',
         f"{STATE['yes_pct']}% yes statewide ({STATE['yes']:,} yes, {STATE['no']:,} no); it needed {STATE['needed_pct']}%."
         + (f" In Bay County, {bay['yes_pct']}% voted yes ({bay['yes']:,} yes, {bay['no']:,} no)." if bay else ''), RESULT_URL),
        ('2026-11-01', 'November 2026', '2026 tax bills go out unchanged',
         'Bills mailed in November 2026 (tax year 2026, FY2027) use the old exemptions.', TAXWATCH),
        ('2026-12-02', 'December 2, 2026', 'No special session',
         "Gov. DeSantis said he won't call a special session before January 1. Legislative leaders plan to write the law that carries it out in the regular session.", NO_SESSION),
        ('2027-01-01', 'January 1, 2027', 'It takes effect',
         'The homestead exemption for county, city and special-district taxes becomes $150,000 (school taxes keep $25,000). Newer residents get $50,000. The yearly cap on assessed value growth for other property drops from 10% to 5% for non-school taxes.', HJR),
        ('2027-03-02', 'March 2, 2027', 'Legislature meets',
         'The regular session starts. Lawmakers are expected to pass the rules that carry out Amendment 3, including how cities and counties could exempt homesteads completely.', NO_SESSION),
        ('2027-08-01', 'August 2027', 'TRIM notices',
         "Property owners' proposed tax notices (TRIM) show the new exemption and the rates each government proposes for FY2028.", TAXWATCH),
        ('2027-11-01', 'November 2027', 'First tax bills with the new exemption',
         'Tax year 2027 bills (FY2028) are the first ones Amendment 3 lowers.', TAXWATCH),
        ('2028-01-01', 'January 1, 2028', 'Exemption rises to $250,000',
         'For county, city and special-district taxes. The $50,000 for newer residents starts rising with inflation.', HJR),
        ('2029-01-01', 'January 1, 2029', 'Exemption grows with inflation',
         'The $250,000 is adjusted each year for inflation, only when prices rise.', HJR),
        ('2030-01-01', 'January 1, 2030', 'Local option for newer residents',
         'A county, city or school board can shorten the five-year wait for newer residents by a two-thirds vote, citing a critical local need.', HJR),
    ]
    T.sort(key=lambda t: t[0])
    return [{'date': d, 'when': w, 'event': ev, 'detail': det, 'status': 'done' if d <= today else 'upcoming', 'source_url': u}
            for d, w, ev, det, u in T]


DATASETS = [
    ('homestead-exemption-schedule', 'Homestead exemption by tax year',
     "The homestead exemption and assessment caps for each tax year, before and after Amendment 3 (approved Nov 3, 2026): dollars of assessed value "
     "taken off school taxes (school_exempt) and off county, city and special-district taxes (non_school_exempt), the non-school amount for "
     "homeowners who were not Florida residents on Dec 31, 2026 (new_resident_non_school_exempt, until their fifth year), and the yearly cap on "
     "assessed value growth for homesteads (homestead_cap_pct, Save Our Homes) and for other property (non_homestead_cap_pct, non-school taxes). "
     "A tax year's bills are mailed that November and pay for the next fiscal year. estimate is true where the amount depends on inflation; blank "
     "amounts aren't set yet.", exemption_schedule),
    ('amendment-3-budget-impact', 'Amendment 3: what local governments will collect less',
     "The Florida Revenue Estimating Conference's estimate (July 10, 2026) of the property tax each Bay County government will no longer collect "
     "because of Amendment 3, by fiscal year (FY2028 = the 2027 tax roll, the first one affected), at today's tax rates. revenue_change is negative "
     "for a loss. fy2026_levy is what the government levied in FY2026, for scale. Bay County includes the county fire and mosquito control taxes; "
     "school taxes aren't affected. Rows with government 'All local governments in Florida' are the statewide total.", budget_impact),
    ('amendment-3-timeline', 'Amendment 3: when each change starts',
     "Dates for Amendment 3, from the Legislature putting it on the ballot through the vote (with the statewide and Bay County results), the date it "
     "takes effect, the first tax bills it lowers and the later steps in 2028 to 2030. status is done or upcoming as of the site's last build.", timeline),
]
