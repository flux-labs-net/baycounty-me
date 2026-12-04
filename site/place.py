"""The place this build of the site covers (a county and its local governments).

Everything that changes from one county to the next lives in places/<id>/place.json: the site's
name and domain, the list of local governments, and how each dataset names them. Pick the place
with the PLACE environment variable (default: fl-bay). Pages read names from here instead of
hard-coding them, so the same generator can build a site for another Florida county.

See docs/STATEWIDE.md for the plan.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE_ID = os.environ.get('PLACE', 'fl-bay')
PLACE_DIR = os.path.join(HERE, '..', 'places', PLACE_ID)
PLACE = json.load(open(os.path.join(PLACE_DIR, 'place.json')))

SITE = PLACE['site_name']                 # BayCounty.me
DOMAIN = PLACE['domain']                  # https://baycounty.me
NAME = PLACE['name']                      # Bay County
LABEL = PLACE['place_label']              # Bay County, Florida
STATE = PLACE['state_name']               # Florida
STATE_SLUG = PLACE.get('state_slug') or PLACE.get('state', 'fl').lower()
COUNTY_SLUG = PLACE.get('county_slug') or PLACE_ID.split('-', 1)[-1]
SCOPE_PATH = PLACE.get('scope_path') or f'/{STATE_SLUG}/{COUNTY_SLUG}'
PLATFORM = PLACE.get('platform') or {'name': 'CivicLedger', 'wordmark': ['CivicLedger', '.app'], 'domain': 'https://civicledger.app'}
EMAIL = PLACE['contact_email']
OPERATOR = PLACE['operator']
OFFICIALS = PLACE['officials']


def city_scope_path(slug):
    """Canonical federated path for a municipality inside this county (/fl/bay/<city>)."""
    return f'{SCOPE_PATH}/{slug}'


def all_places():
    """Load every places/<id>/place.json config on disk, sorted with the active PLACE first.
    Adding a new county or state is dropping in places/<state>-<county>/place.json."""
    base = os.path.join(HERE, '..', 'places')
    out = []
    if os.path.isdir(base):
        for entry in sorted(os.listdir(base)):
            fp = os.path.join(base, entry, 'place.json')
            if os.path.isfile(fp):
                cfg = json.load(open(fp))
                pid = cfg.get('id') or entry
                st_slug = cfg.get('state_slug') or cfg.get('state', 'fl').lower()
                co_slug = cfg.get('county_slug') or pid.split('-', 1)[-1]
                cfg['_state_slug'] = st_slug
                cfg['_county_slug'] = co_slug
                cfg['_scope_path'] = cfg.get('scope_path') or f'/{st_slug}/{co_slug}'
                cfg['_active'] = (pid == PLACE_ID)
                out.append(cfg)
    out.sort(key=lambda c: (not c.get('_active'), c.get('state_name', ''), c.get('name', '')))
    return out


def wordmark_html():
    """The site name as the header and footer show it: 'BayCounty' with an accent '.me'."""
    a, b = PLACE['wordmark']
    return f'{a}<b>{b}</b>'


def governments():
    """Every local government, each a flat dict: key, slug, short, name, kind, blurb, menu_desc, plus
    the dataset name matchers (tax, auth, debt, audit, ...)."""
    out = []
    for g in PLACE['governments']:
        d = {k: v for k, v in g.items() if k != 'match'}
        d.update(g.get('match') or {})
        d.setdefault('blurb', None)
        out.append(d)
    return out
