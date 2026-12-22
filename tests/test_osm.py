from is_smoked_bar.osm import freshest_check, smoking_since


def v(version: int, date: str, smoking: str | None = None) -> dict:
    return {"version": version, "timestamp": f"{date}T12:00:00Z", "tags": {"smoking": smoking} if smoking else {}}


def test_tag_set_at_creation_and_never_changed():
    assert smoking_since([v(1, "2015-01-01", "yes"), v(2, "2020-06-01", "yes")], "yes") == "2015-01-01"


def test_value_changed_takes_date_of_change():
    history = [v(2, "2019-03-01", "yes"), v(1, "2015-01-01", "no"), v(3, "2024-05-05", "yes")]  # unsorted on purpose
    assert smoking_since(history, "yes") == "2019-03-01"


def test_removed_and_readded_counts_from_readd():
    history = [v(1, "2015-01-01", "yes"), v(2, "2018-01-01"), v(3, "2022-02-02", "yes")]
    assert smoking_since(history, "yes") == "2022-02-02"


def test_latest_version_disagrees_returns_none():
    assert smoking_since([v(1, "2015-01-01", "yes")], "no") is None


def test_freshest_check_prefers_newer_check_date():
    assert freshest_check("2019-01-01", "2025-01-01", {"check_date:smoking": "2023-04-01"}) == "2023-04-01"
    assert freshest_check("2019-01-01", "2025-01-01", {}) == "2019-01-01"  # unrelated edits don't count
    assert freshest_check(None, "2025-01-01", {}) == "2025-01-01"  # history not looked up yet
