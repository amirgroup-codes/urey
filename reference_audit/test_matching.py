import unittest

from reference_audit.run import classify_candidate, identifiers, nonpaper_reason, title_score, usable_title, clean_title


class MatchingTests(unittest.TestCase):
    def test_real_doi_cannot_validate_different_paper_title(self):
        row = {"title": "A production of amino acids under possible primitive earth conditions"}
        candidate = {"title": "Human exposure to pesticides and risk of cancer", "type": "journal-article"}
        self.assertIsNone(classify_candidate(row, candidate, direct=True)[0])

    def test_search_rank_without_title_cannot_validate_paper(self):
        row = {"title": "", "authors_hint": "Miller", "year": "1953"}
        candidate = {"title": "A production of amino acids under possible primitive earth conditions", "authors": ["Stanley Miller"], "year": 1953, "type": "journal-article"}
        self.assertIsNone(classify_candidate(row, candidate)[0])
        self.assertEqual(classify_candidate(row, candidate, direct=True)[0], "verified_paper")

    def test_book_chapter_is_not_paper(self):
        row = {"title": "The Strecker synthesis in the primitive ocean"}
        self.assertEqual(classify_candidate(row, dict(title=row["title"], type="book-chapter"))[0], "verified_other_scholarly")

    def test_greek_and_subscript_normalization(self):
        self.assertEqual(title_score("α-amino acids from H₂ and NH₃", "alpha amino acids from H2 and NH3"), 1)

    def test_nature_and_pmc_identifier_extraction(self):
        row = {"urls": ["https://www.nature.com/articles/nchem.2202", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9828492/"]}
        self.assertEqual(set(identifiers(row)), {("doi", "10.1038/nchem.2202"), ("epmc", "PMC9828492")})

    def test_article_and_profile_distinction(self):
        self.assertFalse(nonpaper_reason({"urls": ["https://www.researchgate.net/publication/123_Title"]}))
        self.assertEqual(nonpaper_reason({"urls": ["https://www.researchgate.net/scientific-contributions/Somebody"]}), "profile_or_listing")

    def test_pdf_headers_are_not_claimed_paper_titles(self):
        self.assertFalse(usable_title("arXiv:1506.06740v1 [astro-ph.EP] 22 Jun 2015"))
        self.assertFalse(usable_title("G EO C H E M I S T R Y Copyright © 2019 The Authors"))
        self.assertFalse(usable_title("Life 2013, 3, 421-448; doi:10.3390/life3030421 life ISSN 2075-1729"))
        self.assertFalse(usable_title("Proc. Natl. Acad. Sci. USA Vol. 92, pp. 11904-11906, December 1995 Chemistry"))
        self.assertFalse(usable_title("382 BIOCHEMISTRY: NEWTON AND SNELL PROC. N. A. S."))
        self.assertFalse(usable_title(clean_title("382 BIOCHEMISTRY: NEWTON AND SNELL PROC. N. A. S.")))

    def test_doi_and_platform_annotations_are_not_title_words(self):
        self.assertEqual(clean_title("The protometabolic nature of prebiotic chemistry - Chemical Society Reviews (RSC Publishing) DOI:10.1039/D3CS00594A"), "The protometabolic nature of prebiotic chemistry")
        self.assertEqual(clean_title("Prebiotic Systems Chemistry DOI: 10.1002/anie.201300321"), "Prebiotic Systems Chemistry")

    def test_dated_pdf_title_fragment_with_direct_identifier(self):
        row = {"title": "30 June 2020 Prebiotic Synthesis of Cysteine Peptides That"}
        candidate = {"title": "Prebiotic Synthesis of Cysteine Peptides That Catalyze Peptide Ligation in Neutral Water", "type": "journal-article"}
        self.assertEqual(classify_candidate(row, candidate, direct=True)[0], "verified_paper")


if __name__ == "__main__":
    unittest.main()
