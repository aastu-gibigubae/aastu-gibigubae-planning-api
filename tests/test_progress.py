from app.services.progress import calculate_progress


def test_progress_srs_example():
    results = [
        ("completed", None),
        ("partial", 60),
        ("not_completed", None),
        ("cancelled", None),
        None,
    ]

    assert calculate_progress(results) == 40


def test_progress_returns_none_when_all_cancelled():
    assert calculate_progress([("cancelled", None), ("cancelled", None)]) is None
