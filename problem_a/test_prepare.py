import unittest

from prepare import CandidateIndex, normalize, parse_date


def record(name='', city='', date='', country=''):
    return normalize({'record_id': 'X', 'name': name, 'jurisdiction': country,
                      'city': city, 'address_line': '', 'incorporated': date})


class PreparationTests(unittest.TestCase):
    def test_ambiguous_dates_preserve_both_interpretations(self):
        self.assertEqual(parse_date('02/03/1955')['dates'], ['1955-02-03', '1955-03-02'])
        self.assertEqual(parse_date('02/24/1972')['dates'], ['1972-02-24'])
        self.assertEqual(parse_date('1957')['precision'], 'year')
        self.assertEqual(parse_date('31/02/2000')['precision'], 'unparsed')

    def test_name_variants_and_distinctive_words(self):
        self.assertEqual(record('Acme & Co. Pvt Ltd')['name'],
                         record('ACME and Company Private Limited')['name'])
        self.assertEqual(record('Acme G.M.B.H.')['name'], record('Acme GmbH')['name'])
        self.assertIn('steel', record('Acme Steel Ltd')['tokens'])
        self.assertNotEqual(record('Sunrise Steel')['tokens'], record('Sunset Steel')['tokens'])

    def test_typo_and_multiple_matches_without_location(self):
        index = CandidateIndex([record('Mahenust Steel Ltd'), record('Mahenust Steel Limited'),
                                record('Other Chemicals')])
        self.assertEqual(set(index.retrieve(record('Mahenuts Steel'), 10)), {0, 1})

    def test_missing_names_use_independent_route(self):
        index = CandidateIndex([record('Acme', 'Paris', '1957'), record('Other', 'Lyon', '1957')])
        self.assertEqual(index.retrieve(record('', 'Paris', '1957'), 10), [0])
        self.assertEqual(index.retrieve(record(), 10), [])

    def test_candidate_limit_and_deterministic_order(self):
        index = CandidateIndex([record('Acme Steel')] * 5)
        self.assertEqual(index.retrieve(record('Acme Steel'), 2), [0, 1])


if __name__ == '__main__':
    unittest.main()
