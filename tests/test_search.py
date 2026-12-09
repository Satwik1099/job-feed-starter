from jobfeed.feed import search

JOBS = [
    {"id": "1", "title": "Data Analyst", "company": "A", "city": "bangalore", "experience": "0-2 yrs", "posted_on": "2026-11-01", "url": "https://x/1"},
    {"id": "2", "title": "Senior Analyst", "company": "B", "city": "Pune", "experience": "3-5 years", "posted_on": "2026-11-20", "url": "https://x/2"},
    {"id": "3", "title": "BUSINESS ANALYST", "company": "C", "city": "pune", "experience": "Fresher", "posted_on": "2026-11-15", "url": "https://x/3"},
    {"id": "4", "title": "Frontend Developer", "company": "D", "city": "Pune", "experience": "1-3 years", "posted_on": "2026-11-25", "url": "https://x/4"},
]


def test_city_matches_alias_and_case():
    res = search(JOBS, city="Bengaluru")
    assert [j["id"] for j in res] == ["1"]
    assert res[0]["city"] == "Bengaluru"
    assert search(JOBS, city="BANGALORE") == res


def test_role_contains_ignores_case():
    assert [j["id"] for j in search(JOBS, role_contains="analyst")] == ["3", "1"]


def test_fresher_only_filters_experienced_posts():
    assert "2" not in [j["id"] for j in search(JOBS)]
    assert "2" in [j["id"] for j in search(JOBS, fresher_only=False)]


def test_sorted_newest_first():
    dates = [j["posted_on"] for j in search(JOBS, fresher_only=False)]
    assert dates == sorted(dates, reverse=True)


def test_no_filters_returns_all_freshers():
    assert {j["id"] for j in search(JOBS)} == {"1", "3", "4"}


def test_endpoint_returns_sorted_json():
    from app import app
    r = app.test_client().get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, list)
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)
