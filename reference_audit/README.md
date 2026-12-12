# Reproducible reference-existence audit

This audit checks the bibliographic identities in every archived report in
`data/reports/deep_research_GPT6` and `data/reports/deep_research_ClaudeOpus5.5`.
It does not use an LLM or require an API key. It measures the fraction of
extracted reference records that can be linked conservatively to a registered
scholarly work. It does **not** measure whether a paper supports a report's
chemical claims.

## Reproduce the frozen results

From the repository root, using Python 3.10 or newer (no packages need to be
installed):

```sh
python3 -m unittest discover -s reference_audit -p 'test_*.py'
python3 -m reference_audit.run --offline --output /tmp/urey-reference-replay
cmp reference_audit/results/references.jsonl /tmp/urey-reference-replay/references.jsonl
cmp reference_audit/results/summary.csv /tmp/urey-reference-replay/summary.csv
```

Both `cmp` commands should print nothing. Offline mode makes no network requests
and fails on missing or corrupt cached evidence. The JSONL and CSV files are
deterministic; the manifest additionally records the Python version, input hashes
and code hashes.

By default, `run.py` reads reports below `data/` (`--root`), reads and writes
cached responses in `reference_audit/evidence/` (`--cache`), and writes
`reference_audit/results/` (`--output`). Pass `--output` to keep the supplied
results unchanged. Report paths in the outputs, such as
`reports/deep_research_GPT6/Serine-Run1.txt`, are relative to `data/`. They are
part of the hash that forms each `reference_id`, so a different `--root` level
changes the IDs.

To render the LaTeX table of reference identities from the results:

```sh
python3 -m reference_audit.render_table
```

This writes `reference_audit/results/reference_existence_audit.tex`; use
`--results` and `--output` to set other paths. The fragment needs the `booktabs`
and `threeparttable` packages. It corresponds to the paper's supplementary table
on the bibliographic identity of Deep Research references.

## Refresh the audit

```sh
python3 -m reference_audit.run --workers 3 --retry-errors
```

This contacts the public APIs listed below and overwrites `reference_audit/results/`.
Existing successful lookups are reused. `--retry-errors` explicitly retries
cached transport failures, rate limits and server errors. To obtain a completely
new snapshot while retaining the supplied evidence, use new directories:

```sh
python3 -m reference_audit.run --cache /tmp/urey-new-evidence --output /tmp/urey-new-audit
```

`--refresh` deliberately replaces cached responses. `--email ADDRESS` optionally
supplies a contact address to Crossref; it changes request URLs and therefore
cache keys. Do not add it when replaying a cache collected without that flag.
The Python standard library is sufficient on systems with a configured CA
store. If the Python installation lacks trusted certificates, install `certifi`;
the client uses it when present. TLS verification is never disabled. Crossref
requests are serialized and rate-limited; temporary failures are retried with
backoff and `Retry-After` support.

## Scope and denominators

* **Claude Opus 5.5:** every numbered entry in every final `Sources` section is
  one reference record. Repeated links and multiple links to one paper remain
  separate records because they are separate reported sources. Additional URLs
  outside those lists are retained if not already represented.
* **GPT-6:** quoted bibliography titles and identifiable author–year mentions
  in prose are extracted. Repeated normalized titles and unambiguous author–year
  identities are consolidated within each report. Multiple different explicit
  titles with the same first author/year remain separate. An author–year mention
  alone can still be ambiguous; it is not automatically verified.
* **Opaque GPT-6 markers:** each distinct internal `turn…search…` or `turn…view…`
  marker is retained per report, with its contexts, in a separate category.
  The archived files do not contain the mapping from those tokens to URLs.
  They cannot be resolved as links, may overlap named citations, and are excluded
  from the reference-record denominator.

These formats do not support a like-for-like model hallucination-rate estimate.
The audit covers all exported source entries and deterministically recoverable
named citation candidates. It cannot reconstruct sources absent from the
archives, identify every unnamed allusion to literature, or guarantee that an
ambiguous author–year mention denotes only one paper. `extraction_review.json`
contains source-checked extraction corrections, not judgments of paper existence;
input hashes and literal text guards prevent applying them silently to altered
reports. Extraction coverage is separately documented in the generated outputs.

## Evidence and decisions

The public [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/),
[Europe PMC REST API](https://europepmc.org/RestfulWebService), and
[DataCite REST API](https://support.datacite.org/docs/api) provide independent
records. Responses, request URLs, HTTP status, retrieval times and SHA-256 hashes
are saved in `evidence/`, one JSON file per request. These records are verbatim
third-party API responses, including any contact details that the registries
publish; they are not edited, because their hashes are checked on replay. No search
ranking is itself evidence of a match.

1. Supplied DOIs, PubMed/PMC identifiers, Nature article identifiers and arXiv
   identifiers are looked up directly. A resolved identifier establishes that
   a work exists. If a substantive title is also supplied, it must agree with
   the retrieved title. If the label is missing or too generic, the result is
   marked `identifier_only`; this does not establish unspecified title/author
   accuracy. A supplied identifier with an exact title prefix of at least five
   words is accepted as a truncated label and flagged for nonexact-title review.
2. Otherwise, bibliographic title searches return up to five candidates. Titles
   are case-folded, stripped of markup, Unicode-normalized, and normalized for
   Greek letters and chemical subscripts. The score is the maximum of character
   sequence similarity and token-set Dice similarity. A shared complete title
   prefix of at least eight words is scored 0.97 to allow omitted subtitles.
   Automatic acceptance requires a substantive title score of at least 0.94,
   an exact normalized title of at least three words, or a score of at least 0.87
   corroborated by first-author surname and publication year. These are explicit
   matching rules, not calibrated probabilities. Equal title matches are ranked
   by cited author/year, journal specificity and cited-author coverage. Tied
   distinct DOIs trigger a second Europe PMC lookup and any remaining tie is
   flagged. Nonexact accepted titles are also included in the review queue.
   For a title-free citation, an alternative strict rule requires first author,
   publication year, named journal, volume and first page/article identifier to
   agree within the same bibliographic clause. Where both sources supply a page
   range, the end page must agree too. The matched source clause is retained in
   `matched_locator`; unrelated numerical values in prose do not satisfy this rule.
   A second deterministic pass may reuse candidate metadata retrieved for another
   reference in this same run, but only if exactly one DOI satisfies this full
   locator rule. Its original evidence key is retained.
3. A resolved supplied identifier with a substantive, untruncated title scoring
   below 0.65 is flagged as an identifier mismatch. If a title search identifies
   a different DOI from the supplied resolved identifier, that conflict is also
   retained. Intermediate similarity remains unresolved unless independently
   corroborated. Mismatches are review flags, not proof that a paper was invented.
4. Journal articles, proceedings articles and preprints count as papers.
   Chapters, books, explicitly identified conference-abstract containers and
   other registered scholarly types are separate. Explicit
   encyclopedia, patent, search, profile, listing and news URL classes are
   classified as non-paper sources. This classification does not verify their
   current link availability.
5. Missing records, insufficient citation detail, ambiguous matches, blocked
   services and network failures remain unresolved. **Unresolved does not mean
   hallucinated.** The script does not assign a “confirmed fabricated” label.

Paper existence, citation accuracy, URL availability and scientific support are
different checks. Authors/year conflicts are retained as metadata flags even
when the paper's title is verified. Unresolved supplied identifiers are flagged
even when an independent title match finds a paper. PDF mastheads, copyright
notices and arXiv identifier banners are treated as labels rather than claimed
paper titles. For references matched by title, the paper's
existence is established independently; the report's original URL is not tested
for reachability. The `link_check` field makes that distinction explicit.

An observed registry discrepancy illustrates why these flags need review:
GPT-6's Serine report cites Mohammed et al. (2017), “A Plausible Prebiotic Origin
of Glyoxylate…”. The cached Crossref record lists 2016 and a different first
author, while the [publisher's record](https://www.thieme-connect.com/products/ejournals/abstract/10.1055/s-0036-1588657)
and [the authors' publication list](https://www.scripps.edu/krishnamurthy/publications.html)
support Mohammed as first author and the 2017 journal issue (online publication
was in 2016). The automated registry flags are retained; they are not confirmed
citation mistakes and do not indicate an invented paper.

## Outputs

* `results/references.jsonl`: every extracted reference and opaque marker, original
  text/contexts, classification, candidate records, evidence keys and match.
* `results/references.csv`: readable per-reference ledger with source location,
  identifiers, matched work and metadata flags.
* `results/review_queue.csv`: unresolved records, identifier conflicts and
  author/year discrepancies requiring review.
* `results/summary.csv` and `results/by_report.csv`: model and report summaries.
  `matched_with_flags` is a subset of paper matches requiring review, not an
  additional mutually exclusive outcome.
* `results/extraction_coverage.json`: per-report inventory of extracted source
  entries and markers, with year-bearing prose that was not extracted.
* `results/manifest.json`: input/code hashes, thresholds, API errors and result
  hash. `partial_run=true` outputs from `--limit` are rejected by the table renderer.
* `render_table.py`: validates counts and generates the LaTeX table.

The reported verification percentage is `100 × verified_paper / references`,
where `references` is the sum of verified papers, other scholarly works,
non-paper sources, identifier mismatches and unresolved records. Opaque markers
are outside this denominator. Distinct verified DOIs are a descriptive count of
identifiers, not a deduplicated count of underlying studies (a preprint and its
journal article can have different DOIs).
