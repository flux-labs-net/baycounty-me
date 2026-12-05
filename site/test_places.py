"""Unit tests for the multi-place loader and /state/county/city pages (site/place.py, site/places_page.py)."""
import os
import sys
import unittest

SITE = os.path.dirname(os.path.abspath(__file__))
if SITE not in sys.path:
    sys.path.insert(0, SITE)

import place
import places_page


class TestPlacesArchitecture(unittest.TestCase):
    def test_all_places_loads_bay_county_first(self):
        ps = place.all_places()
        self.assertGreaterEqual(len(ps), 1)
        self.assertTrue(ps[0]['_active'])
        self.assertEqual(ps[0]['_state_slug'], 'fl')
        self.assertEqual(ps[0]['_county_slug'], 'bay')
        self.assertEqual(ps[0]['_scope_path'], '/fl/bay')

    def test_places_directory_covers_all_four_tiers(self):
        rows = places_page.places_directory_rows()
        tiers = {r['tier'] for r in rows}
        self.assertEqual(tiers, {'national', 'state', 'county', 'city'})
        paths = {r['scope_path'] for r in rows}
        self.assertIn('/us', paths)
        self.assertIn('/fl', paths)
        self.assertIn('/fl/bay', paths)
        self.assertIn('/fl/bay/lynn-haven', paths)
        self.assertIn('/fl/bay/panama-city', paths)

    def test_national_state_and_city_panels_render(self):
        us_html = places_page.national_page()
        self.assertIn('United States', us_html)
        self.assertIn('/fl/bay', us_html)
        fl_html = places_page.state_page()
        self.assertIn('Florida', fl_html)
        self.assertIn('/fl/bay/lynn-haven', fl_html)
        lh = next(g for g in place.governments() if g['slug'] == 'lynn-haven')
        city_html = places_page.city_tier_card(lh)
        self.assertIn('Lynn Haven', city_html)
        self.assertIn('/fl/bay/lynn-haven', city_html)


if __name__ == '__main__':
    unittest.main()
