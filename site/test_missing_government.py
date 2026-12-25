"""A record without a government must not stop the site build, and FEMA money must not vanish without an error."""
import contextlib, io, json, os, sys, tempfile, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'data', 'emergency'))
import entity_graph as EG  # noqa: E402
import correlations  # noqa: E402
import fetch_fema  # noqa: E402
import hurricane_prep_page  # noqa: E402
import page_datasets  # noqa: E402
import people_pages  # noqa: E402

gov = lambda office: EG.ids.gov_id(office, contains=True)


class OfficeToGovernment(unittest.TestCase):
    def test_one_office_with_two_titles_names_one_government(self):
        self.assertEqual(gov('Mexico Beach Mayor / Council Member Group 1'), 'mb')

    def test_two_governments_or_none_stay_unknown(self):
        for office in ('Panama City / Lynn Haven', 'Panama City / Mayor of Lynn Haven', 'Panama City / Gulf County', 'State Representative, District 6',
                       'Gulf County / Mayor of Lynn Haven', 'Port St. Joe / Mayor, Mexico Beach', 'County Commissioner / Mayor of Parker',
                       'Panama City Mayor / Commissioner, Gulf County'):
            self.assertIsNone(gov(office), office)


class RoleWithoutGovernment(unittest.TestCase):
    def test_title_leaves_the_government_out(self):
        for role, title in (
                ({'role': '2027 candidate: Example Office, Seat 1', 'source': 'finance_2026'}, '2027 candidate for Example Office, Seat 1'),
                ({'role': '2027 candidate', 'source': 'finance_2026'}, '2027 candidate for local office'),
                ({'role': 'Director', 'source': 'salaries'}, 'Director'),
                ({'role': 'council member, Seat 1', 'source': 'officeholders'}, 'Council member, Seat 1'),
                ({'role': 'board member', 'seat': 'Seat 1', 'source': 'votes'}, 'Board member (Seat 1)'),
                ({'role': 'former board member', 'source': 'votes'}, 'Former board member')):
            self.assertEqual(EG.person_title({'id': 'x', 'roles': [role]}), title)

    def test_a_known_government_is_still_named(self):
        r = {'role': '2027 candidate: Commissioner Seat 1', 'gov_id': 'lh', 'source': 'finance_2026'}
        self.assertEqual(EG.person_title({'id': 'x', 'roles': [r]}), '2027 candidate for Commissioner Seat 1, Lynn Haven')

    def test_the_graph_is_built_and_the_log_names_each_record(self):
        person = {'id': 'test-person', 'name': 'Test Person', 'aliases': [], 'gov_ids': [], 'roles': [{'role': '2027 candidate: Example Office', 'source': 'finance_2026'}]}
        load, ds = EG.ids._load, EG._ds
        people = {'people': load('people.json')['people'] + [person]}
        rows = {'officeholder-terms': [{'person_id': 'test-person', 'gov_id': None, 'seat': 'Test Seat'}],
                'planning-board-members': [{'person_entity_id': 'member:t', 'gov_id': None, 'name': 'Test Member', 'board': 'Test Board', 'role': 'Member', 'as_of': None, 'source_url': None, 'board_id': 't'}]}
        project = [{'company_id': 'vendor:t', 'gov_id': None, 'project': 'Test Project', 'project_id': 'p1'}]
        log = io.StringIO()
        with mock.patch.dict(EG._C, clear=True), mock.patch.dict(EG.ids._C, clear=True), mock.patch.object(EG.ids, '_load', lambda n: people if n == 'people.json' else load(n)), \
                mock.patch.object(EG, '_ds', lambda d: rows[d] if d in rows else ds(d)), \
                mock.patch.object(correlations, 'development_matches', lambda *a: project), contextlib.redirect_stderr(log):
            G = EG.build()
        self.assertEqual(G.ents['person:test-person']['subtitle'], '2027 candidate for Example Office')
        self.assertIsNone(G.ents['person:test-person']['gov_id'])
        self.assertFalse([k for k in G.links if k[0] == 'person:test-person'])
        for text in ('Test Person (person:test-person)', 'Test Seat', 'Test Member', 'Test Project'):
            self.assertIn(text, log.getvalue())

    def test_the_people_directory_does_not_guess_a_government(self):
        role = {'role': '2027 candidate: Panama City / Mayor of Lynn Haven', 'source': 'finance_2026'}
        director = {'role': 'Director', 'gov_id': 'cw', 'source': 'salaries'}
        for gov_ids, roles, expected in (([], [role], ''), (['cw'], [role, director], 'cw')):
            person = {'id': 'test-person', 'name': 'Test Person', 'gov_ids': gov_ids, 'roles': roles}
            with self.subTest(expected=expected), mock.patch.dict(EG.build().ents, {'person:test-person': {'subtitle': EG.person_title(person)}}):
                self.assertEqual(people_pages.directory_order([person])['test-person'][0], expected)


class FemaMoney(unittest.TestCase):
    """fetch_fema.main() against a stand-in for OpenFEMA that answers with these records and the count it names."""
    storm = {'disasterNumber': 4399, 'declarationTitle': 'HURRICANE MICHAEL', 'declarationDate': '2018-10-11T00:00:00', 'incidentType': 'Hurricane',
             'declarationType': 'DR', 'ihProgramDeclared': True}

    def fetch(self, folder, owners, renters, counts=None):
        data = {'DisasterDeclarationsSummaries': [self.storm], 'HousingAssistanceOwners': owners, 'HousingAssistanceRenters': renters, 'NfipClaims': []}

        def answer(req, timeout=None):
            name = req.full_url.split('?')[0].rsplit('/', 1)[1]
            return io.StringIO(json.dumps({'metadata': {'count': (counts or {}).get(name, len(data[name]))}, name: data[name]}))
        os.makedirs(os.path.join(folder, 'bay'), exist_ok=True)
        with mock.patch.object(fetch_fema, 'HERE', folder), mock.patch.object(fetch_fema.urllib.request, 'urlopen', answer), \
                contextlib.redirect_stdout(io.StringIO()):
            fetch_fema.main()

    def read(self, folder):
        with open(os.path.join(folder, 'bay', 'rebuild.json')) as f:
            return f.read()

    aid = staticmethod(lambda z, paid: {'zipCode': z, 'validRegistrations': 2, 'totalApprovedIhpAmount': paid})

    def test_a_zip_outside_the_county_counts_in_other(self):
        with tempfile.TemporaryDirectory() as folder:
            self.fetch(folder, [self.aid('32401', 100.0), self.aid('34201', 7.5)], [self.aid('', 1.25)])
            rows = json.loads(self.read(folder))['by_zip']
        self.assertEqual({(r['zip'], r['count'], r['amount_paid']) for r in rows}, {('32401', 2, 100.0), ('other', 2, 7.5), ('other', 2, 1.25)})

    def test_a_partial_answer_leaves_the_file_unchanged(self):
        owners, renters = [self.aid('32401', 100.0), self.aid('32404', 50.0)], [self.aid('32401', 20.0)]
        with tempfile.TemporaryDirectory() as folder:
            self.fetch(folder, owners, renters)
            before = self.read(folder)
            for what, args, line in (('a program is gone', (owners, []), r'renters\), Hurricane Michael'),
                                     ('fewer records than FEMA counts', (owners[:1], renters, {'HousingAssistanceOwners': 2}), '1 records arrived, FEMA counts 2')):
                with self.subTest(what):
                    try:
                        with self.assertRaisesRegex(SystemExit, line):
                            self.fetch(folder, *args)
                    finally:
                        self.assertEqual(self.read(folder), before)
                    self.assertEqual(os.listdir(os.path.join(folder, 'bay')), ['rebuild.json'])

    def test_the_page_note_names_every_storm_with_housing_aid(self):
        row = lambda year, event, program: {'zip': '32401', 'area_name': 'Panama City', 'program': program, 'event': event, 'year': year, 'count': 1, 'amount_paid': 1.0}
        rows = [row(2026, 'Hurricane Isaias', 'FEMA housing aid (owners)'), row(2020, 'Hurricane Sally', 'FEMA housing aid (renters)'),
                row(2018, 'Hurricane Michael', 'FEMA housing aid (owners)'), row(2018, 'Hurricane Michael', 'FEMA housing aid (renters)'),
                row(2024, 'Hurricane Helene', 'Flood insurance claims')]
        with mock.patch.object(page_datasets, 'rebuild_money', lambda: rows):
            page = hurricane_prep_page.hurricane_prep_page()
        self.assertIn('opened it (Hurricane Michael, Hurricane Sally and Hurricane Isaias since 2016): dollars', page)


if __name__ == '__main__':
    unittest.main()
