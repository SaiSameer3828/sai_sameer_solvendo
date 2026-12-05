# Problem B - The Verifier

`answers.json` contains one verdict, confidence, primary-source reference and
one-line explanation for each of the 30 supplied claims. All claims are judged as
of **4 December 2026**. Research was performed on **5 December 2026**.

## Files and checks

- `claims.json`: unchanged assessment input.
- `answers.json`: submission answers.
- `claims_check.json`: expected correct count and expected Brier score.
- `research_notes.md`: source selection, search limitations and ambiguous cases.
- `check_format.py`: supplied checker with comments removed; checking logic unchanged.
- `calculate_expectations.py`: reproducible subjective score calculation.

From this directory:

```sh
python3 check_format.py answers.json claims.json
python3 calculate_expectations.py
```

Both commands use only the Python standard library and work offline. Verification
of source links requires internet access. The checker validates structure, not truth.

The PDF's example misspells `confidence` as `confiddence`; this submission uses
`confidence`, matching the prose requirements and supplied format checker.

## Method

The decisive sources are UN depositary records and notifications, the treaty text,
and the WTO/NATO records maintained by the organizations responsible for membership.
News stories were used only as discovery leads, not as proof of a treaty fact.
For unverifiable claims, source references identify related public records searched;
they are explicitly not presented as proof of the alleged private event.

Confidence means the estimated probability that the selected **verdict** is correct.
For `unverifiable`, it does not mean the probability that the underlying allegation
is false. Missing public evidence is not itself a contradiction.

The expected scores are computed from those subjective probabilities, not from an
answer key. The Brier calculation uses the assessment's three-class, unnormalised
sum of squared errors. No claim of perfect accuracy or empirical calibration is made.
