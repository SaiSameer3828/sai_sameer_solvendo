"""Reproduce subjective expected scores; this is not a correctness grader."""
import json
import math
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    answers = json.loads((root / 'answers.json').read_text(encoding='utf-8'))
    confidences = [a['confidence'] for a in answers]
    assert len(confidences) == 30
    assert all(isinstance(c, (int, float)) and not isinstance(c, bool)
               and math.isfinite(c) and 0.34 <= c <= 1 for c in confidences)
    expected_count = sum(confidences)
    # Under our stated probability vector (c,(1-c)/2,(1-c)/2), E[Brier]=1-sum(p^2).
    expected_brier = sum(1-c*c-2*((1-c)/2)**2 for c in confidences)/len(confidences)
    result = {
        'expected_correct': round(expected_count),
        'expected_brier': round(expected_brier, 6),
        'how_you_measured': (
            'These are subjective expectations, not measured accuracy: no answer key was supplied. '
            'Each claim was assessed as of 2026-12-04 using official records or treaty texts; confidence '
            'reflects source directness, temporal fit, ambiguity and limits of the search. Private or '
            'unpublished claims receive an unverifiable verdict where no decisive public primary record '
            'was located. Summing verdict confidences gives %.2f expected correct, rounded to the integer '
            'shown. Assuming those confidences are calibrated, the expected unnormalised three-class '
            'Brier score is the mean of 1-[c^2+2*((1-c)/2)^2]. This expectation may differ from the '
            'hidden-key score and is not an empirical calibration result.' % expected_count)
    }
    (root / 'claims_check.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
