"""Cached public bibliographic evidence, with an exact offline replay mode.

Only the Python standard library is required.  ``certifi`` is used when installed
to work around Python installations without a configured system CA bundle.
No API key or private credentials are read.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


class OfflineCacheMiss(RuntimeError):
    """The requested evidence is absent; offline mode never makes a request."""


def _text(value: Any) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", str(value or ""))).strip()


def _first(value: Any, default: str = "") -> str:
    return _text(value[0]) if isinstance(value, list) and value else default


def normalize_crossref(item: dict, evidence_key: str) -> dict:
    """Retain only the bibliographic fields needed for identity matching."""
    years = set()
    for field in ("published", "published-print", "published-online", "issued"):
        parts = item.get(field, {}).get("date-parts", [])
        if parts and parts[0] and isinstance(parts[0][0], int):
            years.add(parts[0][0])
    authors = item.get("author", [])
    return {
        "doi": str(item.get("DOI", "")).lower(),
        "title": _first(item.get("title")),
        "authors": [" ".join(filter(None, [a.get("given"), a.get("family")]))
                    or a.get("name", "") for a in authors],
        "author_families": [a.get("family", a.get("name", "")) for a in authors],
        "year": min(years) if years else None,
        "years": sorted(years),
        "type": item.get("type", "unknown"),
        "url": item.get("URL", ""),
        "source": "Crossref",
        "evidence_key": evidence_key,
        "journal": _first(item.get("container-title")),
        "volume": item.get("volume", ""),
        "issue": item.get("issue", ""),
        "pages": item.get("page", ""),
        "article_number": item.get("article-number", ""),
        "search_score": item.get("score"),
    }


def normalize_europe_pmc(item: dict, evidence_key: str) -> dict:
    year_text = str(item.get("pubYear", ""))
    year = int(year_text) if year_text.isdigit() else None
    author_list = item.get("authorList", {}).get("author", [])
    authors = [a.get("fullName", " ".join(filter(None, [a.get("firstName"), a.get("lastName")])))
               for a in author_list]
    if not authors and item.get("authorString"):
        authors = [a.strip() for a in item["authorString"].rstrip(".").split(",")]
    pub_types = item.get("pubTypeList", {}).get("pubType", [])
    lowered = {p.lower() for p in pub_types}
    if "preprint" in lowered or item.get("source") == "PPR":
        kind = "posted-content"
    elif "book" in lowered or "book chapter" in lowered:
        kind = "book-chapter" if "book chapter" in lowered else "book"
    elif item.get("source") in {"MED", "PMC"}:
        kind = "journal-article"
    else:
        kind = "unknown"
    source, identifier = item.get("source", ""), item.get("id", "")
    return {
        "doi": str(item.get("doi", "")).lower(),
        "title": _text(item.get("title")),
        "authors": authors,
        "author_families": [a.get("lastName", "") for a in author_list],
        "year": year,
        "years": [year] if year else [],
        "type": kind,
        "url": f"https://europepmc.org/article/{source}/{identifier}",
        "source": "Europe PMC",
        "evidence_key": evidence_key,
        "pmid": item.get("pmid", identifier if source == "MED" else ""),
        "pmcid": item.get("pmcid", identifier if source == "PMC" else ""),
        "journal": item.get("journalInfo", {}).get("journal", {}).get("title", item.get("journalTitle", "")),
        "publication_types": pub_types,
    }


def normalize_datacite(item: dict, evidence_key: str) -> dict:
    attrs = item.get("attributes", {})
    year = attrs.get("publicationYear")
    creators = attrs.get("creators", [])
    types = attrs.get("types", {})
    type_text = (str(types.get("resourceType", "")) + " " +
                 str(types.get("resourceTypeGeneral", ""))).lower()
    if "preprint" in type_text or "arxiv" in str(attrs.get("url", "")).lower():
        kind = "posted-content"
    elif "journal" in type_text or "article" in type_text:
        kind = "journal-article"
    elif "chapter" in type_text:
        kind = "book-chapter"
    elif "book" in type_text:
        kind = "book"
    else:
        kind = types.get("resourceTypeGeneral", "unknown").lower()
    titles = attrs.get("titles", [])
    return {
        "doi": str(attrs.get("doi", item.get("id", ""))).lower(),
        "title": _text(titles[0].get("title", "")) if titles else "",
        "authors": [c.get("name", "") for c in creators],
        "author_families": [c.get("familyName", "") for c in creators],
        "year": year, "years": [year] if isinstance(year, int) else [],
        "type": kind, "url": attrs.get("url", ""),
        "source": "DataCite", "evidence_key": evidence_key,
    }


class _CitationMetaParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.metadata: dict[str, list[str]] = {}

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag.lower() != "meta":
            return
        fields = dict(attrs)
        key = (fields.get("name") or fields.get("property") or "").lower()
        value = fields.get("content")
        if value and (key.startswith("citation_") or key.startswith("dc.")
                      or key.startswith("prism.")):
            self.metadata.setdefault(key, []).append(_text(value))


class EvidenceClient:
    """Retrieve JSON with persistent evidence, bounded retries and rate limiting.

    Cache files are named by SHA-256 of the exact URL; cached responses (including
    errors) are reused unless ``refresh=True``; ``retry_errors=True`` explicitly
    retries only transient cached failures when online. Each envelope retains the raw
    UTF-8 response text, its byte SHA-256, HTTP status and UTC retrieval time.
    Offline replay raises ``OfflineCacheMiss`` rather than silently returning no
    candidates.  Endpoint errors are also appended to ``errors`` for callers.
    """

    _request_lock = threading.Lock()
    _last_request = 0.0
    _crossref_lock = threading.Lock()
    _crossref_last_request = 0.0
    _crossref_not_before = 0.0
    _key_locks_guard = threading.Lock()
    _key_locks: dict[str, threading.Lock] = {}

    def __init__(self, cache_dir: str | Path, offline: bool = False,
                 refresh: bool = False, email: str | None = None,
                 timeout: float = 25, retries: int = 2,
                 min_interval: float = 0.34, retry_errors: bool = False):
        if offline and refresh:
            raise ValueError("offline and refresh cannot both be enabled")
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.offline, self.refresh, self.email = offline, refresh, email
        self.retry_errors = retry_errors
        self.timeout, self.retries, self.min_interval = timeout, retries, min_interval
        self.errors: list[dict] = []
        self.evidence_keys: set[str] = set()
        self._local = threading.local()
        self._cache_lock = threading.Lock()
        self.user_agent = "ASTRA-reference-audit/1.0 (public bibliographic verification)"
        if email:
            self.user_agent += f" (mailto:{email})"
        try:
            import certifi
        except ImportError:
            self.ssl_context = ssl.create_default_context()
        else:
            self.ssl_context = ssl.create_default_context(cafile=certifi.where())

    @staticmethod
    def cache_key(url: str) -> str:
        return hashlib.sha256(url.encode("utf-8")).hexdigest()

    def begin_reference(self) -> None:
        """Start per-thread attribution of every attempted evidence lookup."""
        self._local.keys = []

    def reference_evidence_keys(self) -> list[str]:
        return list(getattr(self._local, "keys", []))

    def _track_key(self, key: str) -> None:
        if not hasattr(self._local, "keys"):
            self._local.keys = []
        if key not in self._local.keys:
            self._local.keys.append(key)

    @classmethod
    def _key_lock(cls, key: str) -> threading.Lock:
        with cls._key_locks_guard:
            return cls._key_locks.setdefault(key, threading.Lock())

    def _rate_limit(self) -> None:
        with self._request_lock:
            delay = self.min_interval - (time.monotonic() - EvidenceClient._last_request)
            if delay > 0:
                time.sleep(delay)
            EvidenceClient._last_request = time.monotonic()

    @staticmethod
    def _transient_error(envelope: dict) -> bool:
        status = envelope.get("status")
        return bool(envelope.get("error")) and (
            status is None or status in {408, 429} or
            (isinstance(status, int) and 500 <= status <= 599))

    @staticmethod
    def _headers(headers: Any) -> dict:
        if not headers:
            return {}
        return {str(k).lower(): str(v) for k, v in headers.items()
                if str(k).lower().startswith(("x-rate-limit", "x-concurrency", "ratelimit"))
                or str(k).lower() in {"retry-after", "date", "x-api-pool"}}

    @staticmethod
    def _retry_delay(headers: Any, default: float) -> float:
        value = headers.get("Retry-After", "") if headers else ""
        if str(value).isdigit():
            return max(float(value), 0)
        if value:
            try:
                return max((parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds(), 0)
            except (TypeError, ValueError, OverflowError):
                pass
        return default

    @staticmethod
    def _sleep(delay: float) -> None:
        # Respect server-directed delays without any individual sleep >30 sec.
        deadline = time.monotonic() + delay
        while (remaining := deadline - time.monotonic()) > 0:
            time.sleep(min(remaining, 30))

    @contextmanager
    def _request_slot(self, url: str):
        if urllib.parse.urlsplit(url).hostname != "api.crossref.org":
            self._rate_limit()
            yield
            return
        # Crossref's public pool has a concurrency limit independent of its
        # request-rate limit. Hold this lock until the body has been read.
        with EvidenceClient._crossref_lock:
            deadline = max(EvidenceClient._crossref_last_request + 1.0,
                           EvidenceClient._crossref_not_before)
            self._sleep(max(0, deadline - time.monotonic()))
            self._rate_limit()
            EvidenceClient._crossref_last_request = time.monotonic()
            try:
                yield
            except urllib.error.HTTPError as exc:
                if exc.code == 429:
                    EvidenceClient._crossref_not_before = time.monotonic() + self._retry_delay(exc.headers, 10)
                raise

    def _record(self, envelope: dict) -> dict:
        self.evidence_keys.add(envelope["cache_key"])
        self._track_key(envelope["cache_key"])
        if envelope.get("error"):
            self.errors.append({key: envelope.get(key) for key in
                                ("url", "status", "error", "cache_key")})
        return envelope

    def get_json(self, url: str) -> dict:
        key = self.cache_key(url)
        self._track_key(key)
        # Concurrent references sharing an identifier make only one live request.
        with self._key_lock(str(self.cache_dir.resolve()) + ":" + key):
            return self._get_json(url)

    def _get_json(self, url: str) -> dict:
        key = self.cache_key(url)
        path = self.cache_dir / f"{key}.json"
        if path.exists() and not self.refresh:
            envelope = json.loads(path.read_text(encoding="utf-8"))
            if envelope.get("url") != url or envelope.get("cache_key") != key:
                raise ValueError(f"Cache identity mismatch: {path}")
            raw_text = envelope.get("response_text", "")
            if hashlib.sha256(raw_text.encode("utf-8")).hexdigest() != envelope.get("sha256"):
                raise ValueError(f"Cached response hash mismatch: {path}")
            if envelope.get("data") is not None and json.loads(raw_text) != envelope["data"]:
                raise ValueError(f"Cached parsed-data mismatch: {path}")
            if self.offline or not (self.retry_errors and self._transient_error(envelope)):
                return self._record(envelope)
        if self.offline:
            raise OfflineCacheMiss(f"No cached evidence for {url} ({key})")
        if urllib.parse.urlsplit(url).scheme != "https":
            raise ValueError("Bibliographic evidence requests require HTTPS")
        body, status, error, data = b"", None, None, None
        response_headers = {}
        attempt_history = []
        attempts = 0
        for attempt in range(self.retries + 1):
            attempts += 1
            response_headers = {}
            request = urllib.request.Request(url, headers={
                "User-Agent": self.user_agent, "Accept": "application/json",
            })
            retry = False
            retry_after = min(2 ** attempt, 30)
            try:
                with self._request_slot(url):
                    with urllib.request.urlopen(request, timeout=self.timeout,
                                                context=self.ssl_context) as response:
                        status, body = response.status, response.read()
                        response_headers = self._headers(getattr(response, "headers", None))
                try:
                    data, error = json.loads(body), None
                except (ValueError, UnicodeDecodeError) as exc:
                    error = f"Invalid JSON response: {exc}"
            except urllib.error.HTTPError as exc:
                status, body = exc.code, exc.read()
                error = f"HTTP {status}: {exc.reason}"
                retry = status == 429 or 500 <= status <= 599
                response_headers = self._headers(exc.headers)
                retry_after = self._retry_delay(exc.headers, max(retry_after, 10) if status == 429 else retry_after)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                status, body, error = None, b"", f"{type(exc).__name__}: {exc}"
                retry = True
            attempt_history.append({"status": status, "error": error, "headers": response_headers})
            if not retry or attempt == self.retries:
                break
            self._sleep(retry_after)
        # APIs used here return UTF-8. Decoding replacement keeps malformed error
        # pages readable; hash the saved representation for verifiable replay.
        response_text = body.decode("utf-8", errors="replace")
        envelope = {
            "url": url, "status": status,
            "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sha256": hashlib.sha256(response_text.encode("utf-8")).hexdigest(),
            "data": data, "error": error, "cache_key": key,
            "response_text": response_text, "attempts": attempts,
            "response_headers": response_headers, "attempt_history": attempt_history,
        }
        with self._cache_lock:
            temporary = path.with_suffix(f".{threading.get_ident()}.tmp")
            temporary.write_text(json.dumps(envelope, ensure_ascii=False, sort_keys=True,
                                            indent=2) + "\n", encoding="utf-8")
            temporary.replace(path)
        return self._record(envelope)

    def _url(self, base: str, parameters: dict) -> str:
        if self.email and "crossref.org" in base:
            parameters = {**parameters, "mailto": self.email}
        return base + ("?" + urllib.parse.urlencode(parameters) if parameters else "")

    def crossref_doi(self, doi: str) -> list[dict]:
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi.strip(), flags=re.I)
        doi = re.sub(r"^doi:\s*", "", doi, flags=re.I).lower()
        envelope = self.get_json(self._url("https://api.crossref.org/works/" +
                                           urllib.parse.quote(doi, safe=""), {}))
        if envelope.get("error"):
            return []
        message = (envelope.get("data") or {}).get("message", {})
        return [normalize_crossref(message, envelope["cache_key"])] if message.get("DOI") else []

    def crossref_search(self, query: str, rows: int = 5) -> list[dict]:
        envelope = self.get_json(self._url("https://api.crossref.org/works", {
            "query.bibliographic": query, "rows": rows,
        }))
        if envelope.get("error"):
            return []
        items = (envelope.get("data") or {}).get("message", {}).get("items", [])
        return [normalize_crossref(item, envelope["cache_key"]) for item in items]

    def europe_pmc(self, query: str, rows: int = 5) -> list[dict]:
        envelope = self.get_json(self._url("https://www.ebi.ac.uk/europepmc/webservices/rest/search", {
            "query": query, "format": "json", "resultType": "core", "pageSize": rows,
        }))
        if envelope.get("error"):
            return []
        items = (envelope.get("data") or {}).get("resultList", {}).get("result", [])
        return [normalize_europe_pmc(item, envelope["cache_key"]) for item in items]

    def europe_pmc_id(self, identifier: str) -> list[dict]:
        identifier = identifier.strip()
        if re.fullmatch(r"PMC\d+", identifier, re.I):
            # PMCID is indexed as a dedicated field even when source is MED.
            query = f"PMCID:{identifier.upper()}"
        elif re.fullmatch(r"(?:PMID:?)?\s*\d+", identifier, re.I):
            number = re.search(r"\d+", identifier).group(0)
            query = f"EXT_ID:{number} AND SRC:MED"
        else:
            raise ValueError(f"Expected a PMID or PMCID, got {identifier!r}")
        return self.europe_pmc(query)

    def datacite_doi(self, doi: str) -> list[dict]:
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi.strip(), flags=re.I).lower()
        envelope = self.get_json("https://api.datacite.org/dois/" + urllib.parse.quote(doi, safe=""))
        if envelope.get("error"):
            return []
        item = (envelope.get("data") or {}).get("data", {})
        return [normalize_datacite(item, envelope["cache_key"])] if item.get("id") else []

    def page_metadata(self, url: str) -> list[dict]:
        """Read citation meta tags, caching metadata rather than article text.

        A 200 response alone never produces a scholarly candidate. This method
        requires a citation title and at least one scholarly metadata attribute.
        The evidence cache records response status/final URL and a full-body hash;
        only selected bibliographic meta tags are retained from HTML.
        """
        key = self.cache_key("page_metadata:" + url)
        self._track_key(key)
        with self._key_lock(str(self.cache_dir.resolve()) + ":" + key):
            return self._page_metadata(url)

    def _page_metadata(self, url: str) -> list[dict]:
        key = self.cache_key("page_metadata:" + url)
        path = self.cache_dir / f"{key}.json"
        envelope = None
        if path.exists() and not self.refresh:
            envelope = json.loads(path.read_text(encoding="utf-8"))
            if envelope.get("url") != url or envelope.get("cache_key") != key:
                raise ValueError(f"Cache identity mismatch: {path}")
            serialized = json.dumps(envelope.get("data"), sort_keys=True, ensure_ascii=False)
            if hashlib.sha256(serialized.encode()).hexdigest() != envelope.get("metadata_sha256"):
                raise ValueError(f"Cached metadata hash mismatch: {path}")
            if not self.offline and self.retry_errors and self._transient_error(envelope):
                envelope = None
        if envelope is None:
            if self.offline:
                raise OfflineCacheMiss(f"No cached page metadata for {url} ({key})")
            if urllib.parse.urlsplit(url).scheme not in {"https", "http"}:
                raise ValueError("Page metadata requests require HTTP(S)")
            # Upgrade cleartext URLs before fetching bibliographic information.
            fetch_url = re.sub(r"^http://", "https://", url)
            body, status, error, metadata, final_url = b"", None, None, {}, fetch_url
            content_type = ""
            response_headers = {}
            attempts = 0
            for attempt in range(self.retries + 1):
                attempts += 1
                response_headers = {}
                retry, retry_after = False, min(2 ** attempt, 30)
                request = urllib.request.Request(fetch_url, headers={
                    "User-Agent": self.user_agent,
                    "Accept": "text/html,application/xhtml+xml;q=0.9",
                })
                try:
                    with self._request_slot(fetch_url):
                        with urllib.request.urlopen(request, timeout=self.timeout,
                                                    context=self.ssl_context) as response:
                            status, final_url = response.status, response.geturl()
                            content_type = response.headers.get("Content-Type", "")
                            response_headers = self._headers(response.headers)
                            body = response.read(4 * 1024 * 1024 + 1)
                    if len(body) > 4 * 1024 * 1024:
                        error = "Response exceeds 4 MiB metadata-fetch limit"
                    elif "html" in content_type.lower():
                        parser = _CitationMetaParser()
                        parser.feed(body.decode("utf-8", errors="replace"))
                        metadata, error = parser.metadata, None
                    else:
                        error = f"Unsupported content type: {content_type}"
                except urllib.error.HTTPError as exc:
                    status, body, error = exc.code, exc.read(65536), f"HTTP {exc.code}: {exc.reason}"
                    retry = status == 429 or 500 <= status <= 599
                    response_headers = self._headers(exc.headers)
                    retry_after = self._retry_delay(exc.headers, max(retry_after, 10) if status == 429 else retry_after)
                except (urllib.error.URLError, TimeoutError, OSError) as exc:
                    status, body, error = None, b"", f"{type(exc).__name__}: {exc}"
                    retry = True
                if not retry or attempt == self.retries:
                    break
                self._sleep(retry_after)
            serialized = json.dumps(metadata, sort_keys=True, ensure_ascii=False)
            envelope = {
                "url": url, "final_url": final_url, "status": status,
                "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "sha256": hashlib.sha256(body).hexdigest(),
                "metadata_sha256": hashlib.sha256(serialized.encode()).hexdigest(),
                "data": metadata, "error": error, "cache_key": key,
                "content_type": content_type, "attempts": attempts,
                "response_headers": response_headers,
                "storage": "bibliographic meta tags only; body discarded",
            }
            with self._cache_lock:
                temporary = path.with_suffix(f".{threading.get_ident()}.tmp")
                temporary.write_text(json.dumps(envelope, ensure_ascii=False, sort_keys=True,
                                                indent=2) + "\n", encoding="utf-8")
                temporary.replace(path)
        self._record(envelope)
        if envelope.get("error"):
            return []
        meta = envelope.get("data") or {}
        title = _first(meta.get("citation_title")) or _first(meta.get("dc.title"))
        doi = (_first(meta.get("citation_doi")) or _first(meta.get("prism.doi")))
        if not doi:
            for identifier in meta.get("dc.identifier", []):
                match = re.search(r"10\.\d{4,9}/[^\s<>]+", identifier)
                if match:
                    doi = match.group(0)
                    break
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi, flags=re.I).lower()
        journal = _first(meta.get("citation_journal_title")) or _first(meta.get("prism.publicationname"))
        authors = meta.get("citation_author", meta.get("dc.creator", []))
        if not title or not (doi or journal or meta.get("citation_arxiv_id")):
            return []
        date = (_first(meta.get("citation_publication_date")) or _first(meta.get("citation_date"))
                or _first(meta.get("dc.date")) or _first(meta.get("prism.publicationdate")))
        year_match = re.search(r"\b(?:18|19|20)\d{2}\b", date)
        year = int(year_match.group(0)) if year_match else None
        kind = "posted-content" if meta.get("citation_arxiv_id") else "journal-article" if journal else "unknown"
        return [{
            "doi": doi, "title": title, "authors": authors, "author_families": [],
            "year": year, "years": [year] if year else [], "type": kind,
            "url": envelope.get("final_url", url), "source": "HTML citation metadata",
            "journal": journal, "evidence_key": key,
        }]
