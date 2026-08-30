from __future__ import annotations

from math import isclose

from antimnemonic.export import spearman_from_order, top_overlap


def test_spearman_identical_orders() -> None:
    order = ["A", "B", "C", "D"]
    assert isclose(spearman_from_order(order, order), 1.0)


def test_top_overlap() -> None:
    left = ["A", "B", "C", "D"]
    right = ["B", "A", "D", "C"]
    assert top_overlap(left, right, 2) == 2
    assert top_overlap(left, right, 1) == 0
