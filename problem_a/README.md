# Problem A — The Reconciler

This is a complete offline company-matching program for the two supplied registers.
It writes accepted pairs to `matches.csv`, with exactly two columns and no header.
Multiple matches per record are supported. There is no forced one-to-one assignment.

## Run

```sh
chmod +x run.sh
./run.sh register_a.csv register_b.csv matches.csv
python3 check_format.py matches.csv
```

Python 3.10+ and a POSIX shell are the only requirements. No internet, pip packages,
GPU, external service, or vector database is used. See `SETUP.md` for Windows,
evaluation, and optional retraining commands. Inference needs neither sample labels
nor the training script; `model.json` contains frozen coefficients and a threshold.

## Algorithm

1. **Normalize.** Preserve IDs; standardize case, punctuation, Unicode accents,
   dotted initialisms and common company abbreviations. Keep legal suffixes in the
   normalized full name but omit them from retrieval tokens. Preserve full-date
   versus year-only precision and both valid interpretations of ambiguous slash
   dates. Invalid dates supply no matching evidence.
2. **Retrieve candidates.** Index B by exact normalized name, uncommon words and
   deletion signatures for small spelling variations. Add city/year candidates.
   Rank these and keep 20, then union additional exact core-name, full-address and
   full-date candidates. Each auxiliary posting list is capped at 100. Missing
   country does not block retrieval. Registry references are not identity keys.
3. **Score.** A small logistic model combines character-bigram overlap, word
   overlap, first/last-word similarity, name length, and agreements/conflicts in
   country, city, incorporation date and address. Missing values are not agreements
   or conflicts. Exact bounds skip expensive fuzzy comparisons when their possible
   contribution cannot change the decision. Borderline pairs use the full score.
4. **Accept.** Emit every pair above the frozen threshold. All matches for an A
   record are allowed; unmatched records produce no rows. Candidate indices are
   deduplicated. Output is replaced atomically after a successful run.

## Evaluation and honest score estimates

`train.py` splits by **A ID**, so all true matches for one record stay together.
SHA256 of `solvendo-a-v1:` followed by the ID, first eight hex digits modulo ten,
assigns values below seven to development and the rest to validation.

The development partition has 1,738 A records and 1,147 true pairs. Model
coefficients and the threshold were fitted using development labels only. The
threshold maximizes development F1. Validation was evaluated after freezing them.

| Partition | Precision | Recall | F1 |
|---|---:|---:|---:|
| Development | 96.96% | 91.89% | 94.36% |
| Validation (762 A records, 502 true pairs) | 94.86% | 91.83% | 93.32% |
| All labeled records (includes development) | 96.31% | 91.87% | 94.04% |

The submission contains 31,183 pairs. On validation there are 461 true positives,
25 false positives and 41 false negatives. Predictions for A IDs outside the sample
are excluded from evaluation, not counted as false positives. Empty-B sample rows
represent unmatched A records and are included in the precision calculation.

**Limitations:** earlier normalization/retrieval work inspected the full sample,
so validation is not a completely untouched holdout. The all-labeled score includes
training data and is optimistic. `claims.json` uses validation estimates, not the
all-labeled score. No hidden-data score or optimality is guaranteed. Large name
changes, missing information and candidate caps can lose real matches. Runtime
also depends on hardware and the distribution of input values.

## Runtime and validation evidence

The complete required command was tested on Ubuntu through WSL using Python 3.14.4,
with CPU affinity restricted to one available core and the full 50,000 + 50,000
records. `benchmark_linux.json` records stage timings and
`benchmark_linux_time.txt` records external wall time and maximum resident memory.
The final complete command took **72.85 seconds wall time**, including Python
startup and file I/O, and used approximately **456 MiB maximum resident memory**.
Internal stages took 7.09 seconds loading, 0.28 seconds indexing, and 64.90 seconds
retrieving/scoring/writing. It scored 1,036,434 candidate pairs. The initial run
took 81.73 seconds before the decision-bound optimization; final output is
byte-for-byte identical (SHA256
`c125c8fd05da73453188be80e66f42e005b3aac8863a08a7f97611f1dbd64d5b`).

Thirteen focused tests cover normalization, ambiguous dates, typo retrieval,
multiple matches, missing information, sample-only scoring, auxiliary retrieval,
bounded/full-score equivalence, exact threshold ties, and headerless end-to-end output. The supplied
format checker passes. It validates format, not matching accuracy.

## Files

- `matches.csv`: final answer for the supplied inputs.
- `run.sh`, `matcher.py`, `prepare.py`, `model.json`: offline runtime.
- `claims.json`: expected scores and measurement caveats.
- `evaluate.py`, `train.py`: reproducible evaluation and model training.
- `training_report.json`, `evaluation_report.json`: measured accuracy.
- `SETUP.md`: setup and commands.
- `test_prepare.py`, `test_matcher.py`, `check_format.py`: tests and format checker.
- See `../reconstructed_prompts.md` for retrospective prompt examples; chat transcripts are omitted.

`prepare.py` also retains the optional detailed inspection/candidate-export command
from the first development stage. Its `artifacts` directory is diagnostic and is
excluded from the submission archive. The final matcher does not read those files.

This folder contains Problem A. The combined submission includes Problem B in the
sibling `problem_b` folder. Its input `claims.json` is separate from the score
estimates in this folder.
