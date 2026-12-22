from is_smoked_bar import load_categories


def test_each_smoking_value_in_one_category_and_unknown_last():
    cats = load_categories()
    values = [v for c in cats for v in c["values"]]
    assert len(values) == len(set(values))
    assert cats[-1]["key"] == "unknown" and cats[-1]["values"] == []
    assert all(c.get("heading") and c.get("meaning") for c in cats if c["values"])
