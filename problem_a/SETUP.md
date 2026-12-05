# Offline setup and execution

## Requirements

- Linux with a POSIX shell and Python 3.10 or newer.
- No pip packages, models to download, internet connection, GPU, or database.
- The bundled `model.json` is a small locally trained coefficient file. It is read
  directly; no training or sample answer key is needed to run the matcher.

Python must be installed on the machine before offline execution. Check with
`python3 --version`. No other installation is required. Keep `matcher.py`,
`prepare.py`, `model.json`, and `run.sh` in the same directory.

## Required submission command

From this directory, with the two input files available at the given paths:

```sh
chmod +x run.sh
./run.sh register_a.csv register_b.csv matches.csv
```

Input/output paths can be absolute or relative to the caller's current directory.
The launcher resolves its own code and model relative to its own location and
quotes filenames containing spaces. The program uses one available CPU core and
one process. `matches.csv` has exactly two columns, no header, and one row per
accepted A/B pair. It permits multiple matches and emits no rows for unmatched A
records. Repeating a run replaces the requested output file.

To run from the original supplied folder:

```sh
./problem_a/run.sh register_a.csv register_b.csv problem_a/matches.csv
```

On Windows:

```powershell
python problem_a/matcher.py register_a.csv register_b.csv problem_a/matches.csv
```

## Verify output and reproduce evaluation

```sh
python3 check_format.py matches.csv
python3 evaluate.py /path/to/sample_key.csv matches.csv --output-dir .
python3 -m unittest discover -s . -p 'test_*.py'
```

The evaluator restricts predictions to labeled A IDs, counts all true matches for
each sampled A record, and includes sampled records with no true matches. It writes
`evaluation_report.json` and the required Problem A `claims.json`.

## Reproduce model training (optional; not part of inference)

```sh
python3 train.py /path/to/register_a.csv /path/to/register_b.csv /path/to/sample_key.csv --output-dir . --top-k 20
```

Training uses a deterministic split by A ID and only development labels. It writes
`model.json`, `training_report.json`, and `development_errors.csv`. The threshold
maximizes development F1; validation is reported only after the model is frozen.
Minor floating-point differences across platforms can change the last decimal of
coefficients. Use the bundled model to reproduce the submitted predictions.

## Submission scope

This folder contains Problem A only. The sibling `problem_b/claims.json` belongs
to Problem B and is not used by this program. Both problems are included in the
combined repository and ZIP. Do not submit the preparation-stage
`artifacts/candidates.csv` as an answer.
