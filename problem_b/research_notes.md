# Research notes

Assessment cutoff: 2026-12-04. Access date: 2026-12-05.

The `primary_source` field of each answer gives the specific source used. The
following notes document interpretation and search limits rather than replace the
one-line submitted answers. No private document was obtained or invented.

## Temporal and source controls

The live UNTC pages displayed status on 5 December. Their participant dates were
checked for December changes: the BBNJ entries found were dated 2-3 December, and
no 5 December action was found in the relevant lists. Historical events were checked
against dated notifications or organizational records. These live links are not
archived snapshots and can change after submission; the access date and decisive
observations are recorded in `answers.json`.

For membership counts, the distinction between a signature and a binding instrument
was preserved. Regional organizations were not silently counted as states. For
Tonga, the depositary notification also distinguishes accession from the later date
on which the treaty became binding for that country.

## Close reading: c-09

[Article 126](https://legal.un.org/icc/statute/99_corr/cstatute.htm) supplies an
entry-into-force formula, not a fixed calendar date. The date in the claim is the
actual commencement date, but attributing that explicit date to the article is
incorrect. The verdict applies to the full statement as written. Confidence is
slightly lower because a loose paraphrase could be interpreted differently.

## Unverifiable claims: search boundaries

### c-04: alleged Hungarian internal legal assessment

Searched for the alleged internal assessment and reviewed the public decision
[ICC-01/18-462](https://www.icc-cpi.int/sites/default/files/CourtRecords/0902ebd180c2a33e.pdf),
including paragraphs 9-16 and 30. It is evidence about court proceedings, not proof
that a separate governmental assessment was commissioned with the alleged conclusion.
Article 127's legal rule cannot establish who commissioned a document or what it said.

### c-12: private WTO majority

Consulted the [General Council portal](https://www.wto.org/english/thewto_e/gcounc_e/gcounc_e.htm)
and searched for the claimed accession/sanctions discussion. The claim identifies
neither the meeting date nor a minute, participant list or document. No public
primary record establishing the alleged private majority was located. This is not
a conclusion that the private conversation definitely did not happen.

### c-18: actual staffing versus budget proposals

Reviewed [A/80/6 (Sect. 8)](https://digitallibrary.un.org/record/4081129/files/A_80_6_%28Sect._8%29-EN.pdf)
and [A/80/400](https://digitallibrary.un.org/record/4090039/files/A_80_400-EN.pdf),
particularly the latter's Office of Legal Affairs section, pp. 110-114. Proposed
post reductions and office-level totals do not establish actual Treaty Section
headcount before and after the claimed liquidity measures. The claim gives no
baseline date, staffing return or specific budget paragraph. Confidence is lower
here because more detailed administrative records could resolve the question.

Searches included `Treaty Section 2026 staffing`, `Treaty Section 2026 liquidity`,
and `Treaty Section abolishment`, restricted to UN sources where appropriate.

### c-23: unspecified confidential IAEA annex

Searched for the alleged annex and the November 2026 Board material. The
[public Quad statement](https://www.gov.uk/government/speeches/quad-statement-to-iaea-board-of-governors-november-2026)
was reviewed as context only. Direct access to an attempted IAEA report URL failed.
The claim supplies neither a report identifier nor an authenticated annex. No
public primary source establishing the alleged timetable was located; a statement
about a report is not a substitute for reading the annex.

### c-27: private draft withdrawn before tabling

[A/RES/80/54](https://digitallibrary.un.org/record/4095930/files/A_RES_80_54-EN.pdf)
was checked for conference context. Searches for a privately circulated withdrawn
draft produced no authenticated document or public record establishing the claim.
The UNODA conference page could not be retrieved through the research tool. A
conference mandate cannot prove an unrecorded private circulation or withdrawal.

### c-29: closed-versus-open BBNJ session count

Reviewed the official proceedings report
[A/CONF.232/2023/5](https://documents.un.org/api/symbol/access?l=en&s=a%2Fconf.232%2F2023%2F5&t=pdf),
paragraphs 12-22. It discusses informal negotiations and harmonization work but
does not provide the complete, consistently classified session tally needed for
the claim. No such tally was located. The verdict does not infer a ratio from the
mere existence of closed discussions.

## Confidence and expected score

Direct, explicit historical records receive the highest confidence. Live counts
and potentially ambiguous attribution receive slightly less. Unverifiable verdicts
reflect the quality and limits of the public-source search and are not assigned
certainty. `calculate_expectations.py` makes the subjective expected-score arithmetic
auditable. Actual correctness and actual Brier loss require the withheld answer key.
