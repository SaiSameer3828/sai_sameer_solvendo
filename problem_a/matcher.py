"""Offline company reconciliation. Inference never reads the sample answer key."""
import argparse
from collections import defaultdict
import csv
from difflib import SequenceMatcher
from functools import lru_cache
import json
import math
from pathlib import Path
import re
import time

from prepare import CandidateIndex, LEGAL, normalize, pin_one_core

FEATURE_NAMES = ['bias', 'core_exact', 'name_dice', 'name_dice_fourth',
                 'token_dice', 'first_similarity', 'first_exact', 'last_similarity',
                 'length_ratio', 'country_same', 'country_conflict', 'city_same',
                 'city_conflict', 'year_same', 'year_conflict', 'day_same',
                 'day_conflict', 'address_same', 'address_number_same', 'name_missing']


def enrich(row):
    row['words'] = tuple(t for t in row['name'].split() if t not in LEGAL and len(t) > 1)
    row['core'] = ' '.join(row['words'])
    row['compact'] = ''.join(row['words'])
    value = row['compact']
    row['grams'] = frozenset(value[i:i+2] for i in range(len(value)-1))
    row['token_set'] = frozenset(row['tokens'])
    row['dates'] = frozenset(row['incorporated']['dates'])
    row['year'] = row['incorporated']['year']
    number = re.match(r'^\d+\b', row['address_line'])
    row['address_number'] = number[0] if number else ''
    return row


def load_records(path):
    records, seen = [], set()
    with open(path, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        required = {'record_id', 'name', 'jurisdiction', 'city', 'address_line', 'incorporated', 'registry_ref'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Input CSV is missing required columns')
        for raw in reader:
            if None in raw or any(v is None for v in raw.values()):
                raise ValueError('Malformed CSV row')
            if not raw['record_id'] or raw['record_id'] in seen:
                raise ValueError('Missing or duplicate record ID')
            seen.add(raw['record_id'])
            records.append(enrich(normalize(raw)))
    return records


class MatchingIndex(CandidateIndex):
    def __init__(self, records):
        super().__init__(records)
        self.cores = defaultdict(list)
        self.addresses = defaultdict(list)
        self.days = defaultdict(list)
        for i, row in enumerate(records):
            if row['core']:
                self.cores[row['core']].append(i)
            if row['address_line']:
                self.addresses[row['address_line']].append(i)
            for day in row['dates']:
                self.days[day].append(i)

    def retrieve(self, row, limit):
        # Auxiliary exact-field routes survive the name shortlist cap.
        selected = set(super().retrieve(row, limit))
        for hits in (self.cores.get(row['core'], ()), self.addresses.get(row['address_line'], ())):
            if len(hits) <= 100:
                selected.update(hits)
        for day in row['dates']:
            hits = self.days.get(day, ())
            if len(hits) <= 100:
                selected.update(hits)
        return sorted(selected)


@lru_cache(maxsize=200000)
def similarity(a, b):
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if min(len(a), len(b)) / max(len(a), len(b)) < 0.45:
        return 0.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def agreement(a, b):
    return (int(bool(a and b) and a == b), int(bool(a and b) and a != b))


def features(a, b, include_fuzzy=True):
    ga, gb = a['grams'], b['grams']
    dice = 2 * len(ga & gb) / (len(ga) + len(gb)) if ga and gb else 0.0
    ta, tb = a['token_set'], b['token_set']
    token_dice = 2 * len(ta & tb) / (len(ta) + len(tb)) if ta and tb else 0.0
    wa, wb = a['words'], b['words']
    first = similarity(wa[0], wb[0]) if include_fuzzy and wa and wb else 0.0
    last = similarity(wa[-1], wb[-1]) if include_fuzzy and wa and wb else 0.0
    la, lb = len(a['compact']), len(b['compact'])
    lengths = min(la, lb) / max(la, lb) if la and lb else 0.0
    country = agreement(a['jurisdiction'], b['jurisdiction'])
    ca, cb = a['city'], b['city']
    # Permit a three-character abbreviation only with compatible jurisdictions.
    city_equal = bool(ca and cb) and (ca == cb or (not country[1] and
                 ((len(ca) == 3 and cb.startswith(ca)) or (len(cb) == 3 and ca.startswith(cb)))))
    city = (int(city_equal), int(bool(ca and cb) and not city_equal))
    year = agreement(a['year'], b['year'])
    da, db = a['dates'], b['dates']
    day = (int(bool(da & db)), int(bool(da and db) and not da & db))
    address_same = int(bool(a['address_line']) and a['address_line'] == b['address_line'])
    number_same = int(bool(a['address_number']) and a['address_number'] == b['address_number'])
    return [1.0, int(bool(a['core']) and a['core'] == b['core']), dice, dice**4,
            token_dice, first, int(bool(wa and wb) and wa[0] == wb[0]), last, lengths,
            *country, *city, *year, *day, address_same, number_same, int(not wa or not wb)]


def probability(values, weights):
    z = sum(x*w for x, w in zip(values, weights))
    return 1.0 / (1.0 + math.exp(-max(-40, min(40, z))))


class Decision:
    """Exact bounds avoid fuzzy work when it cannot alter the threshold decision."""
    def __init__(self, weights, threshold):
        if len(weights) != len(FEATURE_NAMES) or not 0 < threshold < 1:
            raise ValueError('Invalid model coefficients or threshold')
        self.weights = weights
        self.threshold = threshold
        self.cutoff = math.log(threshold / (1-threshold))
        self.lower = min(0, weights[5]) + min(0, weights[7])
        self.upper = max(0, weights[5]) + max(0, weights[7])

    def accepts(self, a, b):
        values = features(a, b, include_fuzzy=False)
        base = sum(x*w for x, w in zip(values, self.weights))
        # Both omitted similarities are in [0,1]. A small tolerance sends boundary
        # cases through the original full computation rather than shortcutting.
        if base + self.upper < self.cutoff - 1e-10:
            return False
        if base + self.lower > self.cutoff + 1e-10:
            return True
        wa, wb = a['words'], b['words']
        if wa and wb:
            values[5] = similarity(wa[0], wb[0])
            values[7] = similarity(wa[-1], wb[-1])
        # Preserve the exact probability-space comparison at a learned threshold;
        # converting it to log-odds can shift a tie by a floating-point rounding bit.
        return probability(values, self.weights) >= self.threshold


def run(a_path, b_path, output_path, model_path, report_path=None):
    started = time.perf_counter()
    pinned = pin_one_core()
    model = json.loads(Path(model_path).read_text(encoding='utf-8'))
    if model['feature_names'] != FEATURE_NAMES:
        raise ValueError('Model features do not match this implementation')
    a, b = load_records(a_path), load_records(b_path)
    loaded = time.perf_counter()
    index = MatchingIndex(b)
    indexed = time.perf_counter()
    matched, evaluated = 0, 0
    weights, threshold = model['weights'], model['threshold']
    decision = Decision(weights, threshold)
    target = Path(output_path)
    if target.resolve() in {Path(a_path).resolve(), Path(b_path).resolve(), Path(model_path).resolve()}:
        raise ValueError('Output must not overwrite inputs or model')
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + '.tmp')
    with temporary.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        for row in a:
            for i in index.retrieve(row, model['top_k']):
                evaluated += 1
                other = b[i]
                if decision.accepts(row, other):
                    writer.writerow((row['record_id'], other['record_id']))
                    matched += 1
    temporary.replace(target)
    finished = time.perf_counter()
    report = {'one_core_affinity': pinned, 'a_records': len(a), 'b_records': len(b),
              'candidate_pairs_scored': evaluated, 'matches': matched,
              'seconds': {'load': loaded-started, 'index': indexed-loaded,
                          'retrieve_score_write': finished-indexed, 'total': finished-started}}
    if report_path:
        Path(report_path).write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('register_a')
    parser.add_argument('register_b')
    parser.add_argument('output')
    parser.add_argument('--model', default=str(Path(__file__).with_name('model.json')))
    parser.add_argument('--report')
    args = parser.parse_args()
    run(args.register_a, args.register_b, args.output, args.model, args.report)


if __name__ == '__main__':
    main()
