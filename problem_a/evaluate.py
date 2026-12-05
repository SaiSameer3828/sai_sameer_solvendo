"""Evaluate only labeled A IDs; predictions for other A IDs are unknown, not false."""
import argparse
import csv
import json
from pathlib import Path

from train import is_development, metrics, read_truth


def evaluate(truth, predictions, selected):
    actual = {(aid, bid) for aid in selected for bid in truth[aid]}
    predicted = {(aid, bid) for aid, bid in predictions if aid in selected}
    return {'a_records': len(selected), 'true_pairs': len(actual), 'predicted_pairs': len(predicted),
            **metrics(len(actual & predicted), len(predicted), len(actual))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sample_key')
    parser.add_argument('matches')
    parser.add_argument('--output-dir', default=str(Path(__file__).parent))
    args = parser.parse_args()
    truth = read_truth(args.sample_key)
    predictions = set()
    with open(args.matches, encoding='utf-8', newline='') as stream:
        for row in csv.reader(stream):
            if len(row) != 2 or not all(row):
                raise ValueError('Expected exactly two nonempty columns, without a header')
            pair = tuple(row)
            if pair in predictions:
                raise ValueError('Duplicate pair in predictions')
            predictions.add(pair)
    development = {aid for aid in truth if is_development(aid)}
    validation = set(truth) - development
    report = {'development': evaluate(truth, predictions, development),
              'validation': evaluate(truth, predictions, validation),
              'all_labeled': evaluate(truth, predictions, set(truth)),
              'total_output_pairs': len(predictions),
              'caveat': 'Model coefficients and threshold use development A IDs only. Earlier normalization and retrieval work inspected the whole sample; validation is not fully untouched. Hidden-data performance may differ.'}
    result = report['validation']
    claims = {'expected_precision': round(result['precision'], 6),
              'expected_recall': round(result['recall'], 6),
              'expected_f1': round(result['f1'], 6),
              'how_you_measured': 'Deterministic split by A record ID: SHA256 of solvendo-a-v1: followed by the ID, first eight hex digits modulo ten; values below seven form development, the remainder validation. Logistic coefficients and the F1-maximizing threshold were fitted only on development candidates and labels. These estimates are pair-level precision, recall and F1 on the 762 validation A records, including unmatched records and all their known matches; predictions outside labeled A IDs were excluded. Earlier preprocessing and retrieval design inspected the full sample, so this is not a fully untouched holdout. Sample size and unseen-data differences limit these estimates; they are not guaranteed hidden-test scores.'}
    # Keep the narrative correct if a different sample is used.
    claims['how_you_measured'] = claims['how_you_measured'].replace('762 validation', str(len(validation)) + ' validation')
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'evaluation_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (out / 'claims.json').write_text(json.dumps(claims, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
