"""Network-free tests: python3 -m unittest reference_audit.test_metadata."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
import urllib.error
import io
import threading
import time

from reference_audit.metadata import EvidenceClient, OfflineCacheMiss, normalize_crossref, normalize_datacite


class MockResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return b'{"message": {"DOI": "10.1234/example", "title": ["Example paper"]}}'


class MetadataTests(unittest.TestCase):
    def test_offline_cache_miss_never_networks(self):
        with tempfile.TemporaryDirectory() as directory:
            client = EvidenceClient(directory, offline=True)
            with patch("urllib.request.urlopen", side_effect=AssertionError("network")):
                with self.assertRaises(OfflineCacheMiss):
                    client.get_json("https://example.org/missing")

    def test_online_evidence_replays_exactly(self):
        with tempfile.TemporaryDirectory() as directory:
            url = "https://example.org/works/10.1234/example"
            client = EvidenceClient(directory, min_interval=0)
            with patch("urllib.request.urlopen", return_value=MockResponse()) as network:
                first = client.get_json(url)
                second = client.get_json(url)
                self.assertEqual(network.call_count, 1)
            with patch("urllib.request.urlopen", side_effect=AssertionError("network")):
                replay = EvidenceClient(directory, offline=True).get_json(url)
            self.assertEqual(first, second)
            self.assertEqual(first, replay)
            self.assertEqual(first["sha256"], hashlib.sha256(first["response_text"].encode()).hexdigest())

    def test_corrupt_cache_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            client = EvidenceClient(directory, min_interval=0)
            with patch("urllib.request.urlopen", return_value=MockResponse()):
                evidence = client.get_json("https://example.org/a")
            path = Path(directory) / (evidence["cache_key"] + ".json")
            evidence["response_text"] = "modified"
            path.write_text(json.dumps(evidence))
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                EvidenceClient(directory, offline=True).get_json("https://example.org/a")

    def test_normalization_preserves_publication_year_variants(self):
        record = normalize_crossref({
            "DOI": "10.1000/ABC", "title": ["An <i>example</i> &amp; record"],
            "published-print": {"date-parts": [[2021, 2]]},
            "published-online": {"date-parts": [[2020, 12]]},
            "author": [{"given": "A.", "family": "Example"}],
        }, "cache")
        self.assertEqual(record["doi"], "10.1000/abc")
        self.assertEqual(record["years"], [2020, 2021])
        self.assertEqual(record["title"], "An example & record")
        self.assertEqual(record["author_families"], ["Example"])

    def test_pmc_queries_pmcid_field(self):
        with tempfile.TemporaryDirectory() as directory:
            client = EvidenceClient(directory)
            with patch.object(client, "europe_pmc", return_value=[]) as query:
                client.europe_pmc_id("PMC12345")
                query.assert_called_once_with("PMCID:PMC12345")

    def test_parallel_shared_url_fetched_once(self):
        with tempfile.TemporaryDirectory() as directory:
            client = EvidenceClient(directory, min_interval=0)
            url = "https://example.org/shared"
            def work(_):
                client.begin_reference()
                client.get_json(url)
                return client.reference_evidence_keys()
            with patch("urllib.request.urlopen", return_value=MockResponse()) as network:
                with ThreadPoolExecutor(max_workers=4) as pool:
                    keys = list(pool.map(work, range(4)))
            self.assertEqual(network.call_count, 1)
            self.assertEqual(keys, [[client.cache_key(url)]] * 4)

    def test_failed_request_is_attributed_and_replayable(self):
        with tempfile.TemporaryDirectory() as directory:
            client = EvidenceClient(directory, min_interval=0, retries=0)
            url = "https://example.org/missing"
            client.begin_reference()
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("test failure")):
                envelope = client.get_json(url)
            self.assertIsNone(envelope["status"])
            self.assertIn("test failure", envelope["error"])
            self.assertEqual(client.reference_evidence_keys(), [client.cache_key(url)])
            self.assertEqual(EvidenceClient(directory, offline=True).get_json(url), envelope)

    def test_datacite_arxiv_is_preprint(self):
        record = normalize_datacite({"id": "10.48550/arxiv.1234.5678", "attributes": {
            "url": "https://arxiv.org/abs/1234.5678", "publicationYear": 2020,
            "titles": [{"title": "An example"}], "types": {"resourceTypeGeneral": "Text"},
        }}, "key")
        self.assertEqual(record["type"], "posted-content")

    def test_html_200_without_scholarly_metadata_is_not_paper(self):
        class PageResponse(MockResponse):
            headers = {"Content-Type": "text/html"}
            def geturl(self):
                return "https://example.org/landing"
            def read(self, _size=-1):
                return b'<title>Some paper title</title><meta property="og:title" content="A paper">'
        with tempfile.TemporaryDirectory() as directory:
            client = EvidenceClient(directory, min_interval=0)
            with patch("urllib.request.urlopen", return_value=PageResponse()):
                self.assertEqual(client.page_metadata("https://example.org/landing"), [])
            self.assertEqual(EvidenceClient(directory, offline=True).page_metadata("https://example.org/landing"), [])

    def test_cached_transient_error_requires_explicit_retry_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            url = "https://example.org/transient"
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("temporary")):
                original = EvidenceClient(directory, retries=0, min_interval=0).get_json(url)
            with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected network")):
                self.assertEqual(EvidenceClient(directory).get_json(url), original)
                self.assertEqual(EvidenceClient(directory, offline=True, retry_errors=True).get_json(url), original)
            with patch("urllib.request.urlopen", return_value=MockResponse()) as network:
                repaired = EvidenceClient(directory, retry_errors=True, min_interval=0).get_json(url)
            self.assertEqual(network.call_count, 1)
            self.assertEqual(repaired["status"], 200)
            self.assertIsNone(repaired["error"])

    def test_retry_errors_does_not_retry_cached_404(self):
        with tempfile.TemporaryDirectory() as directory:
            url = "https://example.org/permanently-missing"
            failure = urllib.error.HTTPError(url, 404, "Not Found", {}, io.BytesIO(b"not found"))
            with patch("urllib.request.urlopen", side_effect=failure):
                original = EvidenceClient(directory, min_interval=0).get_json(url)
            with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected network")):
                self.assertEqual(EvidenceClient(directory, retry_errors=True).get_json(url), original)

    def test_retry_after_and_rate_headers_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            url = "https://example.org/rate-limited"
            failure = urllib.error.HTTPError(url, 429, "Too Many Requests", {
                "Retry-After": "90", "X-Rate-Limit-Limit": "10",
            }, io.BytesIO(b"rate limited"))
            client = EvidenceClient(directory, min_interval=0)
            with patch("urllib.request.urlopen", side_effect=[failure, MockResponse()]), patch.object(client, "_sleep") as sleep:
                result = client.get_json(url)
            sleep.assert_called_once_with(90)
            self.assertEqual(result["attempt_history"][0]["headers"]["x-rate-limit-limit"], "10")
            self.assertEqual(result["status"], 200)
            self.assertEqual(result["attempts"], 2)

    def test_crossref_concurrency_and_spacing(self):
        with tempfile.TemporaryDirectory() as directory:
            client = EvidenceClient(directory, min_interval=0)
            active, maximum, starts = 0, 0, []
            guard = threading.Lock()
            class SlowResponse(MockResponse):
                def __exit__(self, *args):
                    nonlocal active
                    with guard:
                        active -= 1
                    return False
                def read(self):
                    time.sleep(0.04)
                    return super().read()
            def open_mock(*args, **kwargs):
                nonlocal active, maximum
                with guard:
                    active += 1
                    maximum = max(maximum, active)
                    starts.append(time.monotonic())
                return SlowResponse()
            with patch("urllib.request.urlopen", side_effect=open_mock):
                with ThreadPoolExecutor(max_workers=2) as pool:
                    list(pool.map(client.get_json, ["https://api.crossref.org/test/a", "https://api.crossref.org/test/b"]))
            self.assertEqual(maximum, 1)
            self.assertGreaterEqual(starts[1] - starts[0], 0.98)


if __name__ == "__main__":
    unittest.main()
