from app.evaluation.merge_safety_benchmark import run_benchmark


def test_merge_safety_benchmark_metrics():
    report = run_benchmark()

    assert report["number_of_cases"] == len(report["cases"])
    assert report["manual_edge_case_count"] == 6
    assert report["number_of_cases"] > report["manual_edge_case_count"]

    assert report["baseline"]["false_positives"] > 0
    assert report["improved"]["false_positives"] == 0

    assert report["improved"]["precision"] == 1.0
    assert report["improved"]["recall"] == 1.0

    assert report["baseline"]["false_positive_rate"] == 1.0
    assert report["improved"]["false_positive_rate"] == 0.0

    assert report["improved"]["false_merge_rate"] == 0.0


def test_improved_merge_decisions_match_expected_labels():
    report = run_benchmark()

    assert len(report["cases"]) == report["number_of_cases"]

    for case in report["cases"]:
        assert case["improved_merge"] == case["expected_merge"]
