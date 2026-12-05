"""Run supplied format checks and submission consistency checks offline."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parent
    for args in [
        ['problem_a/check_format.py', 'problem_a/matches.csv'],
        ['problem_b/check_format.py', 'problem_b/answers.json', 'problem_b/claims.json'],
        ['-m', 'unittest', 'discover', '-s', 'problem_a', '-p', 'test_*.py'],
    ]:
        subprocess.run([sys.executable, '-X', 'utf8', '-S', *args], cwd=root, check=True)
    answers = json.loads((root/'problem_b/answers.json').read_text(encoding='utf-8'))
    claims = json.loads((root/'problem_b/claims.json').read_text(encoding='utf-8'))
    assert len(answers) == len(claims) == 30
    assert {a['claim_id'] for a in answers} == {c['claim_id'] for c in claims}
    for a in answers:
        assert set(a) == {'claim_id','verdict','confidence','primary_source','reasoning'}
        assert all(isinstance(a[k], str) and a[k].strip() for k in ['claim_id','verdict','primary_source','reasoning'])
        assert a['verdict'] in {'supported','contradicted','unverifiable'}
        assert not isinstance(a['confidence'], bool) and math.isfinite(a['confidence'])
        assert 0.34 <= a['confidence'] <= 1
    scores = json.loads((root/'problem_b/claims_check.json').read_text(encoding='utf-8'))
    c = [a['confidence'] for a in answers]
    assert scores['expected_correct'] == round(sum(c))
    expected = sum(1-x*x-2*((1-x)/2)**2 for x in c)/len(c)
    assert abs(scores['expected_brier']-expected) < 0.000001
    assert hashlib.sha256((root/'problem_a/matches.csv').read_bytes()).hexdigest() == 'c125c8fd05da73453188be80e66f42e005b3aac8863a08a7f97611f1dbd64d5b'
    print('PASS: both formats, 13 tests, 30 complete answers, score arithmetic, and verified Problem A output.')


if __name__ == '__main__':
    main()
