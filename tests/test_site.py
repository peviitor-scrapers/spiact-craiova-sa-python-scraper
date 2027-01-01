"""SPIACT careers page: one job per <h1>, each with its own URL."""

import pytest

from scraper import main, site
from scraper.sources import SourceError

CAREERS = "https://spiact.ro/angajari/"

CONTENT = """<h1>Angajari</h1><p>Vrem sa ne marim echipa.</p>
<h1>Sef Santier</h1><p>Proiect: Modernizare Linie Feroviara LOT 3 Timișoara Est - Ronat Triaj,
zona Caransebeș - Timișoara - Arad.</p>
<h1>ING. ENERGOALIMENTARE</h1><p>Experienta in energoalimentare.</p>
<h1>ELECTRICIAN IFTE</h1><p>Trimiteti CV-ul la office@spiact.ro</p>
<h1>Sef Santier</h1>"""


class Resp:
    def __init__(self, payload=None, status=200):
        self._payload, self.status_code, self.text = payload, status, ""

    def json(self):
        if self._payload is None:
            raise ValueError("not JSON")
        return self._payload


def test_every_position_gets_its_own_url():
    jobs = site.find_jobs(CONTENT, CAREERS)
    assert [j["url"] for j in jobs] == [
        CAREERS + "#sef-santier", CAREERS + "#ing-energoalimentare", CAREERS + "#electrician-ifte"]
    assert [j["title"] for j in jobs] == ["Sef Santier", "ING. ENERGOALIMENTARE", "ELECTRICIAN IFTE"]


def test_cities_from_the_position_text_else_the_seat():
    jobs = {j["title"]: main._to_job_model(j, "14452049", "SPIACT") for j in site.find_jobs(CONTENT, CAREERS)}
    assert jobs["Sef Santier"]["location"] == ["Timișoara", "Arad"]   # Caransebeș is not on the city list
    assert jobs["ING. ENERGOALIMENTARE"]["location"] == ["Craiova"]


def test_no_email_in_any_job():
    assert "@" not in repr(site.find_jobs(CONTENT, CAREERS))


def test_fetch_jobs_reads_the_wordpress_api(monkeypatch):
    monkeypatch.setattr(site.fetch, "get", lambda url, label="": Resp([{"content": {"rendered": CONTENT}}]))
    assert len(site.fetch_jobs({"url": CAREERS})) == 3


def test_page_without_positions_is_an_error(monkeypatch):
    monkeypatch.setattr(site.fetch, "get", lambda url, label="": Resp([{"content": {"rendered": "<h1>Angajari</h1>"}}]))
    with pytest.raises(SourceError):
        site.fetch_jobs({"url": CAREERS})


def test_changed_api_answer_is_an_error(monkeypatch):
    monkeypatch.setattr(site.fetch, "get", lambda url, label="": Resp([]))
    with pytest.raises(SourceError):
        site.fetch_jobs({"url": CAREERS})


def test_http_error_is_an_error(monkeypatch):
    monkeypatch.setattr(site.fetch, "get", lambda url, label="": Resp(None, 503))
    with pytest.raises(SourceError):
        site.fetch_jobs({"url": CAREERS})
