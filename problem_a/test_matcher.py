import csv
import json
from pathlib import Path
import tempfile
import unittest

from evaluate import evaluate
from matcher import Decision, FEATURE_NAMES, MatchingIndex, enrich, features, load_records, probability, run
from test_prepare import record
from train import is_development


class MatchingTests(unittest.TestCase):
    def test_unknown_predictions_excluded_and_multiple_truths_counted(self):
        truth = {'A1': {'B1', 'B2'}, 'A2': set()}
        result = evaluate(truth, {('A1', 'B1'), ('A2', 'B3'), ('A9', 'B9')}, set(truth))
        self.assertEqual(result['true_positives'], 1)
        self.assertEqual(result['false_positives'], 1)
        self.assertEqual(result['false_negatives'], 1)
        self.assertEqual(result['f1'], 0.5)

    def test_missing_fields_do_not_count_as_agreement(self):
        values = dict(zip(FEATURE_NAMES, features(enrich(record()), enrich(record()))))
        for key in ['core_exact', 'country_same', 'city_same', 'year_same', 'day_same', 'address_same']:
            self.assertEqual(values[key], 0)

    def test_ambiguous_dates_agree_with_either_valid_interpretation(self):
        a = enrich(record('Acme', date='02/03/1955'))
        b = enrich(record('Acme', date='1955-03-02'))
        values = dict(zip(FEATURE_NAMES, features(a, b)))
        self.assertEqual(values['day_same'], 1)
        self.assertEqual(values['day_conflict'], 0)

    def test_auxiliary_route_retrieves_changed_name(self):
        a, b = enrich(record('Old Name', date='1955-03-02')), enrich(record('New Identity', date='1955-03-02'))
        self.assertEqual(MatchingIndex([b]).retrieve(a, 1), [0])

    def test_split_stable_for_all_pairs_of_same_record(self):
        self.assertEqual(is_development('A000003'), is_development('A000003'))

    def test_bounded_decisions_equal_full_scores(self):
        import random
        rng = random.Random(17)
        rows = [enrich(record(name, city, date, country)) for name, city, date, country in [
            ('Acme Steel Ltd', 'Paris', '1955', 'FR'),
            ('Acem Steel', 'PAR', '02/03/1955', 'FR'),
            ('Other Fisheries', 'Tokyo', '1988-01-01', 'JP'),
            ('', '', '', '')]]
        for _ in range(50):
            weights = [rng.uniform(-5, 5) for _ in FEATURE_NAMES]
            threshold = rng.uniform(0.01, 0.99)
            decision = Decision(weights, threshold)
            for a in rows:
                for b in rows:
                    self.assertEqual(decision.accepts(a, b), probability(features(a, b), weights) >= threshold)

    def test_learned_threshold_tie_is_accepted(self):
        import random
        rng = random.Random(41)
        a, b = enrich(record('Acme Steel')), enrich(record('Acem Steel'))
        for _ in range(100):
            weights = [rng.uniform(-2, 2) for _ in FEATURE_NAMES]
            threshold = probability(features(a, b), weights)
            self.assertTrue(Decision(weights, threshold).accepts(a, b))

    def test_end_to_end_has_no_header_and_keeps_multiple_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            columns = ['record_id', 'name', 'jurisdiction', 'city', 'address_line', 'incorporated', 'registry_ref']
            for filename, ids in [('a.csv', ['A000001']), ('b.csv', ['B000001', 'B000002'])]:
                with (root / filename).open('w', newline='', encoding='utf-8') as stream:
                    writer = csv.writer(stream)
                    writer.writerow(columns)
                    writer.writerows([rid, 'Acme Steel Ltd', 'GB', '', '', '', ''] for rid in ids)
            weights = [0.0] * len(FEATURE_NAMES)
            weights[0], weights[1] = -5, 10
            (root / 'model.json').write_text(json.dumps({'feature_names': FEATURE_NAMES, 'weights': weights,
                                                       'threshold': 0.5, 'top_k': 20}))
            run(root / 'a.csv', root / 'b.csv', root / 'matches.csv', root / 'model.json')
            self.assertEqual((root / 'matches.csv').read_text().splitlines(),
                             ['A000001,B000001', 'A000001,B000002'])
            with self.assertRaises(ValueError):
                run(root / 'a.csv', root / 'b.csv', root / 'a.csv', root / 'model.json')


if __name__ == '__main__':
    unittest.main()
