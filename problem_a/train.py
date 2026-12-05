"""Reproduce the development-only model and threshold. No validation labels used."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import random
import time

from matcher import FEATURE_NAMES, MatchingIndex, features, load_records, probability
from prepare import pin_one_core


def is_development(aid):
    return int(hashlib.sha256(('solvendo-a-v1:' + aid).encode()).hexdigest()[:8], 16) % 10 < 7


def read_truth(path):
    truth = {}
    with open(path, encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            truth.setdefault(row['a_record_id'], set())
            if row['b_record_id']:
                truth[row['a_record_id']].add(row['b_record_id'])
    return truth


def metrics(tp, predicted, actual):
    precision = tp / predicted if predicted else 0.0
    recall = tp / actual if actual else 0.0
    return {'true_positives': tp, 'false_positives': predicted-tp, 'false_negatives': actual-tp,
            'precision': precision, 'recall': recall,
            'f1': 2*tp/(predicted+actual) if predicted+actual else 0.0}


def fit(examples, epochs=24):
    # Small deterministic logistic model; all features are in [0,1].
    weights = [0.0] * len(FEATURE_NAMES)
    weights[0] = -4.0
    rng = random.Random(20261205)
    order = list(range(len(examples)))
    for epoch in range(epochs):
        rng.shuffle(order)
        rate = 0.08 / (1 + epoch * 0.15)
        for idx in order:
            values, label, _, _ = examples[idx]
            error = label - probability(values, weights)
            for j, value in enumerate(values):
                weights[j] += rate * (error * value - (0.00002 * weights[j] if j else 0))
    return weights


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('register_a')
    parser.add_argument('register_b')
    parser.add_argument('sample_key')
    parser.add_argument('--output-dir', default=str(Path(__file__).parent))
    parser.add_argument('--top-k', type=int, default=20)
    args = parser.parse_args()
    pin_one_core()
    start = time.perf_counter()
    truth = {aid: bids for aid, bids in read_truth(args.sample_key).items() if is_development(aid)}
    a, b = load_records(args.register_a), load_records(args.register_b)
    index = MatchingIndex(b)
    examples = []
    for row in a:
        aid = row['record_id']
        if aid not in truth:
            continue
        for i in index.retrieve(row, args.top_k):
            bid = b[i]['record_id']
            examples.append((features(row, b[i]), int(bid in truth[aid]), aid, bid))
    print('Training on', len(truth), 'A records and', len(examples), 'candidate pairs', flush=True)
    weights = fit(examples)
    scored = sorted(((probability(x, weights), y, aid, bid) for x, y, aid, bid in examples), reverse=True)
    actual = sum(map(len, truth.values()))
    tp, predicted, best = 0, 0, (-1.0, 1.0, None)
    for i, (score, label, aid, bid) in enumerate(scored):
        tp += label
        predicted += 1
        if i+1 < len(scored) and scored[i+1][0] == score:
            continue
        result = metrics(tp, predicted, actual)
        if result['f1'] > best[0]:
            best = (result['f1'], score, result)
    model = {'version': 1, 'feature_names': FEATURE_NAMES, 'weights': weights,
             'threshold': best[1], 'top_k': args.top_k,
             'training': 'SHA256(solvendo-a-v1: + A ID), first 8 hex digits modulo 10 < 7; development A IDs only; threshold maximizes development F1.'}
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'model.json').write_text(json.dumps(model, indent=2), encoding='utf-8')
    report = {'development_a_records': len(truth), 'development_true_pairs': actual,
              'candidate_recall': sum(y for _, y, _, _ in examples) / actual,
              'selected_threshold': best[1], 'development_metrics': best[2],
              'seconds': time.perf_counter()-start,
              'note': 'Development scores include tuning optimism. Validation is evaluated separately after freezing model.'}
    (out / 'training_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    with (out / 'development_errors.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['a_record_id', 'b_record_id', 'score', 'true_match', 'predicted_match'])
        for score, label, aid, bid in scored:
            accepted = score >= best[1]
            if accepted != bool(label):
                writer.writerow([aid, bid, score, label, int(accepted)])
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
