"""A record without a government must not stop the site build, and FEMA money must not vanish without an error."""
import contextlib, io, os, sys, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'data', 'emergency'))
import entity_graph as EG  # noqa: E402
import correlations  # noqa: E402
import fetch_fema  # noqa: E402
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
    def test_no_housing_aid_at_all_stops_before_the_file_is_written(self):
        storm = {'disasterNumber': 4399, 'declarationTitle': 'HURRICANE MICHAEL', 'declarationDate': '2018-10-11T00:00:00', 'incidentType': 'Hurricane',
                 'declarationType': 'DR', 'ihProgramDeclared': True}
        with mock.patch.object(fetch_fema, 'get', lambda path, params: [storm] if 'Declarations' in path else []), \
                mock.patch.object(fetch_fema.json, 'dump') as dump, mock.patch('builtins.open', mock.mock_open()):
            with self.assertRaisesRegex(SystemExit, 'No FEMA housing aid'):
                fetch_fema.main()
        dump.assert_not_called()


if __name__ == '__main__':
    unittest.main()
