from copy import deepcopy

import pytest

from jobfeed.feed import dedupe, load, min_years, search


@pytest.fixture
def jobs():
    return [
        dict(id="1", company="Acme", title="Data Analyst", city="Bangalore",
             experience="0-2 yrs", posted_on="2026-11-01"),
        dict(id="2", company="Beta", title="Senior Analyst", city="Pune",
             experience="3-5 years", posted_on="2026-11-30"),
        dict(id="3", company="Gamma", title="Business Analyst", city="PUNE",
             experience="1-3 years", posted_on="2026-11-20"),
        dict(id="4", company="Delta", title="Developer", city="Pune",
             experience="Internship", posted_on="2026-11-25"),
        dict(id="5", company=" acme ", title="DATA ANALYST", city="bengaluru",
             experience="0-2 yrs", posted_on="2026-11-01"),
    ]


def test_default_feed_is_unique_fresher_only_and_newest_first(jobs):
    assert [j["id"] for j in search(jobs)] == ["4", "3", "1"]


def test_combined_filters(jobs):
    assert [j["id"] for j in search(jobs, " pune ", " ANALYST ")] == ["3"]


def test_city_alias_filter(jobs):
    result = search(jobs, "BANGALORE")
    assert [j["id"] for j in result] == ["1"]
    assert result[0]["city"] == "Bengaluru"


def test_include_experienced_jobs(jobs):
    assert [j["id"] for j in search(jobs, "Pune", "analyst", False)] == ["2", "3"]


def test_blank_filters(jobs):
    assert search(jobs, "  ", " ") == search(jobs)


def test_no_matches_and_empty_input(jobs):
    assert search(jobs, "Unknown") == []
    assert search(jobs, role_contains="Astronaut") == []
    assert search([]) == []


def test_input_unchanged_and_generator_supported(jobs):
    original = deepcopy(jobs)
    result = search(iter(jobs))
    result[0]["city"] = "Changed"
    assert jobs == original


def test_dedupe_keeps_first_occurrence(jobs):
    assert [j["id"] for j in dedupe(jobs)] == ["1", "2", "3", "4"]


def test_equal_dates_preserve_order(jobs):
    jobs[0]["posted_on"] = jobs[2]["posted_on"]
    assert [j["id"] for j in search(jobs, role_contains="analyst")] == ["1", "3"]


@pytest.mark.parametrize("experience, expected", [
    ("FRESHERS welcome", 0), ("Internship", 0), ("5+ years", 5),
    ("Not specified", None), ("0 to 1 year", 0),
])
def test_experience_formats(experience, expected):
    assert min_years(experience) == expected


def test_real_dataset():
    jobs = load()
    assert len(jobs) == 325
    results = search(jobs, city="Pune", role_contains="analyst")
    assert results
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)
