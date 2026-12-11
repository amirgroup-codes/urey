"""High-precision regression cases for titleless bibliographic references."""
import unittest

from reference_audit.locators import locator_match, locator_evidence


LEUCINE_BIBLIO = ("Key primary studies underlying this assessment are Ring, Wolman, Friedmann & Miller (1972), "
                 "*Proceedings of the National Academy of Sciences*, **69**, 765–768; "
                 "Friedmann & Miller (1969), *Nature*, **221**, 1152–1153; "
                 "Marshall (1994), *Geochimica et Cosmochimica Acta*, **58**, 2099–2106;")


def row(author="Ring", year="1972", text=LEUCINE_BIBLIO, **kwargs):
    result = {"title": "", "authors_hint": author, "first_author": author,
              "year": year, "raw_citation": text, "contexts": []}
    result.update(kwargs)
    return result


def candidate(author="Ring", year=1972, **kwargs):
    result = {"author_families": [author], "year": year, "years": [year],
              "journal": "Proceedings of the National Academy of Sciences",
              "volume": "69", "pages": "765-768"}
    result.update(kwargs)
    return result


class LocatorTests(unittest.TestCase):
    def test_real_ring_1972_grouped_bibliography(self):
        self.assertTrue(locator_match(row(), candidate()))

    def test_real_marshall_1994_grouped_bibliography(self):
        self.assertTrue(locator_match(row("Marshall", "1994"), candidate("Marshall", 1994,
            journal="Geochimica et Cosmochimica Acta", volume="58", pages="2099-2106")))

    def test_attached_context_supplies_bibliographic_locator(self):
        r = row(text="Ring et al. (1972) described amino acid synthesis.",
                contexts=[{"text": LEUCINE_BIBLIO, "line": 204}])
        self.assertEqual(locator_evidence(r, candidate())["line"], 204)

    def test_never_borrow_locator_from_adjacent_semicolon_clause(self):
        self.assertFalse(locator_match(row("Marshall", "1994", "Marshall (1994), *Science*; "
            "Ring (1972), *Proceedings of the National Academy of Sciences*, 69, 765-768"),
            candidate("Marshall", 1994)))

    def test_never_match_experimental_numbers(self):
        self.assertFalse(locator_match(row("Marshall", "1994", "Marshall (1994, *Geochimica et Cosmochimica Acta*) "
            "heated the mixture to 58 degrees for 2099–2106 seconds."), candidate("Marshall", 1994,
            journal="Geochimica et Cosmochimica Acta", volume="58", pages="2099-2106")))

    def test_reject_wrong_first_author_year_volume_and_start_page(self):
        for changes in [{"author_families": ["Miller"]}, {"year": 1973, "years": [1973]},
                        {"volume": "169"}, {"pages": "766-768"}, {"journal": "Science"}]:
            with self.subTest(changes=changes):
                self.assertFalse(locator_match(row(), candidate(**changes)))

    def test_given_coauthor_cannot_substitute_for_first_author(self):
        self.assertFalse(locator_match(row(author="Ring", authors_hint="Ring, Wolman, Friedmann & Miller"),
                                       candidate(author="Miller")))

    def test_explicit_incorrect_range_end_rejected(self):
        self.assertFalse(locator_match(row(), candidate(pages="765-799")))

    def test_start_page_and_abbreviated_range_supported(self):
        self.assertTrue(locator_match(row(text="Ring (1972), PNAS 69:765."), candidate()))
        self.assertTrue(locator_match(row(text="Ring (1972), PNAS 69, 765–8."), candidate()))

    def test_article_identifier_supported(self):
        self.assertTrue(locator_match(row(text="Ring (1972), PNAS 69, e123456."),
                                       candidate(pages="", article_number="e123456")))

    def test_two_citation_years_before_locator_are_ambiguous(self):
        self.assertFalse(locator_match(row(text="Ring (1972), also Smith (1973), PNAS 69, 765-768."), candidate()))

    def test_existing_title_uses_separate_title_classifier(self):
        self.assertFalse(locator_match(row(title="Some title"), candidate()))

    def test_empty_registry_author_does_not_match_or_crash(self):
        self.assertFalse(locator_match(row(), candidate(author_families=[], authors=[""])))


if __name__ == "__main__":
    unittest.main()
