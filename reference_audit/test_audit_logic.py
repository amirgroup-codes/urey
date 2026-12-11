"""Scientific guardrails for reference existence classification; no network."""
import unittest

from reference_audit.run import _audit_one, audit_one, author_year_match, candidate_rank, title_score


def record(title="Formation of amino acids under hydrothermal conditions", doi="10.1234/intended", **updates):
    result = {
        "doi": doi, "title": title, "authors": ["Jane Smith"],
        "author_families": ["Smith"], "year": 2020, "years": [2020],
        "type": "journal-article", "url": "https://doi.org/" + doi,
        "source": "fixture", "evidence_key": "fixture_evidence",
    }
    result.update(updates)
    return result


def citation(**updates):
    result = {
        "reference_id": "test", "title": "Formation of amino acids under hydrothermal conditions",
        "raw_citation": "Formation of amino acids under hydrothermal conditions",
        "urls": [], "dois": [], "authors_hint": "", "year": None,
        "extraction_kind": "bibliography",
    }
    result.update(updates)
    return result


class FakeClient:
    def __init__(self, direct=None, search=None):
        self.direct, self.search = direct or [], search or []
        self.keys, self.calls = [], []

    def begin_reference(self):
        self.keys = []

    def reference_evidence_keys(self):
        return self.keys

    def _answer(self, kind, value, answer):
        self.calls.append((kind, value))
        self.keys.append(kind + "_evidence")
        return answer

    def crossref_doi(self, value):
        return self._answer("doi", value, self.direct)

    def datacite_doi(self, value):
        return self._answer("datacite", value, self.direct)

    def europe_pmc_id(self, value):
        return self._answer("identifier", value, self.direct)

    def crossref_search(self, value):
        return self._answer("search", value, self.search)

    def europe_pmc(self, value):
        return self._answer("epmc_search", value, [])


class AuditLogicTests(unittest.TestCase):
    def test_unrelated_resolved_doi_is_mismatch(self):
        wrong = record("Observational constraints on distant galaxy clusters", doi="10.1234/wrong")
        client = FakeClient(direct=[wrong], search=[record()])
        result = _audit_one(citation(dois=["10.1234/wrong"]), client)
        self.assertEqual(result["status"], "identifier_mismatch")
        self.assertEqual(result["match"]["doi"], "10.1234/wrong")

    def test_partial_title_doi_conflict_cannot_be_hidden_by_search(self):
        wrong = record("Formation of nucleobases under hydrothermal conditions", doi="10.1234/wrong")
        self.assertGreaterEqual(title_score(citation()["title"], wrong["title"]), 0.65)
        self.assertLess(title_score(citation()["title"], wrong["title"]), 0.94)
        client = FakeClient(direct=[wrong], search=[record()])
        result = _audit_one(citation(dois=["10.1234/wrong"]), client)
        self.assertEqual(result["status"], "identifier_mismatch")
        self.assertEqual(result["alternate_match"]["doi"], "10.1234/intended")

    def test_no_lookup_results_are_unresolved_not_fabrication(self):
        client = FakeClient()
        result = audit_one(citation(dois=["10.1234/not-indexed"]), client)
        self.assertEqual(result["status"], "unresolved")
        self.assertTrue(result["evidence_keys"])

    def test_opaque_marker_never_invents_a_paper(self):
        client = FakeClient(search=[record()])
        result = _audit_one(citation(extraction_kind="opaque_source", source_ids=["turn0search0"]), client)
        self.assertEqual(result["status"], "opaque_source")
        self.assertEqual(client.calls, [])

    def test_nonpaper_profile_is_separate_from_scholarly_work(self):
        client = FakeClient(search=[record()])
        result = _audit_one(citation(urls=["https://www.researchgate.net/scientific-contributions/Example-123"]), client)
        self.assertEqual(result["status"], "nonpaper_source")
        self.assertEqual(client.calls, [])

    def test_source_types_separate_books_from_papers_and_preprints(self):
        for kind, expected in [("journal-article", "verified_paper"),
                               ("posted-content", "verified_paper"),
                               ("book-chapter", "verified_other_scholarly")]:
            with self.subTest(kind=kind):
                result = _audit_one(citation(), FakeClient(search=[record(type=kind)]))
                self.assertEqual(result["status"], expected)

    def test_similar_generic_short_title_is_not_sufficient(self):
        result = _audit_one(citation(title="Amino acid synthesis"),
                            FakeClient(search=[record(title="Amino acid biosynthesis")]))
        self.assertEqual(result["status"], "unresolved")

    def test_bibliographic_discrepancy_flags_preserve_existence(self):
        result = audit_one(citation(authors_hint="Jones", year=2015), FakeClient(search=[record()]))
        self.assertEqual(result["status"], "verified_paper")
        self.assertCountEqual(result["metadata_flags"], ["cited_year_differs", "cited_first_author_differs"])

    def test_common_given_name_is_not_author_agreement(self):
        self.assertFalse(author_year_match(citation(authors_hint="Jane Jones", year=2020), record()))

    def test_surname_substring_is_not_author_agreement(self):
        self.assertFalse(author_year_match(citation(authors_hint="Smithson", year=2020), record()))

    def test_surname_substring_gets_discrepancy_flag(self):
        result = audit_one(citation(authors_hint="Smithson", year=2020), FakeClient(search=[record()]))
        self.assertIn("cited_first_author_differs", result["metadata_flags"])

    def test_identifier_only_is_explicitly_labeled(self):
        result = _audit_one(citation(title="", dois=["10.1234/intended"]), FakeClient(direct=[record()]))
        self.assertEqual(result["status"], "verified_paper")
        self.assertEqual(result["reason"], "identifier_only")

    def test_equal_titles_prefer_cited_publication_year(self):
        row = citation(authors_hint="Smith", year=2020)
        previous_abstract = record(doi="10.1234/abstract", year=2019, years=[2019], type="proceedings-article")
        article = record(doi="10.1234/article")
        self.assertGreater(candidate_rank(row, article), candidate_rank(row, previous_abstract))
        result = _audit_one(row, FakeClient(search=[previous_abstract, article]))
        self.assertEqual(result["match"]["doi"], "10.1234/article")

    def test_equal_titles_prefer_cited_international_edition(self):
        row = citation(authors_hint="Smith", year=2020,
                       raw_citation="Smith (2020). Formation of amino acids under hydrothermal conditions. Angewandte Chemie International Edition.")
        german = record(doi="10.1234/german", journal="Angewandte Chemie")
        international = record(doi="10.1234/international", journal="Angewandte Chemie International Edition")
        self.assertGreater(candidate_rank(row, international), candidate_rank(row, german))
        result = _audit_one(row, FakeClient(search=[german, international]))
        self.assertEqual(result["match"]["doi"], "10.1234/international")

    def test_equal_titles_prefer_full_cited_author_coverage(self):
        row = citation(authors_hint="Smith; Jones; Cooper", year=2020)
        sparse = record(doi="10.1234/sparse")
        complete = record(doi="10.1234/complete", author_families=["Smith", "Jones", "Cooper"])
        self.assertGreater(candidate_rank(row, complete), candidate_rank(row, sparse))


if __name__ == "__main__":
    unittest.main()
