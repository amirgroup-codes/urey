"""Regression checks for extraction errors that change the audit denominator."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from reference_audit.extract import (extract_report, extract_corpus, identifiers, _bibliographic_candidates,
                                     _merge_candidates, normalize, QUOTE, BIB_HEADING, HEADING)


class ExtractionTests(unittest.TestCase):
    def test_numbered_sources_keep_duplicates_and_nonpapers(self):
        text = '# Report\nText [1].\n## Sources\n1. [Paper title](https://doi.org/10.1000/example)\n2. [Same work](https://doi.org/10.1000/example)\n3. [Wikipedia](https://en.wikipedia.org/wiki/Test)\n'
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'Fixture.txt'; p.write_text(text)
            rows = extract_report(p, 'ClaudeOpus5.5', Path(d))
        self.assertEqual([r['source_number'] for r in rows], [1, 2, 3])
        self.assertEqual(rows[0]['dois'], ['10.1000/example'])
        self.assertEqual(rows[2]['urls'], ['https://en.wikipedia.org/wiki/Test'])

    def test_grouped_bibliography_splits_and_deduplicates_prose(self):
        lines = ['Miller (1953) reported a result.', '## Selected primary literature',
                 'Stanley L. Miller (1953), “A Production of Amino Acids Under Possible Primitive Earth Conditions,” *Science*. Stanley L. Miller (1957), “The Mechanism of Synthesis of Amino Acids by Electric Discharges,” *BBA*.']
        rows = _merge_candidates(_bibliographic_candidates(lines, 'GPT6', 'test.txt'))
        self.assertEqual(len(rows), 2)
        self.assertEqual({r['year'] for r in rows}, {'1953', '1957'})
        self.assertEqual(len(next(r for r in rows if r['year']=='1953')['contexts']), 2)
        merged = next(r for r in rows if r['year']=='1953')
        self.assertEqual(merged['line_start'], 1)
        self.assertEqual(merged['raw_citation_line'], 3)

    def test_page_number_is_not_publication_year(self):
        lines = ['## Key primary literature', '**Marshall, W. L. (1994), *Geochimica et Cosmochimica Acta* 58, 2099–2106, “Hydrothermal synthesis of amino acids.”**']
        rows = _bibliographic_candidates(lines, 'GPT6', 'test.txt')
        self.assertEqual(rows[0]['year'], '1994')
        self.assertTrue(rows[0]['authors_hint'].startswith('Marshall'))

    def test_semicolon_authors_and_distinct_same_year_titles(self):
        lines = ['## Primary literature cited',
                 '**Ring, D.; Wolman, Y.; Friedmann, N.; & Miller, S. L. (1972), “Prebiotic Synthesis of Hydrophobic and Protein Amino Acids.”**',
                 '**Ring, D.; Miller, S. L. (1972), “A separate hypothetical title for the same year.”**']
        rows = _merge_candidates(_bibliographic_candidates(lines, 'GPT6', 'test.txt'))
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r['authors_hint'].startswith('Ring') for r in rows))

    def test_opaque_tokens_are_separate_and_deduplicated(self):
        text = 'Smith (2020) studied it. citeturn123search0turn123view0\nRepeated. citeturn123search0'
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'Fixture.txt'; p.write_text(text)
            rows = extract_report(p, 'GPT6', Path(d))
        opaque = [r for r in rows if r['extraction_kind']=='opaque_source']
        self.assertEqual(len(opaque),2)
        self.assertEqual(len(next(r for r in opaque if r['source_ids']==['turn123search0'])['contexts']),2)
        self.assertTrue(all(not r['title'] for r in opaque))

    def test_encoded_and_parenthesized_doi(self):
        _, dois = identifiers('[Title](https://doi.org/10.1007%2FBF02109492) and DOI 10.1016/S0016-7037(00)00519-5.')
        self.assertEqual(dois, ['10.1007/bf02109492','10.1016/s0016-7037(00)00519-5'])

    def test_frontiers_xml_transport_suffix_is_host_specific(self):
        url = 'https://www.frontiersin.org/articles/10.3389/fmicb.2023.1257597/xml/nlm'
        self.assertEqual(identifiers(url)[1], ['10.3389/fmicb.2023.1257597'])
        self.assertEqual(identifiers(url.replace('www.frontiersin.org', 'example.org'))[1],
                         ['10.3389/fmicb.2023.1257597/xml/nlm'])

    def test_preprint_transport_versions_are_host_specific(self):
        for host, suffix in [('www.biorxiv.org', 'v1.full'), ('www.biorxiv.org', 'v4.full'),
                             ('biorxiv.org', '.full.pdf'), ('www.medrxiv.org', 'v2.full.pdf'),
                             ('medrxiv.org', 'v3')]:
            text = f'https://{host}/content/10.1101/2024.06.21.600004{suffix}'
            self.assertEqual(identifiers(text)[1], ['10.1101/2024.06.21.600004'])
        self.assertEqual(identifiers('https://doi.org/10.21203/rs.3.rs-870237/v1')[1],
                         ['10.21203/rs.3.rs-870237/v1'])
        self.assertEqual(identifiers('10.1101/2024.06.21.600004v1.full')[1],
                         ['10.1101/2024.06.21.600004v1.full'])
        self.assertEqual(identifiers('https://example.org/10.1101/2024.06.21.600004v1.full')[1],
                         ['10.1101/2024.06.21.600004v1.full'])

    def test_query_embedded_doi_excludes_following_parameters(self):
        text = '[Google Scholar](https://scholar.google.com/scholar_lookup?title=Paper&amp=&doi=10.1073%2Fpnas.1812098116&amp=&pmid=30804197)'
        urls, dois = identifiers(text)
        self.assertEqual(len(urls), 1)
        self.assertEqual(dois, ['10.1073/pnas.1812098116'])
        _, balanced = identifiers('DOI 10.1016/S0016-7037(00)00519-5.')
        self.assertEqual(balanced, ['10.1016/s0016-7037(00)00519-5'])

    def test_markdown_label_doi_and_target_url_are_separate(self):
        text = '[Nature Astronomy nature astronomy https://doi.org/10.1038/s41550-024-02472-9](https://science.gsfc.nasa.gov/sed/content/uploadFiles/publication_files/Glavin%20Dworkin%202025.pdf)'
        urls, dois = identifiers(text)
        self.assertEqual(urls, ['https://doi.org/10.1038/s41550-024-02472-9',
                               'https://science.gsfc.nasa.gov/sed/content/uploadFiles/publication_files/Glavin%20Dworkin%202025.pdf'])
        self.assertEqual(dois, ['10.1038/s41550-024-02472-9'])

    def test_apostrophe_particle_keeps_first_author_and_locator_context(self):
        lines = ["Nuevo et al. (2008) reported amino acids.",
                 "Key primary studies include Nuevo, Auger, Blanot & d'Hendecourt (2008), *Origins of Life and Evolution of Biospheres*, **38**, 37–56."]
        rows = _merge_candidates(_bibliographic_candidates(lines, 'GPT6', 'test.txt'))
        self.assertEqual(len(rows), 1)
        self.assertEqual({c['line'] for c in rows[0]['contexts']}, {1, 2})
        self.assertTrue(rows[0]['authors_hint'].startswith('Nuevo'))

    def test_every_final_bibliography_title_is_represented(self):
        root = Path(__file__).resolve().parents[1] / 'data'
        rows = extract_corpus(root)
        for path in sorted((root / 'reports/deep_research_GPT6').glob('*.txt')):
            titles = {normalize(r['title']) for r in rows if r['model']=='GPT6' and r['report'].endswith('/'+path.name)}
            bibliography = False
            for line_no, line in enumerate(path.read_text().splitlines(), 1):
                heading = HEADING.match(line)
                if heading:
                    bibliography = bool(BIB_HEADING.search(heading.group(1)))
                    continue
                if bibliography:
                    for quote in QUOTE.finditer(line):
                        self.assertIn(normalize(quote.group(1)), titles, f'{path.name}:{line_no}: {quote.group(1)}')

    def test_source_annotations_fail_after_source_change(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'Glutamine-Run1.txt'
            p.write_text('Changed report content')
            with self.assertRaisesRegex(ValueError, 'stale'):
                extract_report(p, 'GPT6', Path(d))

    def test_corpus_complete_sources_and_unique_ids(self):
        root = Path(__file__).resolve().parents[1] / 'data'
        rows = extract_corpus(root)
        self.assertEqual(len({r['report'] for r in rows}),40)
        self.assertEqual(sum(r['model']=='GPT6' and r['extraction_kind']!='opaque_source' for r in rows),366)
        self.assertEqual(len({r['reference_id'] for r in rows}),len(rows))
        self.assertEqual(sum(r['extraction_kind']=='numbered_source' for r in rows),941)
        self.assertEqual(sum(r['extraction_kind']=='opaque_source' for r in rows),347)
        for report in {r['report'] for r in rows if r['model']=='ClaudeOpus5.5'}:
            nums = [r['source_number'] for r in rows if r['report']==report]
            self.assertEqual(nums,list(range(1,len(nums)+1)))
        self.assertFalse(any(r['year']=='1958' for r in rows if r['model']=='GPT6' and r['extraction_kind']!='opaque_source'))


if __name__ == '__main__':
    unittest.main()
