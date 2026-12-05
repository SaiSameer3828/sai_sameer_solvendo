"""Offline, standard-library-only preparation and candidate retrieval (not final matching)."""
import argparse
import calendar
import collections
import csv
import datetime
import heapq
import json
import math
import os
from pathlib import Path
import re
import time
import unicodedata

ALIASES = {'pvt': 'private', 'ltd': 'limited', 'inc': 'incorporated',
           'corp': 'corporation', 'co': 'company', 'bros': 'brothers', 'inds': 'industries',
           'intl': 'international', 'tech': 'technologies', 'engg': 'engineering',
           'infra': 'infrastructure', 'chem': 'chemicals', 'pharma': 'pharmaceuticals',
           'aktiengesellschaft': 'ag'}
LEGAL = set('private limited incorporated corporation company gmbh ag sa sarl bv nv plc llc pte ltda kk fze and'.split())
CITY_ALIASES = {'munich': 'munchen', 'cologne': 'koln', 'nyc': 'new york'}
MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}


def clean(value):
    value = ''.join(c for c in unicodedata.normalize('NFKD', value.casefold())
                    if not unicodedata.combining(c))
    # Join dotted initialisms: G.M.B.H. -> gmbh, B.V. -> bv.
    value = re.sub(r'\b[a-z](?:\.[a-z])+\.?', lambda m: m[0].replace('.', ''), value)
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', value.replace('&', ' and ')).split())


def parse_date(value):
    """Keep ambiguous slash dates as alternatives, never invent month/day precision."""
    value = value.strip()
    if not value or value == '-':
        return {'precision': 'missing', 'year': None, 'dates': []}
    if re.fullmatch(r'\d{4}', value):
        return {'precision': 'year', 'year': int(value), 'dates': []}
    candidates = []
    try:
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            y, m, d = map(int, value.split('-'))
            candidates = [(y, m, d)]
        elif re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', value):
            first, second, y = map(int, value.split('/'))
            candidates = [(y, second, first), (y, first, second)]
        else:
            d, m, y = value.split()
            candidates = [(int(y), MONTHS[m[:3].lower()], int(d))]
    except (ValueError, KeyError):
        pass
    valid = set()
    for parts in candidates:
        try:
            valid.add(datetime.date(*parts).isoformat())
        except ValueError:
            pass
    dates = sorted(valid)
    return {'precision': ('ambiguous_day' if len(dates) > 1 else 'day') if dates else 'unparsed',
            'year': int(dates[0][:4]) if dates else None, 'dates': dates}


def normalize(row):
    name = ' '.join(ALIASES.get(t, t) for t in clean(row['name']).split())
    name = name.replace('kabushiki kaisha', 'kk')
    city = clean(row['city'])
    return {'record_id': row['record_id'], 'name': name,
            'tokens': tuple(sorted(t for t in set(name.split()) - LEGAL if len(t) > 1)),
            'jurisdiction': row['jurisdiction'].strip().upper(),
            'city': CITY_ALIASES.get(city, city),
            'address_line': clean(row['address_line']),
            'incorporated': parse_date(row['incorporated'])}


def load(path, output):
    records, missing, precision = [], collections.Counter(), collections.Counter()
    ids = set()
    with open(path, encoding='utf-8-sig', newline='') as src, open(output, 'w', encoding='utf-8') as dst:
        reader = csv.DictReader(src)
        required = {'record_id', 'name', 'jurisdiction', 'city', 'address_line', 'incorporated', 'registry_ref'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Missing required CSV columns')
        for row in reader:
            if not row['record_id'] or row['record_id'] in ids:
                raise ValueError('Missing or duplicate record ID')
            ids.add(row['record_id'])
            missing.update(k for k, v in row.items() if not v.strip())
            normalized = normalize(row)
            precision[normalized['incorporated']['precision']] += 1
            records.append(normalized)
            dst.write(json.dumps({'original': row, 'normalized': normalized}, ensure_ascii=False) + '\n')
    return records, {'records': len(records), 'missing_fields': dict(missing), 'date_precision': dict(precision)}


def deletions(token):
    return {token} | {token[:i] + token[i+1:] for i in range(len(token))}


class CandidateIndex:
    def __init__(self, records):
        self.records = records
        self.tokens = collections.defaultdict(list)
        self.names = collections.defaultdict(list)
        self.locations = collections.defaultdict(list)
        self.signatures = collections.defaultdict(set)
        self.near_cache = {}
        for i, row in enumerate(records):
            if row['name']:
                self.names[row['name']].append(i)
            for token in row['tokens']:
                self.tokens[token].append(i)
            if row['city'] and row['incorporated']['year']:
                self.locations[(row['city'], row['incorporated']['year'])].append(i)
        for token, postings in self.tokens.items():
            if len(token) >= 4 and len(postings) <= 200:
                for signature in deletions(token):
                    self.signatures[signature].add(token)

    def retrieve(self, row, limit):
        scores = collections.defaultdict(float)
        for i in self.names.get(row['name'], ()):
            scores[i] += 20
        for token in row['tokens']:
            postings = self.tokens.get(token, ())
            if len(postings) <= 1000:
                weight = math.log1p(len(self.records) / max(1, len(postings)))
                for i in postings:
                    scores[i] += weight
            if len(token) >= 4:
                if token not in self.near_cache:
                    near = set()
                    for signature in deletions(token):
                        near.update(self.signatures.get(signature, ()))
                    near.discard(token)
                    self.near_cache[token] = sorted(near)
                for alternative in self.near_cache[token]:
                    hits = self.tokens[alternative]
                    weight = 0.45 * math.log1p(len(self.records) / len(hits))
                    for i in hits:
                        scores[i] += weight
        # Independent route for missing or heavily corrupted names.
        key = (row['city'], row['incorporated']['year'])
        hits = self.locations.get(key, ())
        if len(hits) <= 200:
            for i in hits:
                scores[i] += 2
        for i in scores:
            other = self.records[i]
            if row['city'] and row['city'] == other['city']:
                scores[i] += 2
            if row['jurisdiction'] and row['jurisdiction'] == other['jurisdiction']:
                scores[i] += 1
        return heapq.nsmallest(limit, scores, key=lambda i: (-scores[i], i))


def pin_one_core():
    if hasattr(os, 'sched_getaffinity'):
        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
        return True
    if os.name == 'nt':
        import ctypes
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        handle = kernel.GetCurrentProcess()
        process_mask, system_mask = ctypes.c_size_t(), ctypes.c_size_t()
        kernel.GetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_size_t)]
        kernel.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        if not kernel.GetProcessAffinityMask(handle, ctypes.byref(process_mask), ctypes.byref(system_mask)):
            raise ctypes.WinError(ctypes.get_last_error())
        if not kernel.SetProcessAffinityMask(handle, process_mask.value & -process_mask.value):
            raise ctypes.WinError(ctypes.get_last_error())
        return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('register_a')
    parser.add_argument('register_b')
    parser.add_argument('--sample-key')
    parser.add_argument('--output-dir', default='artifacts')
    parser.add_argument('--top-k', type=int, default=60)
    args = parser.parse_args()
    if args.top_k < 1:
        parser.error('--top-k must be positive')
    pinned = pin_one_core()
    start = time.perf_counter()
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    a, a_stats = load(args.register_a, output / 'normalized_a.jsonl')
    b, b_stats = load(args.register_b, output / 'normalized_b.jsonl')
    loaded = time.perf_counter()
    index = CandidateIndex(b)
    indexed = time.perf_counter()
    truth = collections.defaultdict(set)
    if args.sample_key:
        with open(args.sample_key, encoding='utf-8-sig', newline='') as src:
            for row in csv.DictReader(src):
                truth[row['a_record_id']]
                if row['b_record_id']:
                    truth[row['a_record_id']].add(row['b_record_id'])
    counts, found, missed = [], collections.Counter(), []
    cutoffs = sorted({10, 20, args.top_k} & set(range(1, args.top_k + 1)))
    with open(output / 'candidates.csv', 'w', encoding='utf-8', newline='') as dst:
        writer = csv.writer(dst)
        writer.writerow(['a_record_id', 'b_record_id', 'candidate_rank'])
        for row in a:
            candidates = index.retrieve(row, args.top_k)
            ids = [b[i]['record_id'] for i in candidates]
            counts.append(len(ids))
            writer.writerows((row['record_id'], bid, rank) for rank, bid in enumerate(ids, 1))
            if row['record_id'] in truth:
                expected = truth[row['record_id']]
                for k in cutoffs:
                    found[k] += len(expected.intersection(ids[:k]))
                missed.extend((row['record_id'], bid) for bid in sorted(expected - set(ids)))
    end = time.perf_counter()
    total = sum(map(len, truth.values()))
    report = {'stage': 'candidate_generation_only_not_final_matches',
              'one_core_affinity': pinned, 'register_a': a_stats, 'register_b': b_stats,
              'seconds': {'load_normalize_write': loaded-start, 'build_indexes': indexed-loaded,
                          'retrieve_evaluate_write': end-indexed, 'total': end-start},
              'candidate_pairs': sum(counts), 'max_candidates_per_a': max(counts, default=0),
              'a_records_without_candidates': counts.count(0),
              'sample_a_records': len(truth), 'sample_true_pairs': total,
              'candidate_recall_at_k': {str(k): found[k]/total if total else None for k in cutoffs},
              'missed_sample_pairs': missed,
              'note': 'Sample measures retrieval coverage, not final precision/F1 or unseen-data guarantees.'}
    (output / 'inspection_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'missed_sample_pairs'}, indent=2))


if __name__ == '__main__':
    main()
