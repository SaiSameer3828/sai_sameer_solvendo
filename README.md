# Solvendo Internship 2026 - Sai Sameer

Final submissions for both assessment problems are in separate folders.

| Problem | Answer files | Supporting files |
|---|---|---|
| A - The Reconciler | [`matches.csv`](problem_a/matches.csv), [`claims.json`](problem_a/claims.json) | Offline launcher, source, frozen model, tests, input CSVs, evaluation and Linux benchmark reports |
| B - The Verifier | [`answers.json`](problem_b/answers.json), [`claims_check.json`](problem_b/claims_check.json) | Original claims, supplied checker, research notes and expected-score calculation |

## Problem A

From the repository root on Linux, with Python 3.10+:

```sh
chmod +x problem_a/run.sh
./problem_a/run.sh problem_a/register_a.csv problem_a/register_b.csv problem_a/matches.csv
```

The verified baseline is retained: 31,183 pairs, 72.85 seconds measured wall time
on one CPU core in Ubuntu/WSL, with no internet or third-party Python dependencies.
Validation precision/recall/F1 were 94.86% / 91.83% / 93.32%. These are sample
estimates, not hidden-test guarantees; preprocessing previously inspected the full
sample. Ten later experiments were not promoted because their final runtime and
validation gates were not completed before the experiment work was stopped.

See [Problem A documentation](problem_a/README.md) and [setup](problem_a/SETUP.md).

## Problem B

All 30 claims are assessed as of **4 December 2026**, with research on 5 December.
Each answer gives a verdict, confidence, primary-source reference, and a short
reason. Unsupported private-event claims are distinguished from claims directly
contradicted by public records. The expected score is subjective, not measured
against the withheld answers.

See [Problem B documentation](problem_b/README.md) and
[research notes](problem_b/research_notes.md).

## Validate and package

```sh
python3 validate_submission.py
python3 build_zip.py
```

The ZIP is written beside the repository as `sai_sameer.zip`. It contains the same
submission files under a `sai_sameer/` folder, excludes Git metadata and Python
caches, and records executable permissions for `run.sh`. `MANIFEST.json` records
SHA256 hashes for the submission files. Format checks do not establish answer accuracy.

## AI use

[Prompt history](prompt_history.md) contains the available user prompts and assistant
replies, including revisions and abandoned experiments. Tool outputs and internal
reasoning are omitted; the export cutoff is stated in the file. This submission
was developed with AI assistance, as encouraged by the assessment.

[Reconstructed prompt examples](reconstructed_prompts.md) provides 30 retrospective
examples in simple English. These are labelled examples, not the actual prompt history.
