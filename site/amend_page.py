"""'Amendment 3 passed: what changes and when' page for baycounty.me.

Neutral explainer. Voters approved Amendment 3 on Nov 3, 2026. Uses the state Revenue Estimating Conference's
parcel-level estimate (data/amendment3/rec_bay.json), the tax-page dataset for rates and levies, and the
homestead-exemption-schedule and amendment-3-timeline datasets (site/amendment3_data.py).
"""
import html, json, os
from tax_page import build_data, YEARS, LV
import amendment3_data as A3D

HERE = os.path.dirname(os.path.abspath(__file__))
A3 = os.path.join(HERE, '..', 'data', 'amendment3')

REC_URL = 'https://edr.state.fl.us/Content/conferences/revenueimpact/archives/2026F/_pdf/impact0710.pdf'
SRC = {
    'rec': ('Florida Revenue Estimating Conference, CS/HJR 1F impact (adopted July 10, 2026)', REC_URL),
    'county': ('Bay County: Understanding Amendment 3', 'https://www.baycountyfl.gov/829/Understanding-Amendment-3'),
    'vcpa': ('Volusia County Property Appraiser: Proposed 2026 Property Tax Amendment 3', 'https://paproapp.vcgov.org/info/amendment3'),
    'fac': ('Florida Association of Counties: Property Tax Reform Summary (June 2026)', 'https://www.fl-counties.com/wp-content/uploads/2026/06/Property-Tax-Reform-Summary-.pdf'),
    'phoenix': ('Florida Phoenix voter guide: Amendment 3', 'https://floridaphoenix.com/voter-guides/ballot-measures/2026-amendment-3/'),
    'ruling': ('WFLX: Judge orders rewrite of Amendment 3 ballot language (Aug 4, 2026)', 'https://www.wflx.com/2026/08/04/florida-judge-orders-rewrite-amendment-3-ballot-language-calling-it-biased-misleading/'),
    'rewrite': ('WCTV: Voters to see modified ballot language for Amendment 3 (Aug 14, 2026)', 'https://www.wctv.tv/2026/08/14/voters-see-new-modified-ballot-language-amendment-3-ahead-general-election/'),
    'realtors': ('WGCU: Realtors back Amendment 3 (Sept 9, 2026)', 'https://www.wgcu.org/elections/2026-09-09/realtors-back-florida-amendment-3-property-tax-cut-measure'),
    'desantis': ('CBS12: DeSantis defends Amendment 3 (Sept 24, 2026)', 'https://cbs12.com/news/local/florida-governor-ron-desantis-defends-amendment-3-property-tax-change-amid-local-government-concerns-over-tax-revenue-service-cuts-new-fees-tax-shifts-november-3-election-ballot-issue'),
    'renters': ('WFLX: Expansion could shift tax burden to renters, critics warn (June 15, 2026)', 'https://www.wflx.com/2026/06/15/florida-homestead-exemption-expansion-could-shift-tax-burden-renters-critics-warn/'),
    'wjhg_oct': ('WJHG: Amendment 3 raises concerns among Bay County leaders (Oct 2, 2026)', 'https://www.wjhg.com/2026/10/03/amendment-3-raises-concerns-among-bay-county-leaders-ahead-november-vote/'),
    'wjhg_sep': ('WJHG: Bay County leaders weigh $36 million hit (Sept 15, 2026)', 'https://www.wjhg.com/2026/09/16/bay-county-leaders-weigh-36-million-hit-if-amendment-3-passes/'),
    'wjhg_lh': ('WJHG: Amendment could save homeowners money but strain budgets (July 29, 2026)', 'https://www.wjhg.com/2026/07/30/proposed-property-tax-amendment-could-save-homeowners-money-strain-governments-budgets/'),
    'cpi': ('Florida Department of Revenue: Additional homestead exemption adjustment', 'https://www.floridarevenue.com/property/Documents/cpi_homestead_exemption.pdf'),
    'result': ('WUSF: Florida voters approve Amendment 3 (Nov 3, 2026)', A3D.RESULT_URL),
    'taxwatch': ("Florida TaxWatch: Taxpayer's guide to the 2026 amendments", A3D.TAXWATCH),
    'hjr': ('Florida House: HJR 1F (2026F) text', A3D.HJR),
    'session': ("WFSU: DeSantis won't call a special session to carry out the property tax cut (Dec 2, 2026)", A3D.NO_SESSION),
    'framework': ("Tallahassee Reports: DeSantis touts property tax 'framework' (Dec 3, 2026)", 'https://tallahasseereports.com/2026/12/03/desantis-touts-property-tax-framework-but-backs-off-special-session/'),
}

# REC row name -> (display name, FY2026 levy authority ids, budget id for general fund)
REC_MAP = {
    'Bay County': ('Bay County Commission (incl. fire and mosquito control)', ['bay_county_general', 'county_fire_mstu', 'county_mosquito_control'], 'bay_county'),
    'Panama City': ('City of Panama City', ['city_panama_city'], 'panama_city'),
    'Lynn Haven': ('City of Lynn Haven', ['city_lynn_haven'], 'lynn_haven'),
    'Callaway': ('City of Callaway', ['city_callaway'], 'callaway'),
    'Springfield': ('City of Springfield', ['city_springfield'], 'springfield'),
    'Mexico Beach': ('City of Mexico Beach', ['city_mexico_beach'], 'mexico_beach'),
    'Parker': ('City of Parker', ['city_parker'], 'parker'),
    'All ISDs in Bay': ('Special districts (water management, beach mosquito)', ['nwfwmd', 'beach_mosquito'], None),
    'Panama City Beach': ('City of Panama City Beach', [], 'panama_city_beach'),
}


def amend_data():
    """Amendment 3 calculator data (also published for the app)."""
    td = build_data()
    rec = json.load(open(os.path.join(A3, 'rec_bay.json')))
    gov_gf = {g['id']: g['gf'] for g in td['govs']}
    L = len(YEARS) - 1
    govs = []
    for r in rec['bay']:
        name, ids, bid = REC_MAP[r['name']]
        levy = sum(td['auth'][a]['lv'][LV] or 0 for a in ids)
        govs.append({'n': name, 'levy': levy, 'gf': gov_gf.get(bid) if bid else None,
                     'imp': [-r['impact'][k] for k in ('FY2028', 'FY2029', 'FY2030', 'FY2031', 'FY2032')]})
    govs.sort(key=lambda g: -g['imp'][1])
    data = {'districts': td['districts'], 'auth': td['auth'], 'groups': td['groups'], 'second': td['second'][L], 'govs': govs,
            'state': [-v for v in rec['statewide'].values()],
            # Election day, so the app can show the ballot reminder only until the vote.
            'vote': json.load(open(os.path.join(os.path.dirname(A3), 'elections', 'candidates_2026.json')))['election_date']}
    return data


def amend_page(out_dir):
    data = amend_data()
    govs = data['govs']
    js = open(os.path.join(HERE, 'amend.js')).read().replace('__A3__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    open(os.path.join(out_dir, 'assets', 'amend.js'), 'w').write(js)

    bay29 = sum(g['imp'][1] for g in govs)
    cty = next(g for g in govs if g['n'].startswith('Bay County'))
    lh = next(g for g in govs if 'Lynn Haven' in g['n'])

    def T(tid, text):
        return f'<span class="term" data-term="{tid}">{text}</span>'

    def S(k, text='Source'):
        t, u = SRC[k]
        return f'<a class="src" href="{u}" target="_blank" rel="noopener" title="{t}">{text}</a>'

    srcs = ''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{t}</a></li>' for t, u in SRC.values())
    e = lambda x: html.escape(str(x))
    bay = A3D.bay_result() or {}
    st = A3D.STATE
    sched = A3D.exemption_schedule()
    money = lambda v: f'${v:,.0f}' if v is not None else 'Set each year'
    srows = ''.join(f"""<tr{' class="hl"' if r['tax_year'] == 2027 else ''}><th scope="row">{r['tax_year']}<span class="muted small"> · bills {e(r['bills_mailed'].split()[0][:3])} {r['tax_year']}</span></th>
      <td class="num">{money(r['school_exempt'])}</td><td class="num">{money(r['non_school_exempt']) if r['non_school_exempt'] else '$250,000 + inflation'}</td>
      <td class="num">{(('about ' if r['estimate'] else '') + money(r['new_resident_non_school_exempt'])) if r['new_resident_non_school_exempt'] else '$50,000 + inflation'}</td>
      <td class="num">{r['non_homestead_cap_pct']}%</td></tr>""" for r in sched)
    tl = A3D.timeline()
    trows = ''.join(f"""<li class="tl-{r['status']}"><span class="tl-when">{e(r['when'])}</span><span class="tl-what"><b>{e(r['event'])}.</b> {e(r['detail'])} <a class="src" href="{e(r['source_url'])}" target="_blank" rel="noopener">Source</a></span></li>""" for r in tl)
    return f'''<div class="page tax amend">
  <header class="tx-top">
    <div class="tx-brand">
      <span class="eyebrow">Public Money · Amendment 3</span>
      <h1>Amendment 3 passed: what changes in Bay County, and when</h1>
      <p class="lede">Florida voters approved Amendment 3 on November 3, 2026. It raises the homestead exemption on county, city and special-district taxes starting January 1, 2027. <b>Tax bills mailed in November 2026 don't change.</b> The first bills it lowers are the ones mailed in November 2027.</p>
      <p class="neutral">BayCounty.me takes no position on Amendment 3. What each side argued before the vote is summarized below, with sources.</p>
    </div>
    <div class="stamp"><button type="button" id="pdf" class="pdf-btn"><svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2v8m0 0l-3-3m3 3l3-3M3 12v2h10v-2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>Export PDF</button><span>Updated Dec 4, 2026</span></div>
  </header>

  <div class="kpis">
    <div class="kpi"><span class="eyebrow">Statewide</span><span class="v">{st['yes_pct']}% yes</span><span class="s">{st['yes']:,} yes, {st['no']:,} no; it needed {st['needed_pct']}%. {S('result')}</span></div>
    {f"""<div class="kpi"><span class="eyebrow">Bay County</span><span class="v">{bay['yes_pct']}% yes</span><span class="s">{bay['yes']:,} yes, {bay['no']:,} no. <a href="/elections/results">Results →</a></span></div>""" if bay else ''}
    <div class="kpi"><span class="eyebrow">Homestead exemption, non-school taxes</span><span class="v">$150,000</span><span class="s">from Jan 1, 2027 (about $51,000 now); $250,000 from Jan 1, 2028</span></div>
    <div class="kpi"><span class="eyebrow">Bay County governments</span><span class="v">−${bay29/1e6:,.1f}M</span><span class="s">state estimate of property tax they'll collect less in FY2029, the first full year</span></div>
  </div>

  <section class="explain" aria-labelledby="what-h">
    <div class="ex-txt">
      <span class="eyebrow">The simple version</span>
      <h2 id="what-h">What Amendment 3 changes</h2>
      <ol class="ex-steps">
        <li><b>A much bigger discount for homeowners.</b> Today a {T('homestead', 'homestead')} gets about $51,000 knocked off its value for city, county and special-district taxes. That becomes <b>$150,000 on January 1, 2027</b> and <b>$250,000 on January 1, 2028</b>, then grows with inflation from 2029.</li>
        <li><b>School taxes don't change.</b> Homeowners still get only the first $25,000 off for school taxes, so almost everyone keeps paying those.</li>
        <li><b>New Floridians wait.</b> People who weren't Florida residents on December 31, 2026 get a $50,000 discount for their first four years with a homestead, then the bigger one in year five.</li>
        <li><b>Slower growth for everyone else.</b> For rentals, businesses, second homes and land, the yearly limit on how fast the taxed value can rise drops from 10% to 5% starting in 2027 (not for school taxes).</li>
        <li><b>Limits on what property tax can pay for.</b> Cities and counties can spend it only on listed things such as public safety, schools, infrastructure, natural resources, debt and pensions, and running government.</li>
      </ol>
      <p class="muted">The Legislature still has to write the law that carries it out, including how cities and counties could go further and exempt homesteads completely. It plans to do that in the session that starts March 2, 2027. {S('hjr', 'Amendment text')} · {S('taxwatch', 'Taxpayer guide')} · {S('session', 'No special session')}</p>
    </div>
  </section>

  <section class="tx-sec" id="schedule" aria-labelledby="sch-h">
    <div class="sec-hd"><h2 id="sch-h">The homestead exemption, year by year</h2><span class="muted">Assessed value taken off before tax is figured</span></div>
    <div class="tablewrap"><table class="tx-table" id="schedTable"><thead><tr><th scope="col">Tax year</th><th scope="col" class="num">School taxes</th><th scope="col" class="num">County, city and districts</th><th scope="col" class="num">Newer residents*</th><th scope="col" class="num">Cap on other property</th></tr></thead><tbody>{srows}</tbody></table></div>
    <p class="note">A tax year's bills are mailed that November and pay for the next fiscal year (2027 bills fund FY2028). Before 2027 the non-school amount is $25,000 plus a second, inflation-adjusted amount on value above $50,000 ({S('cpi', 'state figures')}). *Homeowners who weren't Florida residents on Dec 31, 2026, until their fifth year with the exemption; school taxes are the same $25,000. The 2028 figure for newer residents is the state's estimate. Homesteads still can't rise more than 3% a year in assessed value (Save Our Homes), which Amendment 3 doesn't change.</p>
  </section>

  <section class="tx-sec" id="when" aria-labelledby="when-h">
    <div class="sec-hd"><h2 id="when-h">When each change happens</h2></div>
    <ol class="a3-tl">{trows}</ol>
  </section>

  <section class="tx-sec" id="calc" aria-labelledby="calc-h">
    <div class="sec-hd"><h2 id="calc-h">Your bill: 2026, 2027 and 2028</h2><span class="muted">Uses today's tax rates for every column</span></div>
    <div class="calc">
      <form class="calc-in" onsubmit="return false">
        <label class="fld"><span>Where is the property?</span><select id="cDist"></select></label>
        <label class="fld"><span>{T('assessed-value', 'Assessed value')}</span>
          <span class="money"><span aria-hidden="true">$</span><input id="cVal" type="text" inputmode="numeric" enterkeyhint="done" autocomplete="off" value="250,000"></span>
          <small class="muted">On your TRIM notice or the Property Appraiser's site.</small></label>
        <fieldset class="seg-ctl"><legend>This property is</legend>
          <label><input type="radio" name="kind" value="home" checked> My homestead, and I lived in Florida before 2027</label>
          <label><input type="radio" name="kind" value="new"> My homestead, but I moved to Florida in 2027 or later</label>
          <label><input type="radio" name="kind" value="non"> A rental, second home, business or land</label>
        </fieldset>
      </form>
      <div class="calc-out" aria-live="polite">
        <div class="cmp" id="cmp"></div>
        <p class="note" id="cmpNote"></p>
      </div>
    </div>
    <div class="tablewrap"><table class="tx-table" id="cmpTable"></table></div>
    <p class="note">This is a simple estimate. It holds every tax rate at today's level and your value where it is now. In reality, values change, local governments set new rates each year (the FY2028 rates are set in September 2027), and other exemptions (seniors, veterans, disability) and non-ad valorem fees aren't included. <a href="/public-money/tax-dollars">2026 bill calculator →</a></p>
  </section>

  <section class="tx-sec" aria-labelledby="bud-h">
    <div class="sec-hd"><h2 id="bud-h">What it means for local budgets</h2><span class="muted">State estimate of property tax each government will no longer collect</span></div>
    <p class="note">The state's {T('rec', 'Revenue Estimating Conference')} ran every Bay County property through the new rules. At today's tax rates, it estimates local governments here will collect <b>${bay29/1e6:,.1f}M less</b> in FY2029, the first full year, and less in FY2028 as the $150,000 exemption starts. That money stays with property owners instead. Schools lose nothing, because school taxes aren't covered. Each government decides in summer 2027 whether to cut, raise its rate or find other money for FY2028. {S('rec')}</p>
    <div class="hbars" id="lossBars"></div>
    <details class="tbl-toggle" open><summary>Year by year</summary><div class="tablewrap"><table class="tx-table" id="lossTable"></table></div></details>
    <p class="note">"Share of levy" compares the FY2029 estimate with what each government levied in FY2026, so it's a rough guide. Panama City Beach has no city property tax, so its city budget isn't affected.</p>
  </section>

  <section class="tx-sec" aria-labelledby="local-h">
    <div class="sec-hd"><h2 id="local-h">What local officials said before the vote</h2></div>
    <div class="cards">
      <article class="card"><h3>Bay County</h3>
        <p>The county estimated it would lose about $22M in FY2028 and $36M a year starting FY2029, close to the state's ${cty['imp'][0]/1e6:.1f}M and ${cty['imp'][1]/1e6:.1f}M. {S('county')}</p>
        <p>The county said that after the loss its general fund would collect about $133.5M in property tax, against $141.7M already committed to public safety, constitutional officers and other legal obligations, leaving a gap of more than $8M. It listed parks, libraries, veterans services, transit and other programs as possible cuts, and franchise fees, sales tax, EMS fees, a gas tax and impact fees as possible new revenue. {S('county')}</p>
        <p>County Manager Joel Schubert (October 2026): "87% of every property tax dollar is already spoken for." Sheriff Tommy Ford: "As written, I don't think Amendment 3 protects public safety." {S('wjhg_oct')}</p>
      </article>
      <article class="card"><h3>Lynn Haven</h3>
        <p>Mayor Dave Lowery described a possible 40% to 45% drop in the city's property tax revenue (July 2026). {S('wjhg_lh')} The state's estimate is ${lh['imp'][1]/1e6:.2f}M a year, about {lh['imp'][1]/lh['levy']:.0%} of what the city levied in FY2026. {S('rec')}</p>
      </article>
      <article class="card"><h3>CRAs</h3>
        <p>The county says it can't reduce its required {T('cra', 'CRA')} payments on its own. That includes about $22.2M a year to Panama City Beach's Front Beach Road CRA. As county revenue shrinks, those payments take up a bigger share of it. {S('county')} <a href="/public-money/cra-tax-increment">CRA tax increment →</a> <a href="/public-money/cra-spending">CRA spending →</a></p>
      </article>
    </div>
  </section>

  <section class="tx-sec" aria-labelledby="unk-h">
    <div class="sec-hd"><h2 id="unk-h">What's still unknown</h2></div>
    <ul class="plain">
      <li><b>The law that carries it out.</b> Lawmakers plan to take it up in the regular session starting March 2, 2027, not in a special session. Gov. DeSantis has asked them to stop local governments from making up the money with new taxes or fees, and to help counties with small tax bases. Whether they do is up to the Legislature. {S('session', 'WFSU')} · {S('framework', 'Tallahassee Reports')}</li>
      <li><b>Future rates.</b> Whether the county and cities raise {T('millage', 'tax rates')}, add fees or cut services, and in what mix, is up to each local board when it sets the FY2028 budget in September 2027.</li>
      <li><b>Going further.</b> The Legislature has to write the rules for how cities and counties could exempt homesteads completely. {S('hjr')}</li>
      <li><b>New residents.</b> How property appraisers will check who was a Florida resident on December 31, 2026 isn't settled, and the five-year wait could be challenged in court: Florida's Supreme Court struck down a similar waiting period in 1982. {S('taxwatch')}</li>
    </ul>
  </section>

  <section class="tx-sec" aria-labelledby="args-h">
    <div class="sec-hd"><h2 id="args-h">What each side argued before the vote</h2><span class="muted">In each side's own words, with sources</span></div>
    <div class="two args">
      <div class="arg"><h3>Supporters said</h3>
        <p class="who">Gov. Ron DeSantis, the Legislature, which put it on the ballot, Florida Realtors, the Republican Party of Florida and the Central Panhandle Association of Realtors</p>
        <ul>
          <li>Homeowners need relief from rising costs: "Families can afford to keep the homes they worked so hard to purchase" (Florida Realtors). {S('realtors')}</li>
          <li>Property taxes on a home you own are "paying rent to the government" (DeSantis). {S('realtors')}</li>
          <li>Local governments have benefited from fast-growing property tax collections and should control spending before asking homeowners to pay more. {S('desantis')}</li>
          <li>The lower 5% cap limits tax growth for landlords and businesses too: "You actually have less exposure on the business side if three passes than you do today" (DeSantis). {S('desantis')}</li>
        </ul>
      </div>
      <div class="arg"><h3>Opponents said</h3>
        <p class="who">Vote No on 3, many city and county governments, sheriffs and public safety groups, the Florida Association of Special Districts and the Florida Democratic Party</p>
        <ul>
          <li>The revenue loss would force cuts to services, and the amendment doesn't guarantee public safety funding. {S('wjhg_oct')} {S('fac', 'FAC summary')}</li>
          <li>Local governments may raise rates or fees to make up the difference, which would fall on renters, businesses and newer residents who don't get the bigger exemption. {S('renters')}</li>
          <li>The state provides no replacement money to local governments. {S('fac')}</li>
          <li>Realtors support it because their business depends on more sales at higher prices (Vote No on 3). {S('realtors')}</li>
        </ul>
      </div>
    </div>
    <aside class="callout"><b>Some context from this site's data.</b> Bay County's countywide property tax levy grew from $77.8M in FY2021 to $173.4M in FY2026, from rising values plus a 1-mill rate increase in FY2024. Over the same years, the county's total budget grew from $389M to $734M. <a href="/public-money/tax-dollars">Tax dollars page →</a></aside>
  </section>

  <section class="tx-sec method" aria-labelledby="src-h">
    <div class="sec-hd"><h2 id="src-h">Sources and method</h2></div>
    <p>The calculator applies today's ({T('fiscal-year', 'FY2027')}) rates for your area. Today, a homestead gets $25,000 off all taxes and a second ${data['second']:,} off non-school taxes on value above $50,000. Under Amendment 3, the first $25,000 applies only to school taxes, and non-school taxes get $150,000 off in 2027 and $250,000 in 2028 (for people who moved to Florida after 2026: $50,000, then about $51,220). Budget figures are the state Revenue Estimating Conference's estimate by government, adopted July 10, 2026. Its "Board of County Commissioners" figure includes the county fire and mosquito control taxes. The statewide vote is the Division of Elections' election-night count as reported; Bay County's is the Supervisor of Elections' final count. The data is in the open datasets <a href="/open-data#homestead-exemption-schedule">homestead-exemption-schedule</a>, <a href="/open-data#amendment-3-budget-impact">amendment-3-budget-impact</a> and <a href="/open-data#amendment-3-timeline">amendment-3-timeline</a>.</p>
    <ul class="srcs">{srcs}</ul>
  </section>
  <div class="tt" id="tt" role="tooltip" hidden></div>
</div>
<link rel="stylesheet" href="/assets/tax.css">
<script src="/assets/amend.js" defer></script>'''
