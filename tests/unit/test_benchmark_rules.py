"""Tests for the benchmark's ranking, overlap-flag and selection rules (T043).

Rules: research.md §1 "Selection rule" and "Ranking", §2 "Training-overlap flag".
Accuracies are fractions (0.9 = 90%); "3 points" is 0.03.
"""

from scripts.benchmark import Result, overlap_flags, rank, select


def result(name, wikinews, catt, size_mb=10, seconds=0.5):
    return Result(
        name=name, size_bytes=int(size_mb * 1e6), seconds=seconds, wikinews=wikinews, catt=catt
    )


def names(results):
    return [r.name for r in results]


# rank -----------------------------------------------------------------------------------


def test_rank_by_plain_average_of_wikinews_and_catt():
    results = [result("a", 0.80, 0.80), result("b", 0.95, 0.85), result("c", 0.90, 0.86)]
    assert names(rank(results)) == ["b", "c", "a"]  # averages 0.90, 0.88, 0.80


def test_rank_ignores_a_high_wikinews_score_alone():
    # "a" has the best WikiNews score but the lower average.
    results = [result("a", 0.99, 0.80), result("b", 0.90, 0.90)]
    assert names(rank(results)) == ["b", "a"]


def test_flags_do_not_change_the_rank():
    results = [
        result("flagged", 0.99, 0.85),  # gap 0.14, far above the others: WikiNews flag
        result("b", 0.90, 0.88),
        result("c", 0.89, 0.87),
        result("d", 0.80, 0.78),
    ]
    assert overlap_flags(results)["flagged"] == "WikiNews"
    assert names(rank(results)) == ["flagged", "b", "c", "d"]  # 0.92, 0.89, 0.88, 0.79


# overlap_flags --------------------------------------------------------------------------


def test_gap_more_than_three_points_above_median_flags_wikinews_overlap():
    results = [
        result("a", 0.93, 0.90),  # gap 0.03
        result("b", 0.83, 0.80),  # gap 0.03
        result("c", 0.84, 0.80),  # gap 0.04
        result("d", 0.95, 0.85),  # gap 0.10; median gap 0.035; 0.065 above
    ]
    assert overlap_flags(results) == {"a": None, "b": None, "c": None, "d": "WikiNews"}


def test_gap_more_than_three_points_below_median_flags_catt_overlap():
    results = [
        result("a", 0.93, 0.90),  # gap 0.03
        result("b", 0.83, 0.80),  # gap 0.03
        result("c", 0.88, 0.85),  # gap 0.03
        result("d", 0.80, 0.82),  # gap -0.02; median 0.03; 0.05 below
    ]
    assert overlap_flags(results) == {"a": None, "b": None, "c": None, "d": "CATT"}


def test_exactly_three_points_from_the_median_does_not_flag():
    results = [
        result("a", 0.90, 0.90),
        result("b", 0.80, 0.80),
        result("c", 0.85, 0.85),
        result("d", 0.93, 0.90),  # gap exactly 0.03 above the median of 0.0
        result("e", 0.87, 0.90),  # gap exactly 0.03 below
    ]
    assert all(flag is None for flag in overlap_flags(results).values())


# select ---------------------------------------------------------------------------------


def test_drops_models_that_take_two_seconds_or_more():
    results = [
        result("fast", 0.91, 0.88, size_mb=50, seconds=1.99),
        result("slow", 0.99, 0.99, size_mb=1, seconds=2.0),
    ]
    selection = select(results)
    assert selection.model.name == "fast"
    assert not selection.miss


def test_picks_the_smallest_model_that_reaches_ninety_percent_on_wikinews():
    results = [
        result("big", 0.97, 0.95, size_mb=80),
        result("small", 0.91, 0.85, size_mb=5),
        result("tiny_but_weak", 0.89, 0.95, size_mb=1),
    ]
    selection = select(results)
    assert selection.model.name == "small"
    assert not selection.miss


def test_exactly_ninety_percent_counts_as_reaching_the_target():
    selection = select([result("exact", 0.90, 0.80)])
    assert selection.model.name == "exact"
    assert not selection.miss


def test_when_none_reach_ninety_percent_picks_top_ranked_within_speed_limit_as_a_miss():
    results = [
        result("a", 0.89, 0.70, size_mb=1),  # average 0.795
        result("b", 0.85, 0.84, size_mb=50),  # average 0.845: top ranked
        result("c", 0.89, 0.89, seconds=3.0),  # best, but too slow
    ]
    selection = select(results)
    assert selection.model.name == "b"
    assert selection.miss


def test_no_model_within_speed_limit():
    selection = select([result("slow", 0.95, 0.95, seconds=5.0)])
    assert selection.model is None
    assert selection.miss
